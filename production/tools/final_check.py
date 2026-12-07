"""Pass 4 helper: python3 production/tools/final_check.py FILM.mp4 [--step 4]
Reports black stretches, freezes (>2 s), loudness / true peak, near-identical frames far apart (possible image reuse),
and writes frame sheets (one frame every --step seconds, 4x4 per sheet) to <FILM>_check/ for viewing by eye.
Exit code 1 if any automatic check fails."""
import sys, os, re, subprocess, json
import numpy as np, cv2

f = sys.argv[1]; step = float(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 4.0
out = os.path.splitext(f)[0] + '_check'; os.makedirs(out, exist_ok=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
fails, rep = [], {'file': f, 'duration_min': round(dur / 60, 2)}

def ff(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f] + args + ['-f', 'null', '-'], capture_output=True, text=True).stderr

e = ff(['-vf', 'blackdetect=d=0.4:pix_th=0.06', '-an'])
blacks = [(float(a), float(b)) for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)]
rep['black'] = blacks
for a, b in blacks:
    if a > 1 and b < dur - 1 and b - a > 1.2: fails.append(f'black {a:.1f}-{b:.1f}s')
e = ff(['-vf', 'freezedetect=n=0.002:d=2', '-an'])
fr = re.findall(r'freeze_start: ([\d.]+).*?freeze_duration: ([\d.]+)', e, re.S)
rep['freeze'] = [(float(a), float(d)) for a, d in fr]
for a, d in fr:
    if float(d) > 4: fails.append(f'freeze {float(a):.1f}s for {float(d):.1f}s')
e = ff(['-af', 'ebur128=peak=true', '-vn'])
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
rep['lufs'] = float(I[-1]) if I else None; rep['true_peak'] = float(TP[-1]) if TP else None
if rep['lufs'] is None or abs(rep['lufs'] + 14) > 1.5: fails.append(f"loudness {rep['lufs']} LUFS")
if rep['true_peak'] is None or rep['true_peak'] > -1.0: fails.append(f"true peak {rep['true_peak']} dBTP")

# frame samples -> sheets + reuse check (tiny grey thumbnails compared across >60 s apart)
ts = np.arange(1.0, dur - 0.5, step); thumbs, sheet, k = [], [], 0
for i, t in enumerate(ts):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=480:270', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    if len(raw) != 480 * 270 * 3: continue
    im = np.frombuffer(raw, np.uint8).reshape(270, 480, 3).copy()
    thumbs.append((t, cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (32, 18)).astype(np.float32)))
    cv2.putText(im, f'{int(t // 60)}:{t % 60:04.1f}', (6, 22), 0, 0.6, (0, 255, 255), 2); sheet.append(im)
    if len(sheet) == 16 or i == len(ts) - 1:
        while len(sheet) < 16: sheet.append(np.zeros_like(im))
        cv2.imwrite(os.path.join(out, f'sheet_{k:03d}.jpg'), np.vstack([np.hstack(sheet[r * 4:r * 4 + 4]) for r in range(4)]), [cv2.IMWRITE_JPEG_QUALITY, 80]); sheet, k = [], k + 1
rep['sheets'] = k; reuse = []
for i in range(len(thumbs)):
    for j in range(i + 1, len(thumbs)):
        if thumbs[j][0] - thumbs[i][0] > 60 and thumbs[i][1].std() > 12 and np.abs(thumbs[i][1] - thumbs[j][1]).mean() < 4:
            reuse.append((round(thumbs[i][0], 1), round(thumbs[j][0], 1)))
rep['possible_reuse'] = reuse[:40]
if reuse: fails.append(f'{len(reuse)} near-identical frame pairs >60 s apart (check by eye)')
rep['fails'] = fails
json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1)); sys.exit(1 if fails else 0)
