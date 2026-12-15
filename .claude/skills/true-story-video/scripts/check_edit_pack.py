"""Check that a final MP4 and an independently delivered edit ZIP belong together."""
import argparse
import hashlib
import json
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

# Resolve the bundled helper even when Python runs with -I and omits the script directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_cut import DEFAULT_TOLERANCES, decode, executable, review_srt


def digest(file):
    value = hashlib.sha256()
    with file.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def relative_name(name):
    if (not isinstance(name, str) or not name or "\\" in name or ":" in name
            or any(p in ("", ".", "..") for p in name.split("/"))
            or PureWindowsPath(name).is_absolute()):
        raise ValueError(f"Use a relative ZIP path with forward slashes: {name!r}")
    return name


def archive_index(archive):
    entries = {}
    seen = set()
    for entry in archive.infolist():
        name = relative_name(entry.filename.rstrip("/") if entry.is_dir() else entry.filename)
        if name.casefold() in seen or stat.S_ISLNK(entry.external_attr >> 16):
            raise ValueError(f"Duplicate path or symbolic link in ZIP: {name}")
        seen.add(name.casefold())
        if not entry.is_dir():
            entries[name] = entry
    candidates = [n for n in entries if PurePosixPath(n).name == "edit-pack.json" and n.count("/") <= 1]
    if len(candidates) != 1:
        raise ValueError("Put one edit-pack.json at the ZIP root or inside its enclosing folder.")
    manifest = candidates[0]
    parent = manifest[:-len("edit-pack.json")]
    spec = json.loads(archive.read(manifest).decode("utf-8-sig"))
    if not isinstance(spec, dict):
        raise ValueError("edit-pack.json must contain an object.")
    return spec, {name[len(parent):]: info for name, info in entries.items() if name.startswith(parent)}


def run_check(master, bundle, ffmpeg):
    if not master.is_file() or not bundle.is_file():
        raise FileNotFoundError("Provide both files: the final MP4 and its separate edit ZIP.")
    if master.suffix.lower() != ".mp4":
        raise ValueError("The reviewing master must be an MP4 file.")
    with zipfile.ZipFile(bundle) as archive, tempfile.TemporaryDirectory() as work:
        spec, entries = archive_index(archive)
        if digest(master) != str(spec.get("master_sha256", "")).lower():
            raise ValueError("The master SHA-256 differs from the one in edit-pack.json.")

        def require(name):
            name = relative_name(name)
            if name not in entries or not entries[name].file_size:
                raise ValueError(f"Missing or empty file in ZIP: {name}")
            return name

        def path_list(key):
            values = spec.get(key)
            if not isinstance(values, list):
                raise ValueError(f"List the files for {key} in edit-pack.json.")
            return [require(v) for v in values]

        def materialize(name, label):
            # Decode only indexed media and use our own temporary filenames.
            target = Path(work) / (label + PurePosixPath(name).suffix)
            with archive.open(entries[name]) as source, target.open("wb") as out:
                shutil.copyfileobj(source, out)
            return target

        for role in ("picture", "guide", "shots", "credits", "cover"):
            if role not in spec:
                raise ValueError(f"Name the {role} file in edit-pack.json.")
            require(spec.get(role))
        if not path_list("visuals"):
            raise ValueError("List at least one editable visual input or project.")
        captions = path_list("captions")
        audio = spec.get("audio")
        if not isinstance(audio, dict) or any(not key.strip() for key in audio):
            raise ValueError("Give the audio roles as an object, or {} for a silent film.")
        for name in audio.values():
            require(name)
        bad = archive.testzip()
        if bad:
            raise ValueError(f"CRC check failed for {bad}.")
        ff = executable(ffmpeg)
        gap = DEFAULT_TOLERANCES["audio_gap_ms"]
        picture = materialize(spec["picture"], "picture")
        master_info, times, tail = decode(ff, master, gap)
        plate, plate_times, _ = decode(ff, picture, gap)
        nominal = master_info["nominal_fps"]
        tolerance = (1 / nominal if nominal else tail) + 1e-6
        seconds = master_info["picture_seconds"]
        if plate["audio_stream"]:
            raise ValueError("The editable picture must have no audio stream.")
        if (any(plate[key] != master_info[key] for key in ("frames", "width", "height"))
                or abs(plate["picture_seconds"] - seconds) > tolerance
                or any(abs((t - times[0]) - (p - plate_times[0])) > tolerance for t, p in zip(times, plate_times))):
            raise ValueError("Picture timing, frame count or dimensions differ from the master.")
        if master_info["nonzero_audio"]:
            if "mix" not in audio or len(audio) < 2:
                raise ValueError("The master has audio. Supply the approved mix and the named sound layers.")
            if len(audio) > 2 and len(set(audio.values())) != len(audio):
                raise ValueError("Supply a distinct file for each layer of a multi-layer mix.")
        elif audio:
            raise ValueError("The master is silent but the manifest declares audio layers.")
        issues = []
        for i, name in enumerate(captions):
            srt = materialize(name, f"captions-{i}")
            review_srt(srt, seconds, tolerance, issues, [])
        if issues:
            raise ValueError(" ".join(issues))
        for i, name in enumerate(dict.fromkeys(audio.values())):
            track = materialize(name, f"track-{i}")
            check_audio(ff, track, name, seconds, tolerance)
        return {"status": "passed", "frames": plate["frames"], "seconds": seconds,
                "caption_files": len(captions), "audio_roles": sorted(audio), "files": len(entries)}


def check_audio(ff, track, name, seconds, tolerance):
    cmd = [ff, "-hide_banner", "-nostdin", "-v", "info", "-xerror", "-i", str(track), "-map", "0:a:0",
           "-af", "astats=metadata=0:reset=0", "-nostats", "-progress", "pipe:1", "-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    ends = re.findall(r"^out_time_us=(\d+)", result.stdout, re.M)
    if result.returncode or not ends:
        raise ValueError(f"Could not decode the audio file {name}.")
    if abs(int(ends[-1]) / 1_000_000 - seconds) > tolerance:
        raise ValueError(f"Audio duration differs from the picture in {name}.")
    peaks = re.findall(r"Peak level dB:\s*([^\s]+)", result.stderr)
    if not peaks or all(peak.lower() == "-inf" for peak in peaks):
        raise ValueError(f"The declared audio layer is digitally silent: {name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("edit_zip", type=Path)
    parser.add_argument("--ffmpeg", help="Path to a local FFmpeg executable.")
    args = parser.parse_args()
    try:
        report = run_check(args.master, args.edit_zip, args.ffmpeg)
        code = 0
    except OSError as error:
        report, code = {"status": "unavailable", "reason": str(error)}, 2
    except (ValueError, zipfile.BadZipFile, RuntimeError, EOFError) as error:
        report, code = {"status": "failed", "reason": str(error)}, 1
    print(json.dumps(report, ensure_ascii=True, indent=2))
    sys.exit(code)
