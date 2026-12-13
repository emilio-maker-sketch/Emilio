# Production scorecard: The Hidden Tunnels Beneath Hagia Sophia

Render file: delivery/hagia_sophia/HagiaSophia_full.mp4 (master build/full.mp4, 25.2 min, 1920x1080)
Date: 13 Dec 2026

| Category | Required | Score | Evidence from the render | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 8 | 216 shots: 86 Commons photos, 61 closer views, 54 stills and graphics, and 15 moving clips. The cold open is the tunnel, the dome and the priest legend, with the title at 1:21. Portrait photos sit in a blurred pillarbox. Moving footage is thin for a 25-minute film because the voice used 65 of the 110 credits. | Not fixable within budget (109.8 of 110 spent). Logged in LESSONS.md. |
| Visual-to-narration accuracy | 10/10 | 10 | qc.py: 0 failing; placecheck: 0 wrong places. Checks: Dandolo's slab on his grave (8:33); runes on the Varangian line (13:21); the obelisk-base guards (13:37); the cistern counter "336" (6:05); the restoration timeline (17:25); "ABOUT 420 metres" (18:09). | - |
| Historical accuracy | 10/10 | 10 | Every photo was viewed and VERIFIED; the Blue Mosque photo titled as Hagia Sophia was rejected. 35 lower thirds were checked in text_register.json. Map kicker corrected (founded 330). The Fossati caption was made unambiguous. Reconstructions are disclosed only in the description. | - |
| Maps and geography | 9/10 | 9 | Real lon/lat maps: Rome to Constantinople (1:33) and the old city with Hagia Sophia, Topkapi, the Hippodrome and the Basilica Cistern (6:01). Labels checked at full size. | - |
| Motion graphics | 9/10 | 9 | Two timelines (1:45 churches 360–537, 17:25 discovery 2025–Nov 2026) and three counters with sources (336 columns, 3,000 tons, 420 m). The timeline labels were cut off at the frame edge in the first render; this was fixed and re-checked in the final file. | Fixed (gfxclip inset, chapters 1 and 9 re-rendered). |
| Camera movement | 9/10 | 9 | Pushes and drifts on every still; closer views on the subject (mosaics, the Dandolo slab, the runes, the omphalion). | - |
| Transitions | 9/10 | 9 | Dissolves; dip-to-dark into the chapter cards. final_check: black = none, freeze = none. | - |
| Sound design | 9/10 | 8 | 24 music cues, one mood per chapter, with crossfades and ducking under the voice. Master −14.0 LUFS / −1.4 dBTP; delivery −14.3 LUFS / −2.5 dBTP. There are no ambience or effects beds (soundplan: 0 sfx), so the tunnel scenes have no drip or echo. | Not added in this pass; logged. |
| Pacing and storytelling | 9/10 | 9 | Median shot 6.6 s, longest 13.4 s, 34 shots in the first 3 min. The tighter paragraph gap cut 26.4 to 25.2 min. 17 chapters from the dome to the 2026 discovery. | - |
| Overall production quality | 9/10 | 9 | final_check: 0 fails, no black frames, no freezes, no possible reuse. All 24 frame sheets were viewed and the fixed graphics re-checked in the delivery file. | - |

## QC passes completed
- [x] **Pass 1, historical accuracy:** review.json, text_register.json, maps checked, two narration points flagged to the owner (below).
- [x] **Pass 2, narration sync:** qc.py 0 failing (IMAGE/ZOOM/PACE/REUSE/TEXT); placecheck clean.
- [x] **Pass 3, cinematic quality:** pacing statistics, sound plan, clip and reuse checks.
- [x] **Pass 4, final render:**
  - final_check on the master;
  - all 24 sheets viewed;
  - the timeline edge clipping was found and fixed, re-rendered and re-checked in the delivery file.

## Corrections made
- Blue Mosque photo (p_hs_dusk2) rejected.
- Map kicker changed from AD 360 to 4TH CENTURY AD.
- Fossati lithograph caption rewritten.
- REUSE, PACE and clip-stretch fixes; 35 lower thirds registered.
- Paragraph gap tightened.
- Timeline end labels moved off the frame edge.

## Narration flags for the owner (approved narration not changed)
- Chapter 8: "Their pictures showed dark water and old brick vaulted, but little more" is not verified in the sources.
- "The director of the museum made a strange discovery" is a simplification (the find was published in 1946).

## Credits used (per provider)
- **Higgsfield:** 109.8 of 110 (voice 70.8 including tests, 5 Hailuo clips 30, stills 9.0; see build/credits_log.json).
- **vidIQ:** 0.

## Meets the standard? Mostly. Accuracy, sync, graphics, pacing and technical quality are at target. Cinematic editing and sound design are 8/10: there is little moving footage because the budget went to the voice, and there are no ambience beds.
