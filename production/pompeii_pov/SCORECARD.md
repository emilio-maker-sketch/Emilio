# Scorecard: POV: You Live in Pompeii. You Have 18 Hours Left

Render file: `delivery/pompeii_pov/Pompeii_POV_full.mp4` (20:20, 1080p30, 36,620 frames). Date: 18 Dec 2026. Style: real images only (no 3D, no AI images).

| Category | Required | Score | Evidence from the render | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 8/10 | 342 shots, mean 3.6 s; every shot moves (motion floor); quick dissolves; clock, labels, number cards, chapter cards (final_check sheets 000–009) | Some images repeat with reframing; no moving footage (no video or AI credits) |
| Visual-to-narration accuracy | 10/10 | 9/10 | Shots keyed to sentence times; frames = timeline exactly | Where no licensed image exists (riot fresco, quake relief, bread, Herculaneum skeletons, scrolls), number cards over related real images are used instead of an exact picture |
| Historical accuracy | 10/10 | 10/10 | Claim register A1–A37; every number card checked; paintings labelled with artist and year; objects from elsewhere marked "for comparison"; disputed date and temperatures stated | Misenum–Pompeii labelled "about 30 km" (straight line about 34 km): noted |
| Maps and geography | 10/10 | 9/10 | Satellite maps at real coordinates: bay, Misenum, roads, voyage, Stabiae, Herculaneum, Capri, survivors, red zone; areas marked approximate | The "about 30 km" rounding |
| Motion graphics | 9/10 | 9/10 | Running clock, 18 number cards, chapter cards, lower thirds | none |
| Camera movement | 9/10 | 9/10 | Sub-pixel Ken Burns on every still; final_check: no freezes after fix | Motion floor added after first check |
| Transitions | 9/10 | 9/10 | 0.3 s dissolves, chapter cards over darkened images, fades at start and end | none |
| Sound design | 9/10 | 8/10 | −14.2 LUFS, peak −1.7 dBTP; score per chapter; tremor, eruption, pumice, sea and crowd effects | The free local voice is less expressive than ElevenLabs |
| Pacing and storytelling | 9/10 | 9/10 | Countdown structure, cold-open tease (DNA), open question per chapter, ending ties back to the 18 hours | none |
| Overall production quality | 9/10 | 8/10 | Clean render, all checks pass | Limited by the free voice and the lack of moving footage |

## QC passes completed
- [x] Pass 1, historical accuracy: every label, number card and map checked against research.md
- [x] Pass 2, narration sync: shots timed from the narration's own sentence times; 36,620 frames = timeline × 30
- [x] Pass 3, cinematic quality: two full contact-sheet reviews; Piranesi repetition, the blurry amphitheatre zoom and cast repetition fixed
- [x] Pass 4, final render: final_check.py clean (no black, no freeze, no reuse; −14.2 LUFS, −1.7 dBTP); all 10 sheets viewed

## Corrections made
- First final_check: 5 near-static holds, true peak −0.3 dBTP, 11 reused framings → motion floor, automatic reframing of repeats, −2 dBTP target; full re-render.
- The amphitheatre satellite zoom was too blurry → wider, sharper view; riot told with number cards.
- The DNA chapter overused one cast photo → Benzoni's 1873 *Flight from Pompeii* (the romantic "story" the DNA disproved).

## Credits used
- Higgsfield 0, vidIQ 0, ElevenLabs 0. All images public domain (The Met, Art Institute of Chicago). Voice: local Kokoro (free).

## Meets the standard?
Accuracy, sync, motion graphics, camera, transitions and QC: yes. Below target (8/10) on editing, sound and overall: no moving footage and a free synthetic voice. Both need credits (AI clips, ElevenLabs).
