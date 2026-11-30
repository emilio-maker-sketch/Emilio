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
