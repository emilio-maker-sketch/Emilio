# Editing audit — why the current edit still looks like a slideshow

Measured on the 4-minute sample (intro + Ugarit, `delivery/lost_civilizations/sample_new_intro_and_ugarit.mp4`, "Version A").
The narration is final and is not part of this audit.

## What the numbers say

| Measure (37 shots, 4 min 06 s) | Version A |
|---|---|
| Transitions that are a plain cross-dissolve | 28 of 37 |
| Camera moves that are a flat 2D zoom or pan on one photo (push / pull / drift) | 28 of 37 |
| Shots that are the *same picture* re-cut at another framing ("beats") | 10 of 37 |
| Shots with any motion inside the picture | 2 (AI clips, decoded at 1152 px and upscaled, so soft) |
| Sound effects in 4 minutes | 17, of which 5 are paper rustles |
| Audio channels | mono: the editor reads every file as mono, so even the stereo music is collapsed |
| Music changes | at fixed half-chapter points, not on story moments |
| Moments of deliberate silence or a reveal hit | 0 |

## Why it looks basic (causes in the code, not just symptoms)

1. **Every picture is one flat plane.** `frame_of()` remaps the whole image with a zoom and offset, plus a ±14 px depth "nudge". Foreground and background move together, so a push-in looks like a digital zoom, not a camera moving through a place. There is no layer separation, no occlusion and no perspective change.
2. **Moves are straight lines.** `camera()` interpolates one zoom value and one offset with a single ease. There are no curved or two-stage paths (wide → subject → second subject), so every shot has the same rhythm.
3. **Long sentences are solved by cutting to the same photo again.** Beats re-frame the picture and dissolve to it, which reads as repetition, not as a new shot.
4. **The pictures never move inside themselves.** Skies, haze, smoke, light and dust never change, apart from a few dust dots in "gold" scenes.
5. **Transitions are chosen from a short fixed menu, mostly dissolves.** Nothing links the outgoing and incoming shot (no matched subject position, no depth or mask reveal, no map-to-place move).
6. **Statistic cards blur the previous picture and put text in the middle.** That is a dead frame every time, often over an unrelated picture.
7. **Chapter cards and the title are text on black.** They stop the film instead of opening the next sequence.
8. **The grade is a per-scene colour matrix, grain and vignette.** There is no highlight bloom, halation or film tone curve, so photos keep their flat, digital, "museum website" look.
9. **Sound is a music bed plus a few generic loops.** Mono, no ambience that follows the place being shown, no build-up before a reveal, no silence on the punchlines ("It was an alphabet." / "Then it had burned.").
10. **Real footage cannot be used well.** Clips are decoded to 1152 × 648 and upscaled. There is no footage library and no way to choose an in-point.

## What is technically missing, and what is done about it

| Missing capability | Status |
|---|---|
| GPU or local video generation model (real AI motion from the reconstructions) | **Not available.** The machine has 4 CPU cores and no GPU. Paid AI video (about 4 credits per 6 s clip on Higgsfield) was declined, so real AI motion cannot be added without that budget. |
| Real moving footage of these sites | Wikimedia Commons searched: almost nothing usable (one 100 s walk through the Siq at Petra). That clip is used where the narration says "a hidden valley in Jordan". |
| Layer separation for 2.5D | Built: depth model (already installed) → 3 depth layers + sky layer, with the hidden background filled in, so near layers move past far ones and occlude them. |
| Perspective camera | Built: per-layer dolly scale (near grows faster than far), lateral parallax, curved multi-stage paths, handheld noise for tension. |
| Environmental motion | Built: drifting sky, depth haze, light shafts, dust in 3 depth planes, rising embers and smoke. Each one is used only where the picture and the grade call for it. |
| Linked transitions | Built: subject-matched dissolve, depth-mask reveal, map-to-place zoom, whip pan, cut-on-impact. |
| Graphic identity | Built: statistics and dates over the live picture, animated lower thirds, chapter openers and title over the moving first picture. |
| Stereo sound design | Built: stereo mix, place-based ambience, a riser and low hit into reveal lines, music pulled back for punchlines, and a chapter sting. |

---
# Audit 3, 30 Nov: why Sample D still looked basic, and what Sample E changes

## Why it still looked basic (findings)
1. **Too little real motion.** Sample D had 7 moving clips; everything else was a still with a 2.5D camera move, and stills read as a slideshow however well they move. The reference is about 80–85% moving footage.
2. **Shots were too long for the words.** Holds ran 7–26 s, so the picture stayed on one subject while the narration moved on (Petra → Indus → Troy in 20 s with three photos; "Ships from Cyprus, Crete and Egypt… caravans… tribute… palace" on one harbour shot).
3. **Maps were flat and static.** There was no terrain, no routes, and nothing animated with the words. "Between empires", "tribute to the Hittite king" and "one great city after another was burned" were never shown on a map.
4. **Explanations were told but not shown.** The 30-sign alphabet, the six languages and the 3,000-year gap were only narrated, or shown as a single number card.
5. **Sound was generic.** Beds were picked from keyword matches. Graphics and key moments had no sound, and the destruction paragraph kept the calm "wonder" music.
6. **On-screen AI labels** (now banned by the brief) broke the immersion.

## What was built (reusable for every film)
- `tools/docgfx.py`, driven by `docgfx.json` and referenced from shot lines as `{src: gfx/<id>}`:
  - **MapPro**: Natural Earth shaded-relief terrain, a coastal shallow-water glow, real rivers, and a keyframed camera. It adds region names, place pills, animated routes with travelling arrowheads (sea, land, tribute and letters styles), and destruction markers that flare one after another. Each map has a header and a small honest footnote ("Routes are schematic", "Dates are approximate").
  - **Timeline** (the gap counts up as a bar grows), **Alphabet** (the 30 Ugaritic signs, then their Latin values), and **Pills** (named items with a source line). Each is drawn over a blurred real photograph.
  - Every element is timed to a phrase of the narration (`"at": "Crete"`), and the engine resolves it to the moment those words are spoken.
- Shot lines take `{in: s}` to start a clip a few seconds in, which skips a model's warm-up or morph.
- Moving clips get their own gentle push, pull or drift on top of their own motion.
- AI lower-third labels are removed at the engine level. Reconstructions are disclosed in the description instead, never on screen. Lower thirds now name only places, objects and dates.
- **Sound:**
  - new synthesized effects: digging, hooves, a stone slab, map pops, fire flares, letter ticks
  - every graphic element is heard: labels pop, routes whoosh, cities flare
  - punchline titles get a riser and a sub hit
  - a 25 s or longer tension paragraph now changes the music

## Footage
- 13 new 6-second moving shots (vidIQ, MiniMax H3, 520 plan credits), each written for one specific sentence: the slab lifted, the pottery in the tomb, the mound, the city, the roof on fire, the Siq in 1812, Schliemann's trench, the 1929 dig, the fennel, the caravan, the tablet lifted from burnt earth, the scholar with a magnifier, and the enemy ships.
- 6 new real photographs: an Amarna letter (Met), Mohenjo-daro in 1924, the Baal stele (Louvre), the Great Isaiah Scroll, plus Hattusa and Knossos from the library.

## Limits (honest)
- Moving shots in the 4-minute sample: about 20 of about 60 shots are real motion (13 new + 7 earlier); the rest are real photographs and graphics. That is far more than before but less than the reference, because artefacts and sites are kept as **real photographs** for accuracy.
- AI clips are 6 s long. Two of them morph in their first seconds and are used only from the stable part.
- Terrain on close zooms is soft, because the relief raster is 1/30° per pixel.
