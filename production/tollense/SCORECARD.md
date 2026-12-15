# Scorecard: The Battle No One Wrote Down (Tollense)

Film: Tollense Valley, continuous 3D. Render file: `delivery/tollense/Tollense_full.mp4` (11:57, 1080p30, 21,513 frames). Date: 15 Dec 2026

| Category | Required | Score | Evidence from the render | Fix made if below target |
|---|---|---|---|---|
| Cinematic editing | 9/10 | 8/10 | One continuous 3D world; every shot is a moving camera (final_check sheets 000–007); chapter cards over live 3D | The models are stylised low-poly (figurine warriors, 5:19 horse, 2:43 skull side view). That is the ceiling without 3D-model credits |
| Visual-to-narration accuracy | 10/10 | 10/10 | Labels and counters are keyed to aligned sentence times; chunk drift ≤ 1 frame (0.033 s) over 13 chunks; 8:31 arrowheads now on "a study of the arrowheads" | Ch 9 opening fixed (was an empty frame for 6 s) |
| Historical accuracy | 10/10 | 10/10 | Pass 1: every on-screen label checked against `research.md` (1996 find, 2007 excavation, 12,000+ bones, ≈150 people, 750–1,000+ dead, 2,000–5,000+ fighters, 31-object kit, 2019/2024 studies, 14 genomes) | none needed |
| Maps and geography | 10/10 | 10/10 | Natural Earth land, relief and rivers; Tollense, Bavaria and Moravia pins at real coordinates (8:49); "> 500 km" route; Egypt, Hittites and Mycenae rings (3:13–3:25) | none |
| Motion graphics | 9/10 | 9/10 | Counters (0:31, 2:19, 6:01, 6:55–7:07), radiocarbon/causeway timeline (4:19), the 54 vs 4,700+ comparison (8:37), DNA tokens (9:49) | none |
| Camera movement | 9/10 | 9/10 | final_check freezedetect: 0 fails after the fix; ground clamp, no camera inside hills | 3 holds of 7–11 s (7:57, 8:14, 9:05) given push-ins; ch 8–9 re-rendered |
| Transitions | 9/10 | 9/10 | 0.22 s dips at cuts, chapter-card swells, zone changes (valley/studio/map) motivated by the narration | none |
| Sound design | 9/10 | 9/10 | −14.0 LUFS, true peak −1.4 dB; score cue per chapter, ducking, whooshes on cuts, riser and boom on the title, battle crowd and march beds | none |
| Pacing and storytelling | 9/10 | 9/10 | Cold open (bone → 12,000 bones → 500 km → title by 0:58); a hook question per chapter; ends on the arrowhead still in the bone | none |
| Overall production quality | 9/10 | 8/10 | Clean and consistent, and no frame errors, shaking or overlaps on any sheet | Asset realism (skull, horse, people) is below a Momento-style render. It needs real 3D models (credits) |

## QC passes completed
- [x] Pass 1, historical accuracy: all labels checked against research.md; reconstructions are marked "Reconstruction" on screen, no AI labels
- [x] Pass 2, narration sync: labels keyed to sentence times; frames 21,513 vs 21,512 expected; per-chunk drift ≤ 1 frame
- [x] Pass 3, cinematic quality: contact sheet of each of the 13 chunks reviewed; ch 9 opening reframed
- [x] Pass 4, final render: `final_check.py` clean (no black, no freeze fails, no reuse, −14.0 LUFS); all 8 sheets viewed

## Corrections made
- Ch 9 opening: the arrowheads now appear on the first sentence and are framed (was a dark, near-empty frame for about 6 s).
- Three camera holds (7–11 s) found by final_check: push-in keys added; ch 8 and ch 9 re-rendered.
- Ch 0 re-rendered with the rebuilt skull, mandible and arrowhead position.

## Credits used (per provider)
- Higgsfield: 35.25 (narration, ElevenLabs voice) of a 76 budget
- vidIQ: 0; all visuals procedural and free; music Kevin MacLeod (CC-BY) plus original cues

## Meets the standard?
Yes on accuracy, sync, maps, sound and QC. It is below target (8/10) on cinematic editing and overall quality because of the stylised procedural models, which cannot be fixed without 3D-model credits.
