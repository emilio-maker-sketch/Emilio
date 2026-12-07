# Production scorecard: Helike

Film: Helike: The Real Atlantis and the Cities the Sea Swallowed  Render file: delivery/helike/Helike_full.mp4 (master build/full.mp4, 44.2 min)  Date: 7 Dec 2026

| Category | Required | Score | Evidence from the render (timestamps / files) | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 9 | 378 shots, with push-ins, parallax, framed photo cards and chapter cards over moving footage. See 1:41 title, 6:25 chapter 4 card, 11:49 chapter 8 card (sheets 001, 006, 011). | - |
| Visual-to-narration accuracy | 10/10 | 10 | `placecheck.py` clean and no duplicate shot ids after the 06/06b fix. Aigio label over Aigio at 10:05, Polybius at 11:21, Temple of Apollo at 11:45, Thucydides papyrus at 5:55 (scratchpad fixes sheet; sheets 010, 011). | First render had overlays swapped between chapters 06 and 06b; shot ids made unique and re-rendered. |
| Historical accuracy | 10/10 | 9 | All images VERIFIED in review.json, all texts in text_register.json, Canopus label corrected, reconstructions disclosed in description only. One known error remains in the **locked narration**: the Decree of Canopus is 238 BC, narration says 239. | Reported to owner; narration not changed (locked). |
| Maps and geography | 10/10 | 10 | Real lon/lat MapPro maps: Gulf of Corinth 0:05, League of Twelve Cities 2:25, Achaean colonies 3:25, Sparta and Thebes 6:29, League reborn 10:41 (sheets 000-010). Labels checked at full size. | - |
| Motion graphics | 9/10 | 9 | Counters step by 1 for small numbers (26 dead at 19:23), wrapped quote cards (5:55, 12:25, 28:29), timeline at 15:19. | Counter rounding and quote overflow fixed after Pass 4 of the first render. |
| Camera movement | 9/10 | 9 | Slow pushes and lateral drifts on every still; detail crops chained for long holds (Macellum 33:50 to 33:56; Homer 2:17 to 2:21). | - |
| Transitions | 9/10 | 9 | Cross-dissolves on scene changes, hard cuts on shake shots, dip-to-dark into chapter cards; no black gaps (final_check: black = none). | - |
| Sound design | 9/10 | 9 | Music per chapter, impact + rumble on quake shots with ducks, ambience beds; master -14.0 LUFS. Delivery file: -14.4 LUFS integrated, true peak -1.6 dBTP (ebur128). | True peak -0.9 dBTP on master; limiter at encode. |
| Pacing and storytelling | 9/10 | **8** | Median shot 6.6 s (target 4-6 s); 81 stills over 8 s and 9 over 12 s; qc.py PACE fails at 11-07-0 (13.9 s), 15-14-1 (13.6 s) and the stretched clip at 20-03-0 (9.8 s). | Improved from 11 s median to 6.6 s with closer views; reaching 4-6 s needs more pictures (no AI budget left). **Below target, not hidden.** |
| Overall production quality | 9/10 | 9 | final_check: no black frames, only freeze is the deliberate 2.1 s timeline hold at 15:20; possible reuse 19:21/27:05 is two different counter graphics on the same navy ground. | - |

## QC passes completed
- [x] Pass 1, historical accuracy: all images VERIFIED, all texts registered, maps checked at full size
- [x] Pass 2, narration sync: qc.py and placecheck clean (except the 3 PACE items above), plan read against narration
- [x] Pass 3, cinematic quality: shot-length stats, frame sheets, sound plan reviewed
- [x] Pass 4, final render: final_check.py on the master, all 42 sheets viewed; the first render failed and was fixed and re-rendered

## Corrections made
- Shot id collision between chapters 06 and 06b (wrong labels on Polybius and the Temple of Apollo): ids made unique.
- Long quotes ran off screen: QuoteCard wraps and sizes text.
- Four coins on glaring white backgrounds: backgrounds darkened.
- "26 dead" counter counted in tens: counters step by 1 below 200.
- Macellum close-up framed on modern flats: reframed on the columns.
- Master true peak -0.9 dBTP: limiter on the delivery encode.
- Earlier: 26 rejected AI stills, a racehorse photo filed as "Abu Qir Bay", two duplicate Baiae photos, Canopus label, watermark and flag crops.

## Credits used (per provider)
- Higgsfield: 59.46 of the 60-credit cap (credits_log.json)
- vidIQ: 0

## Meets the standard? Mostly. Every category except pacing is at target; pacing is 8/10 (median 6.6 s). One factual error in the locked narration (239 vs 238 BC) is reported, not changed.
