# Scorecard: 390 Skulls Under a Roman Arena (Cartagena)
Render: delivery/cartagena/Cartagena_full.mp4 (24.8 min) · Date: 15 Dec 2026

| Category | Required | Score | Evidence from the render | Fix made / status |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 8 | 244 shots, mean 6.0 s, max 15.2 s (timeline); full_check sheets 000–023 | Below target: only 2 moving clips (c_pit, c_wade); the 80-credit budget went 61 on narration. Not fixable without credits; next film plans ≥8 key clips |
| Visual-to-narration accuracy | 10/10 | 9 | qc.py 0 failing; placecheck clean; frames 0:09 (390 counter), 11:29 (500), 16:49 (8,000), 22:53 (site map) | Some generic illustrations stand in for unseen events (Verona etching for "the Romans built their amphitheatre", labelled as Verona) |
| Historical accuracy | 10/10 | 10 | All images VERIFIED in review.json; 68 labels registered with sources; licences confirmed (one unconfirmable photo removed) | Fixed after QC4: modern harbour (0:25), imperial shields (10:13), fires in ending (24:37) |
| Maps and geography | 10/10 | 9 | 3:25 time chrono, 5:25 route, 16:41 mutiny map, 22:29 Himera, 22:53 site map | Site close-up imagery is soft at that zoom (satellite limit) |
| Motion graphics | 9/10 | 9 | Counters 0:09, 13:57, 16:49, 18:41–18:45, 21:21; three-possibilities 21:37 | — |
| Camera movement | 9/10 | 8 | Slow pushes/D views throughout (sheets) | Below target: still-image moves dominate; 3D diorama shots (built in the sample) to be used from the next film |
| Transitions | 9/10 | 8 | Cross-dissolves and chapter cards (1:21, 3:13, …) | Functional, not distinctive |
| Sound design | 9/10 | 8 | LUFS −14.3, true peak −2.4 (final_check); 25 music cues | No sound effects placed; music only |
| Pacing and storytelling | 9/10 | 9 | Cold open hook ≤60 s, 13 chapters, open loops closed in ch 12–13 | — |
| Overall production quality | 9/10 | 8 | — | Below target for motion/camera/sound, caused by budget and the still-image engine; addressed by the new toolset (annotations, captions, 3D diorama) |

## QC passes completed
- [x] Pass 1, historical accuracy: all images VERIFIED, texts registered, maps checked at full size, licences confirmed
- [x] Pass 2, narration sync: qc.py 0 failing, placecheck clean
- [x] Pass 3, cinematic quality: shot stats, frame sheets, sound plan
- [x] Pass 4, final render: all 24 sheets viewed; 7 problems found and fixed (see below); re-render checked

## Corrections made
- Protective crops were ignored (plan crop= not read): moved to review.json; harbour, imperial shields, fires removed
- Face cut at the chin (7:45) → map crop; blank-paper close-ups (18:37) → re-centred on the figures
- Low-resolution close-ups on cropped stills → widened
- Unlicensable photo (Hannibal re-enactor, Commons page 404) removed
- Disk-full failure during mux → delivery encoded directly from chapter files

## Credits used
- Higgsfield: 79.9 of 80 (narration 60.7, stills 7.2, clips 12)
- vidIQ: 0

## Meets the standard? Partly
Accuracy, narration sync and text meet the standard. Cinematic editing, camera, transitions and sound score 8 (target 9) because the voice used most of the budget and the engine is still-image based. The upgrade (word-timed annotations, captions, 3D diorama, pre-render frame check) targets exactly these gaps.
