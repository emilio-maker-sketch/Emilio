# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [Unreleased]

### Fixed
- `trackText()` looked only at the object's own material to tell whether the text had faded out, and a `THREE.Group`
  has none, so a Group of letter or line meshes that faded out by their materials still counted as shown (#93).
  `--qa` then checked it while it was invisible and could report it as cut off or hard to read. It now looks at the
  materials of every visible mesh in the object: the text is faded out when all of them are below 30% opacity.
- `--qa` contrast misjudged gradient text and text with its own fill colour (#94). Gradient text (`background-clip:
  text`) stayed visible in the capture meant to show what is behind it, and its `color` was used although the glyphs
  are painted by the gradient, so pale gradient text on white measured 20:1. `-webkit-text-fill-color` was ignored
  in the same way. Both are now hidden for that capture, a fill colour is read where it is set, and the colour of
  gradient text is measured from the frame (one more capture, only when such text is shown); pale gradient text on
  white now measures 1.2:1 and is reported.
- `evals/run.mjs` stopped a trial past `--timeout` on Windows only through `taskkill`; when it could not run or failed,
  the trial went on (#95). It now falls back to stopping the child process itself, as on Linux and macOS.

## [0.8.0] - 2026-12-14

A release for Blender users and for data videos. The Blender template picks its device (`--device auto|gpu|cpu`),
has been run on Blender 4.2 LTS, 4.5 LTS and 5.3 and on NVIDIA, AMD and the CPU, and is covered by the self-test
where Blender is installed; `--doctor` finds Blender even off PATH. A new example animates data: bars, counters and
labels that follow the 3D bars. The troubleshooting guide lists how long every example takes on an AMD and an NVIDIA
laptop. Half of this release is Berkay Tatar's work (#78, #80, #87, #88). No behaviour changes for existing scenes.

### Added
- The Blender template takes `--device auto|gpu|cpu` (#68). `auto`, the default, works as before: a GPU if Cycles finds
  one, else the CPU. `gpu` stops with exit code 1 when there is no GPU instead of rendering slowly on the CPU, and
  `cpu` always uses the CPU. The CPU path has now been run (Blender 5.3.1, Windows): the same frames as on the GPU
  (SSIM 0.99999), at about 36 s per 1920x1080 frame at 64 samples on a Ryzen 5 7535HS against about 13 s on an
  RX 6550M through HIP. The template header, `references/blender.md` and both READMEs now list AMD (HIP) and CPU.
- The self-test renders one frame with the Blender template when `blender` is on PATH, and skips it otherwise (#69).
  It runs from an empty folder with a relative `--out`, on the CPU (320x180, 4 samples, about 2-3 s), and checks the
  frame landed in that folder, so the bug fixed in #67 (frames written to `C:\frames\`) would now fail it; run
  against the template from before #67, it does.
- `--doctor` reports Blender, as optional (#83): its version when `blender` is on PATH, or a warning if it does not
  start. Off PATH it looks where the installers put it: the newest `Blender Foundation\Blender X.Y` in Program Files
  on Windows, or `/Applications/Blender.app`. It prints that full path and the line that puts it on PATH for one
  shell. A missing Blender is an optional warning and does not make the toolchain incomplete.
- `examples/data-bars`: animated data (#84). Five bars grow out of a floor one after another with a small spring, a
  counter above each ticks up with tabular figures (no sideways jitter), and the headline counts to the latest value.
  The labels are HTML placed over the 3D bars every frame, so they follow the camera and `--qa` checks them as page
  text. Replace `DATA` with your numbers. It passes `--qa` with no warnings at 16:9, 9:16, 4:5, 1:1 and 720p; both
  READMEs show its preview.
- `references/troubleshooting.md` lists how long each of the 8 examples takes on an AMD laptop with
  `--compositing auto` (#82): 19-31 s per example at 1920x1080 (5-9 s of video), against 190 s for `title-reveal`
  and 169 s for `3d-title` with `--compositing gpu`. The same table has times on an NVIDIA laptop (RTX 4070): 9-24 s,
  varying up to 2x between back-to-back runs as the GPU's power state changed.

### Changed
- The Blender template has been run on Blender 4.2 LTS (4.2.23) and 4.5 LTS (4.5.17), from the portable zips, with
  `--frames 2 --samples 16` and `--device auto` (HIP on an AMD GPU) and `cpu` (#81). No change was needed: the frames
  match 5.3's (SSIM 0.994 and 0.999), AgX is used on both, and the Blender self-test passes with either on PATH. The
  template header, `references/blender.md` and both READMEs list these versions instead of "not run on 4.x"; 4.0,
  4.1, 4.3 and 4.4 have not been run.

## [0.7.0] - 2026-12-13

The first release with a second contributor (Berkay Tatar). Renders no longer crawl on machines where Chrome's
screenshots are slow (8-12x faster on an AMD laptop, unchanged on NVIDIA); a new example builds a 3D title from cubes
and is checked by `--qa`, whose 3D text boxes are now measured accurately; the Blender template writes its frames
where you asked; and CI tests Windows too. No behaviour changes for existing scenes: `--compositing auto` only acts
where screenshots take 250 ms or more.

### Added
- `examples/3d-title`: a 3D title built from cubes (one per pixel of the text drawn on a hidden canvas, so no font
  file) that fly in from the depth and lock into place, then a slow camera move and a light sweep (#71). It is
  registered with `trackText()`, works at any aspect ratio and passes `--qa` with no warnings at 16:9, 9:16, 4:5,
  1:1 and 720p (contrast 4.4-4.6:1); both READMEs show its preview.
- `--compositing auto|gpu|cpu`: where Chrome composites the page; WebGL stays on the GPU either way. With `auto`, the
  default, the renderer times a few screenshots before capturing and, when they take 250 ms or more on average,
  restarts Chrome with `--disable-gpu-compositing` and says so in one line. On a Windows laptop with AMD graphics each
  capture took about 600 ms at any size, which held every render to 1-2 frames per second; on the CPU it took 40-65 ms
  and the starter rendered 8-12x faster (1 s at 640x360: 18.8 s to 1.6 s; at 1080p: 19.2 s to 2.4 s) with the same
  frames (SSIM 0.9998). On an NVIDIA machine CPU compositing made renders 1.5x (1080p) to 2x (4K) slower, so there
  the GPU compositor is kept. `gpu` and `cpu` force one and skip the test.

### Changed
- Both READMEs have a "Made with cinematic-3d-video" section, starting with the RepoDNA promo by @Cihanak1 (#47), and
  say how to add a video there (#72).
- CI also runs on Windows (#70), where both maintainers work and where problems such as #44, #45 and #67 showed up:
  `--doctor` and the command-line, rendering and helper tests, Windows-only tests included (about 11 minutes). The
  picture-analysis and media tests stay on Linux: without a GPU, software WebGL made the whole self-test take 35
  minutes on the Windows runner. Tags are tested on Linux only.
- `SELFTEST_FILES=cli,unit` runs only some test files, and `SELFTEST_TIMEOUT=600` allows each render 600 s instead of
  180 s, for slow machines (a test hit the 180 s limit on the Windows runner and on an AMD laptop).

### Fixed
- `trackText()` measured one box around the whole object, whose corners mix near and far when it is turned or spread
  in depth, so `--qa` reported 3D text that was well inside the frame as cut off. It now projects each mesh's own box
  (each instance's for an InstancedMesh) and skips instances scaled to zero, which are hidden.
- The Blender template wrote its frames to the drive root instead of the working folder: Blender resolves a relative
  output path against the root when no .blend file is open, so `--out frames` wrote `C:\frames\` on Windows and the
  encode line in `references/blender.md` found nothing. `--out` is now made absolute first. Found with Blender 5.3.1
  on Windows, where the template also ran on an AMD GPU (Cycles through HIP) for the first time.

## [0.6.0] - 2026-12-13

The `--qa` contrast check now covers 3D text and looks every half second instead of at three moments, so short
stretches of unreadable text no longer pass; the contact sheet frames stills with a QA warning in red. No behaviour
changes beyond that: a render or a sheet without warnings looks exactly as in 0.5.0.

### Added
- The `--qa` contrast check also covers 3D text registered with the starter's `trackText()`: the frame is drawn once
  without it to see what is behind it, and its colour is taken from the frame, since light and tone mapping change it.
  Other pages can take part by defining `window.__qaHideText(hidden)` and can give `color` and `size` in
  `window.__qaText()` boxes (`references/contract.md`).
- With `--stills --sheet --qa`, the stills that have a QA warning are framed in red on `sheet.png` and labelled with
  the checks (`QA: blank, contrast`), and the renderer says how many. A sheet without warnings looks as before.

### Fixed
- The `--qa` contrast check measured each text at only three moments, so text that was hard to read for a second or
  two of a longer shot could pass. It now looks every 0.5 s while the text is fully shown (at most 40 times per text);
  on the examples at 1080p this adds about a second.

## [0.5.0] - 2026-12-13

Automatic picture checks (`--qa`: black, blown-out, frozen and flickering frames, text outside the safe area or too
low in contrast, loops that jump), six tested looks, two new examples, motion helpers, PNG sequences, posters, GIF
previews, soundtrack offsets and fades, `--workers auto`, and a range of rendering and `--doctor` fixes.
Behaviour changes: `--out clip.webm` without `--alpha` is now a real VP9 WebM instead of an H.264 file under that name,
and output names other than `.mp4`, `.m4v`, `.mov`, `.webm` and `.png` sequences are refused; a soundtrack shorter
than the video no longer cuts the video short.

### Added
- `--qa` checks that HTML text can be read: at up to three moments while each text is fully shown, the frame is drawn
  again with the text hidden and the area behind it is compared with the text colour as a WCAG contrast ratio (4.5:1,
  or 3:1 for large text; a dark shadow or outline counts). It warns as `contrast` and lists every text's ratio in
  `metrics.textContrast`. On the examples and the starter it measured 8.6:1 to 20.9:1, except vertical-social, whose
  white text on orange was 2.9:1: that example now has a soft dark text-shadow (and a new preview). It adds 1-3 s to
  a render; with `--alpha` it is skipped.
- Preview GIFs for `examples/kinetic-type` and `examples/vertical-social`, shown in both READMEs.
- Motion helpers in the starter's `lib/math.js` (also exported by `lib/stage.js`), all pure functions of `t`:
  `stagger()` for staggered entrances, `spring()` for a landing that overshoots and settles, `cycle()` for angles
  that loop seamlessly, `noise()` for smooth seeded drift and `shake()` for a handheld camera; `noise()` and
  `shake()` can repeat over a loop's length. `references/cinematography.md` shows where to use each.
- `--out frames/frame_%05d.png` writes a numbered PNG sequence for editors and compositing (frame 0 first, lossless
  RGB, RGBA with `--alpha`). Parallel workers number from their own first frame, so the sequence has no gaps;
  `--qa`, `--gif` and `--poster` read it back, and frames left over from an earlier, longer render are pointed out.
- `--audio-start 30` plays the soundtrack from its 30th second (the drop or the chorus) at scene time 0; the
  loudness envelope that `audio(t)` reads is shifted the same way, and it adds up with `--start`.
- `--size portrait` (1080x1350, the 4:5 feed post) and `--size 1440p` (2560x1440).
- `--qa-loop` (with `--qa`) checks a video meant to play on repeat: it warns when the step from the last frame back to
  the first is over 3x the frame steps around it (the loop jumps) or when the last frame repeats the first (the loop
  hitches). It compares with the steps next to the seam, so a loop that eases in and out there passes. Measured: a
  seamless canvas loop scores 1.1x, a 3D loop with bloom and particles 1.2x, a loop cut short 7.9x and the starter
  (not a loop) 59x. `references/cinematography.md` has a new "Seamless loops" section.
- `evals/run.mjs` compares versions (git refs) of the skill: it runs the requests in `evals/prompts.json` with
  `claude -p` and one pinned `--model`, each trial in a new empty project folder with auto memory, user settings,
  account-synced plugins and MCP servers switched off, and reports cost in dollars, time, turns, input/output/cache
  tokens and success (a playable video) per ref, with mean, min-max and the difference to the first ref. `--dry-run`
  prints the plan and a cost estimate, `--blind` prepares a blind review of the videos and `--score` adds it up.
  See `evals/README.md`. Release zips leave `evals/` out.
- `--qa` checks a video render or `--stills` for black, flat or too dark frames, blown-out frames for over 0.2 s
  (`--qa-white`, default 0.98), stretches over 1 s where nothing moves, flicker (the brightness of the frame or a
  quarter of it jumps for one frame and the same picture comes back) and text that is cut off or inside the safe area
  (5% on every side; 10% top and 15% bottom for vertical video). It prints `QA  WARN` / `QA  OK` / `QA  NOTE` lines
  and writes `<out>.qa.json`; fades of up to 1 s at the start and end and shorter white flashes are notes, not
  warnings. It only warns; `--qa-strict` exits 1 when there is a warning, and `--qa-allow flicker@2-3,static` turns
  warnings for effects the scene means to have into notes. HTML text is found on its own; 3D text is checked when
  registered with the starter's new `trackText(mesh, label, camera)`, and any page can report its own text boxes with
  an optional `window.__qaText()`. It adds under a second to an 8-second 1080p render (0.3-0.9 s, depending on the
  machine). `SKILL.md` adds `--qa` to the stills step, and `references/troubleshooting.md` explains each warning.
- `references/looks.md`: six tested looks (neon night, dark studio, bright minimal, golden hour, deep space, bold
  pop) with exact values for the starter's stage, fog, lights, materials and title, and which briefs each one suits.
  Each was rendered from the starter and passed `--qa` without warnings. `SKILL.md` points to it from the brief step
  and from its reference table.
- `--workers auto` picks the number of parallel Chrome instances (1 to 4) from the CPU count, the number of frames to
  capture and free memory, and prints why. On the starter, 4 workers were fastest with 28 CPU threads (2.1x one
  worker on a GPU at 1080p, 1.7x on software WebGL at 640x360) and 2 with 4 threads; more than 4 was slower. The
  default stays 1.

- Two examples: `examples/vertical-social`, a 7-second 1080x1920 product ad (the product drops in, an offer pops,
  and it ends on a call-to-action card inside the vertical safe area), and `examples/kinetic-type`, 9 seconds of
  words built letter by letter over speed lines. Both work in portrait and landscape and pass `--qa` in both;
  `SKILL.md` and the READMEs list them, and the self-test renders them with the other examples.

- `--audio-fade 1.5` fades the soundtrack out over its last 1.5 seconds, where the video ends or, when the track is
  shorter, where the track ends, instead of cutting the music off mid-note.
- `--poster 4` also writes `<name>.poster.png`, the frame at 4 s captured from the page as PNG at the output size
  (without a value, the middle of the video): a cover image without compression artefacts.
- `--gif` also writes `<name>.gif`, a looping preview at 15 fps with the long side at 640 px, using the palette
  recipe from `references/formats.md`.

### Fixed
- On Windows, `--doctor` looked for FFmpeg the way a shell does and could pick an `ffmpeg.cmd` wrapper, which Node.js
  cannot start, then report every encoder as missing (#45). It now finds the `.exe` the renders really use, and when
  only a wrapper is on PATH it says so.
- `--sheet` time labels on portrait stills were almost twice as large as on landscape ones (sized from the cell
  height); they are now sized from the cell width, the same share of the sheet either way.
- `--out clip.webm` without `--alpha` wrote an H.264 MP4 under the .webm name, which browsers may refuse to play; it is
  now VP9 WebM. Other extensions (`.gif`, `.avi`, none) used to give an MP4 under that name too and are now refused
  with a hint (`--gif` for a GIF). `.mp4`, `.m4v` and `.mov` stay H.264.
- `--stills 2 --out cover.png` created a folder named `cover.png`; a `.png` name now writes that one file.
- A scene in a folder whose name holds `#` or `%` did not load with `--root` (the URL was not encoded).
- A soundtrack shorter than the video cut the video to the track's length (`-shortest`); now every frame is kept
  and the sound just ends early. The "change only the sound" recipe in `references/formats.md` pads with `apad`
  for the same reason.
- `audio(t)` returns silence after the track ends instead of holding its last loudness value.
- `--workers N` failed with an ffmpeg error when the frames did not divide into N blocks (9 frames over 4 workers
  left the fourth empty); workers without frames are now dropped.
- A scene stuck in an endless loop hung the renderer forever, whatever `--timeout` said; loading now gives up after
  `--timeout`, and a `window.seek(t)` call that does not return after 60 s fails the render with the frame's time.

### Changed
- The self-test is split into five files by area (`scripts/selftest/*.test.mjs`) that `node scripts/selftest.mjs`
  runs in parallel: 150 s instead of about 400 s on a 28-thread machine. `--test-name-pattern` still selects tests
  and `SELFTEST_CONCURRENCY=1` runs one file at a time.
- The release zip leaves out the preview GIFs (`export-ignore`); the skill never reads them, and the zip shrinks
  from 4.1 MB to 0.36 MB.
- `SKILL.md` suggests `--workers auto` for the final render instead of `--workers 4`.
- `SKILL.md` tells Claude to derive a video's look (palette, light, camera, composition) from the brief alone, not
  from other videos it remembers making: being different from them is not a goal, and the same brief should get a
  result of the same quality.

## [0.4.0] - 2026-12-01

Renders that fail loudly, correct BT.709 colour, a stricter `--doctor`, and many small CLI and documentation fixes.
Behaviour changes: a render now exits 1 when the page reports errors (`--allow-errors` restores the old exit code),
`--cache` is gone (it did nothing), and video colours are tagged BT.709, so re-rendered files look slightly different
in players (now correct).

### Added
- A ready-made `cinematic-3d-video.zip` on each release for the web and desktop apps.
- `references/formats.md` has a GIF recipe with `palettegen`/`paletteuse` (a palette built from the clip itself).
- `--version` prints the renderer's version.
- Progress goes to a new line about every 10% when stderr is not a terminal (CI, log files), instead of one line
  rewritten with carriage returns.
- `--doctor` also checks `ffprobe`, the `libx264` encoder (both required), and the `libvpx-vp9` and `prores_ks` encoders
  and the `drawtext` filter (optional: they only switch off `--alpha` WebM/MOV and `--sheet` labels).
- `--allow-errors` lets a render exit 0 even when the page reported errors.
- The repository is now a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`): install with
  `/plugin install cinematic-3d-video --marketplace cumalibilgic/cinematic-3d-video`. The `git clone` install still
  works unchanged.
- `SKILL.md` lists which example to start from for each kind of video, and the examples, `SKILL.md` and the READMEs
  explain how to use an example outside the repository (copy the starter, swap in the example, fix one path).

### Removed
- `--cache`: it was accepted but did nothing (the cache is on by default; `--no-cache` turns it off). It is now
  rejected as an unknown option.

### Fixed
- The product-turntable, fly-through and audio-reactive examples skip their fog and floor with `--query alpha`, so
  `--alpha` renders of them are transparent around the subject, as the starter's are.
- The starter eases its camera look target with `inOutSine` like the camera position (it used the `inOutCubic`
  default), so the aim no longer lags or leads the move.
- `--start` at or past the scene's `window.__duration` names the problem instead of "Unknown duration"; `--end` before
  `--start` is rejected up front, and `--end` with `--duration` warns that `--end` wins.
- Stills whose times round to the same two decimals (`0.001,0.004`) no longer overwrite each other: the file name
  gets more decimals only when needed (`frame_000.001s.png`).
- `--sheet` time labels work on Windows: ffmpeg's `drawtext` crashed there without a font file and the sheet was
  silently written without labels. A sheet is also written for a single still now, and a failed label pass is reported.
- Docs match the code: `references/contract.md` describes the `<out>.work/` folder instead of a `.partial.mp4` file,
  the self-test takes about 2 minutes everywhere, `references/troubleshooting.md` no longer suggests a bloom resolution
  setting the starter does not have, `--help` lists `--help`, and `.gitignore` drops the stale `*.partial.mp4` rule.
- MP4 output is now converted from RGB with the BT.709 matrix and tagged BT.709 (`yuv420p`, limited range). With the
  default JPEG capture it used to be BT.601 full range (`yuvj420p`) without primaries or transfer tags, so saturated
  colours shifted in players. Transparent WebM (VP9) and MOV (ProRes 4444) output from `--alpha` is converted and
  tagged the same way, and so is the ffmpeg line in `references/blender.md` and `render_blender.py`.

### Changed
- A render now exits non-zero when the page throws outside `seek()`, calls `console.error` or fails a load while
  rendering. The output is still written; the errors are listed at the end.
- The README opens with badges, a one-line pitch and example prompts to paste (#26).

## [0.3.1] - 2026-11-29

Faster renders, fewer tokens per use, and better contributor docs.

### Changed
- `--workers` now starts its extra Chrome instances together and closes all browsers at once; a 4-worker render
  finished 20-40% sooner in our tests, with visually identical frames (#21).
- PNG frames (`--stills`, `--png`, `--alpha`) are captured with `optimizeForSpeed`: capture is up to about twice as fast
  with the same pixels; still PNGs written by `--stills` are about 1.6x larger on disk (#19).
- `SKILL.md` is about 18% shorter: multi-scene, audio and transparent-video notes moved to `references/formats.md`, and
  the tool check is just `--doctor` (#24).
- The skill now reviews stills as one `--sheet` contact sheet instead of several full-size PNGs, which costs far fewer
  tokens (#22).
- CI runs on push only for `main` and version tags, so a pull request branch is no longer tested twice (#18).

### Added
- `CONTRIBUTING.md` with setup, test and pull request guidelines (#16).
- `clamp`, `remap` and `smoothstep` documented in `references/contract.md` (#14), and a "Command-line errors" section
  in `references/troubleshooting.md` (#17).

### Fixed
- `README.tr.md` now matches `README.md` (macOS install, zip note, requirements, page contract) (#15).

## [0.3.0] - 2026-11-29

Four contributions from @Ohualtex: new math helpers, a more robust CLI and dev server.

### Added
- `clamp`, `remap` and `smoothstep` in the starter's `lib/math.js`; `clamp01` now builds on `clamp` (#10, thanks
  @Ohualtex).
- The `--serve` server sends more MIME types (`.webp`, `.bin`, `.wav`, `.ogg`, `.m4a`, `.mp4`, `.webm`, `.exr`),
  supports HTTP Range requests (206/416) and Content-Length, and answers 404 for directories (#12, thanks @Ohualtex).
- Unknown flags are rejected with a "did you mean" suggestion (#13, thanks @Ohualtex).

### Fixed
- Ctrl+C (SIGINT) and SIGTERM now stop ffmpeg, close the browser sessions and server, and remove the temporary
  `.work` folder; exit codes are 130 and 143 (#11, thanks @Ohualtex).
- An invalid `CHROME_PATH` is reported as an error instead of being ignored, and `--doctor` shows it (#13, thanks
  @Ohualtex).

## [0.2.0] - 2026-11-29

Three new features contributed by @Ohualtex.

### Added
- `--check` verifies a scene without rendering: WebGL, `window.__ready`, `window.seek(t)` at the start and middle of the
  timeline, and no page errors or failed loads; it exits non-zero with the list of errors otherwise (#7, thanks
  @Ohualtex).
- `--size` presets: `720p`, `1080p` (the default), `4k`, `vertical`, `reels` and `shorts` (all 1080x1920), `square`,
  or `WxH`; `--width`/`--height` still override them (#8, thanks @Ohualtex).
- `examples/audio-reactive`: a scene that pulses with the `--audio` track through `audio(t)` and still animates without
  one (#9, thanks @Ohualtex).

## [0.1.1] - 2026-11-29

Six fixes and one feature contributed by @Ohualtex.

### Added
- Transparent renders from the starter: `createStage({ alpha: true })`, or `--alpha --query alpha` on the starter,
  drops the background, floor and fog; bloom is off in alpha mode because it would make the background opaque (#5,
  thanks @Ohualtex).

### Changed
- Numeric and enum flags are validated with clear errors, and `--flag=value` works as well as `--flag value`.
  `--blur` and `--workers` no longer accept decimal values (they used to be rounded) (#3, thanks @Ohualtex).

### Fixed
- `seg()` with a zero or negative duration, `keys()` with one keyframe or duplicate times, and `keys()` returning the
  caller's own arrays at the ends (#1, thanks @Ohualtex).
- Remote cache entries are written atomically, so parallel workers no longer corrupt the cache (#2, thanks @Ohualtex).
- The motion-blur loop stops as soon as ffmpeg exits, and `--serve` reports an invalid or busy port clearly (#4,
  thanks @Ohualtex).
- The stage updates the camera, renderer and composer when the window is resized (#6, thanks @Ohualtex).

## [0.1.0] - 2026-11-28

First tagged release.

### Added
- `scripts/render.mjs`: deterministic frame-by-frame renderer (headless Chrome/Edge over DevTools + ffmpeg, no npm
  dependencies) with stills, contact sheets (`--sheet`), live preview (`--serve`), supersampling (`--scale`),
  motion blur (`--blur`, `--shutter`), transparent WebM/ProRes (`--alpha`), parallel workers (`--workers`),
  soundtrack muxing with a loudness envelope for music-reactive scenes (`--audio`), an on-disk cache for remote files
  and a toolchain check (`--doctor`).
- `templates/starter/`: Three.js starter scene (glossy hero, rings, particles, bloom, camera path, HTML title) and
  `lib/` helpers (stage, easing, keyframes, seeded random, audio).
- Three.js r170 vendored in `templates/starter/vendor/three`, so scenes render without internet.
- `examples/`: logo and title reveal, product turntable and camera fly-through, with preview GIFs in the READMEs.
- `templates/blender/render_blender.py`: headless Blender/Cycles template (GPU through OptiX/CUDA/HIP/Metal/oneAPI when
  available), tested on Blender 5.3.
- `scripts/selftest.mjs` end-to-end tests (including an offline render of the starter and the examples) and a GitHub
  Actions workflow that runs them and renders the starter's stills.
- `SKILL.md`, `references/` (page contract, cinematography, troubleshooting, Blender) and English/Turkish READMEs.

### Changed
- The starter's look was tuned by eye on real renders: lower exposure and reflections, a higher bloom threshold, a
  satin floor, round particles, a camera that stays outside the rings, and an HDR clamp before the bloom that stops
  single-pixel highlights from blooming into squares.

### Fixed
- A missing ffmpeg made a video render hang; it now stops with a clear message.
- `--audio` hung with ffmpeg 9.1 on some mono tracks (its AAC encoder never finished); the soundtrack is now muxed as stereo.
- `--serve` keeps the preview server running instead of exiting.
- The Blender template no longer uses `use_nodes` on Blender 5 (deprecated, removed in 6.0) and enables only the
  devices of the chosen GPU backend.

[Unreleased]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/cumalibilgic/cinematic-3d-video/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/cumalibilgic/cinematic-3d-video/releases/tag/v0.1.0
