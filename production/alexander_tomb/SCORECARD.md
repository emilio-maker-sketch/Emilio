# Production scorecard: Alexander's Tomb

Film: They Stole Alexander the Great's Body. Then It Vanished.
Render file: delivery/alexander_tomb/Alexander_full.mp4 (master build/full.mp4, 40.3 min, 1920x1080, 30 fps)
Date: 8 Dec 2026

| Category | Required | Score | Evidence from the render (timestamps / files) | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 9 | 365 shots, including 14 AI clips, 61 Commons photos, maps, counters and timelines. The title comes at the end of the cold open. Chapter cards play over moving footage; the chapter 10 card is at 29:57. | - |
| Visual-to-narration accuracy | 10/10 | 10 | `qc.py`: 0 shots failing; 268 of 365 cuts land on a sentence boundary. Checks: carriage details on "At each corner" and "Along the edges" (7:39–8:11); procession on "It headed north-west" (9:39–9:52); Augustus at the coffin on "Both of them were dead" (24:26–24:43); pumps on "pumped out day and night" (35:40–35:57). | Pass 4 found crops on empty sky and one chapter (11) cut from crops of a single photo. Both were recut and re-rendered. |
| Historical accuracy | 10/10 | 10 | Claim register in research.md, checked against primary texts: Diodorus 18.26–28, Strabo 17.1.8, Pausanias 1.6–7, Suetonius Aug. 18, Cassius Dio 51.16 and 76.13, Herodian 4.8.9, Ammianus and Chrysostom. Every image is VERIFIED in review.json. Many AI stills were rejected for anachronisms. Reconstructions are disclosed only in the description. | - |
| Maps and geography | 10/10 | 10 | Real lon/lat maps: the empire, the funeral road from Babylon, Memphis, Ptolemy's march, Actium, the Alexandria sites (alex_sites and alex_sites2) and the hunt map. Labels were checked at full size. | - |
| Motion graphics | 9/10 | 9 | The 64-mules counter, the 41 × 37 m counter at 36:45 (holds its final number for 3.9 s on purpose), the chronology and Sema-dates timelines, the "365" graphic and quote cards with sources. | - |
| Camera movement | 9/10 | 9 | Pushes and drifts on every still. Closer views now frame the subject: carriage figures, mules, the excavation pit and the pumps (verified in a frame grab of the render). | - |
| Transitions | 9/10 | 9 | Cross-dissolves, dip-to-dark into chapter cards, hard cuts on impacts. final_check: black = none. | - |
| Sound design | 9/10 | 9 | Mood music per chapter with crossfades. Short literal effects only: bells, waves, march, fire, door thud, digging, and a stone crack with a duck at the nose break. Master -14.0 LUFS. Delivery file -14.4 LUFS integrated, true peak -2.0 dBTP (ebur128). | Master true peak was -1.1 dBTP; fixed with a limiter at encode. |
| Pacing and storytelling | 9/10 | 9 | Median shot 6.1 s for the film. The first 3 minutes have 41 shots, median 3.9 s. 13 holds exceed 12 s; most are animated maps and timelines (e.g. 6:09, 36:30, 36:55). | - |
| Overall production quality | 9/10 | 9 | final_check on the master: no black frames. Only freeze: the deliberate counter hold at 36:48. One possible reuse (29:57 / 32:45) is the chapter 10 card background, which shows the vault picture used later in the chapter. | First re-render had 60–310 s freezes from splitparts cutting at 25 fps; fixed to 30 fps and re-muxed. |

## QC passes completed
- [x] **Pass 1, historical accuracy:** claim register against primary texts; every image VERIFIED; every on-screen text in text_register.json; maps checked at full size.
- [x] **Pass 2, narration sync:** qc.py 0 failing and placecheck clean; plan read against the locked narration.
- [x] **Pass 3, cinematic quality:** shot-length statistics, opening pace, sound plan.
- [x] **Pass 4, final render:** final_check on every render and every sheet viewed.
  - The first render failed: chapter 11 freeze, sky-only crops, LUFS and true peak.
  - It was fixed and re-rendered, and every fix was confirmed in frame grabs.

## Corrections made
- **Chapter 11 recut:** paragraphs 6–10 had been built from crops of one photo. They now use new Commons photos and the alex_sites2 map.
- **Crops on empty or black sky** (chapters 02, 06, 08 and 12): reframed on the subject.
- **Opening:** added a closer cut on the first Shallalat photo and a lower third on Kom el-Dikka.
- **Chapter card:** "CHAPTER 7B" became "CHAPTER 8"; chapters renumbered 1–13.
- **splitparts.py:** used 25 fps on a 30 fps film, which caused long freezes; fixed.
- **True peak:** limiter at encode.

## Credits used (per provider)
- **Higgsfield:** 99.84 of the 100 credits approved (132 stills = 15.84; 14 Hailuo clips = 84). See build/credits_log.json.
- **vidIQ:** 0.

## Meets the standard? Yes. Every category is at or above target, with evidence from the final render.
