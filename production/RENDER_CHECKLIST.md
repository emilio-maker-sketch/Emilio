# Final rendering checklist (every film)

## Before the full render
- [ ] Every picture on screen is VERIFIED in `review.json` (no UNCERTAIN), and rejects are moved to `build/gen/rejected`.
- [ ] Every on-screen text is in `text_register.json` with a source (`qc.py --texts` prints nothing).
- [ ] `qc.py` reports no failures, `placecheck.py` is clean, and every map has been checked at full size.
- [ ] Disk: at least 3× the expected film size free (clear only this film's `build/parts` or `build/prep` from earlier runs).

## Render
- [ ] Run `edit.py prep`, `soundplan.py`, `edit.py video`, `edit.py audio` and `edit.py mux full`.
- [ ] Encode the delivery file:

```
ffmpeg -i build/full.mp4 -c:v libx264 -b:v 3400k -maxrate 6000k -bufsize 12000k -preset slow -c:a aac -b:a 256k -movflags +faststart out.mp4
```

- [ ] If the true peak is above -1.2 dBTP, re-limit the audio and copy the video:

```
-af "volume=-0.3dB,aresample=192000,alimiter=limit=0.74:level=false:attack=0.5:release=40,aresample=48000" -c:v copy
```

## After the render (Pass 4: watch the real file)
- [ ] Run `python3 production/tools/final_check.py out.mp4` and confirm:
  - no black stretches outside intended dips
  - no freezes longer than 2 s outside graphics
  - about -14 LUFS, true peak at -1 dBTP or lower
  - no repeated frames flagged.
- [ ] View every sheet in `<out>_check/` and confirm:
  - crops keep the subject
  - text is spelled right and does not overlap
  - transitions are clean
  - no flash frames after titles
  - each visual matches its sentence.
- [ ] Listen to the start, every chapter turn and every impact moment: no clicks, no music under impact silences, narration never masked.
- [ ] Description: chapters, sources, music credits, and the reconstruction disclosure. Pinned comment: full photo credits for the photos on screen only.
- [ ] Fill in the scorecard, add lessons to `LESSONS.md`, then commit and push.
