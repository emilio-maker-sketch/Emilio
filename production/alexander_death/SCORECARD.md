# Production scorecard: Who Killed Alexander the Great?

Render file: delivery/alexander_death/Alexander_death_full.mp4 (master build/full.mp4, 25.3 min, 1920x1080, 30 fps)
Date: 13 Dec 2026

| Category | Required | Score | Evidence from the render | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 9 | 218 shots: 28 AI clips, Commons photos, 2 animated maps, 2 timelines, 2 counters. Cold open is built from moving clips (Babylon night, palace, army, dying king, wine, doctors) with the title at 1:33. Chapter cards are 2 s, the title card 3 s, with no lead-in. | - |
| Visual-to-narration accuracy | 10/10 | 10 | `qc.py`: 0 failing; placecheck clean. Checks: conquest map on "In twelve years" (0:21); wine pour on "Or was it murder" (0:53); modern doctors on "are still arguing" (1:01); white hellebore on the plant theory (16:41); Anopheles on malaria (18:01); theories timeline (19:29); embalmers on the body that did not decay (20:37). | - |
| Historical accuracy | 10/10 | 10 | 40-claim register (Plutarch 73–77, Arrian 7.24–28, Diodorus 17.117–118, Justin 12.13–16, Curtius 10; Oldach 1998, Marr & Calisher 2003, Schep 2014, Hall 2018). Many AI stills were rejected for anachronisms (medieval armour, glass, turbans, paper, the wrong hellebore). The real Babylonian astronomical diary is shown at 10:29. Reconstructions are disclosed only in the description. | - |
| Maps and geography | 10/10 | 10 | Real lon/lat maps: world conquests (Macedonia, Egypt, Babylon, India) and Ecbatana–Babylon 324 BC. Labels were checked at full size after fixing edge clipping. | - |
| Motion graphics | 9/10 | 9 | "32 years old" and "ABOUT 12 DAYS" counters with sources; the "Three names" suspects timeline (6:53) and the theories timeline 1998–2018 (19:29). | - |
| Camera movement | 9/10 | 9 | Pushes and drifts on every still; closer views on the subject (coins, tablet, sarcophagus reliefs). | - |
| Transitions | 9/10 | 9 | Dissolves, dip-to-dark into chapter cards; final_check: black = none. | - |
| Sound design | 9/10 | 9 | Mood music per chapter with crossfades (soundplan.py). Master −14.0 LUFS, true peak −1.2 dBTP, then the delivery limiter. | - |
| Pacing and storytelling | 9/10 | 8 | Median shot 6.5 s; 31 shots in the first 3 min. 8 holds of 12–13 s. Two long stretches built from one source: the scholar at 19:37–20:20 and the wounded soldier at 23:45–24:30, both cut with closer views but slow. final_check freezes: 8:00 and 8:08 (slow push on the dark tablet still, candle visible: intended) and 23:40 (the "32" counter holding its final number). | Not re-rendered: a re-render takes about 3 hours and the budget is almost spent. Logged in LESSONS.md to plan more distinct sources per long paragraph. |
| Overall production quality | 9/10 | 9 | final_check: no black frames, 0 fails, no possible reuse; all 24 sheets viewed. | - |

## QC passes completed
- [x] **Pass 1, historical accuracy:**
  - claim register;
  - every image VERIFIED or REJECTED in review.json;
  - on-screen text in text_register.json;
  - maps checked at full size.
- [x] **Pass 2, narration sync:** qc.py 0 failing (IMAGE/ZOOM/PACE/REUSE/TEXT); placecheck clean.
- [x] **Pass 3, cinematic quality:** opening rebuilt from moving clips, shot-length statistics, sound plan.
- [x] **Pass 4, final render:**
  - final_check on the master;
  - all 24 frame sheets viewed;
  - every freeze inspected on frame strips.

## Corrections made
- Rejected and replaced anachronistic AI stills with new stills or real Commons photos (Veratrum album, the astronomical diary).
- Fake wall lettering on the banquet still was cropped out.
- Removed D crops that landed on clips (REUSE), fixed stretched clips and long holds, and dropped the duplicate coin.
- Map labels were moved off the screen edge and away from the header; the crop on the c324 map was removed.
- Chapter titles in the description are title-cased correctly ("Medius's").

## Credits used (per provider)
- **Higgsfield:** 74.64 of 80 (stills and Hailuo clips; see build/credits_log.json).
- **vidIQ:** 0.

## Meets the standard? Mostly. Every category is at target except pacing (8/10, two slow single-source stretches). There are no accuracy, sync or technical faults.
