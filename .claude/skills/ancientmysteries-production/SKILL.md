---
name: ancientmysteries-production
description: Mandatory production workflow for every AncientMysteries (Ancient World Files) documentary. Use for any new video, re-edit, improvement, render or delivery in this repository, before touching the timeline.
---

# AncientMysteries production workflow

This applies to every video, with no shortcuts for short or minor films. Accuracy rules override style rules.

Reference documents (read them at the start of each project):
- `production/STYLE_GUIDE.md`: the editing style taken from the Documentario references.
- `production/REFERENCE_ANALYSIS.md`: shot lengths, the picture mix, grades, sound and the hook structure.
- `production/QC_RULES.md`: every rule that came from a past mistake.
- `production/LESSONS.md`: recurring mistakes. Read the newest entries first.

## Stage 0: set-up
- Create `production/<film>/` by copying the latest film's `tools/` and configs (`bible.json`, `film.json`, `music.json`, `edit.json`, `docgfx.json`).
  - Start the film with empty `review.json`, `text_register.json`, `places.json` and `placecheck_ok.json`.
- Create `build/credits_log.json` with a budget per provider: `{"budget": {...}, "spend": [{"provider", "what", "credits"}]}`.
  - Check the owner's per-film cap and the 60-per-day-per-provider limit.

## Stage 1: pre-production (no editing before this is done)
Fill in `production/PREPRO_TEMPLATE.md` as `production/<film>/PREPRO.md`:
1. Read the entire approved script.
2. Analyse it sentence by sentence. For each sentence, record:
   - the people, places, events and dates it names
   - the claim, checked against the claim register in `research.md`.
3. For each sentence, plan the visual:
   - **real** (Commons photo or artwork, verified by title and content)
   - **reconstruction** (Higgsfield still and then clip; period, architecture and clothing researched first)
   - **map**: docgfx with real coordinates for ancient maps, mapcast for "today" maps
   - **graphic**: counter, timeline, CONTEXT box, or time stamp.
4. Mark the sequences that need moving footage, such as hero shots, disasters and openings, and spend credits there first.
5. Plan the sound for each section: the music bed, where the score stops at impact, foley details and silences.
6. Plan the grade for each section (calm, rupture, night, aftermath, present).

## Stage 1b: pacing budget (before any generation)
- Count the shot lines against the target of about 8–9 shots per minute of film. Run `tools/shotlist.py`, then `edit.py plan`, then `tools/paceview.py <chapters>`.
- Add shots until no still is held longer than 8 s without a closer view.
- Check every closer view ("D x0,y0,x1,y1") against its source picture before rendering: it must frame the subject, never empty or black sky. Never chain more than three closer views of one photo (final_check reads it as a freeze).
- Spend credits only after the count is right. Remember that about 40% of Soul Cinema stills fail review.

## Stage 2: assets
- **Photos:** `getpicks.py` downloads with curl at 1280 px. Check every downloaded file on a labelled sheet, because names lie (a racehorse called "Abu Qir Bay"). Then use `tools/autophoto.py` with a queries file, then contact sheets, then picks, then `tools/getpicks.py`.
  - Look at every candidate. Reject a picture when its title or content does not confirm the subject.
  - If no free photo exists, change the visual: use a map, a different real subject, or an honest reconstruction. Never relabel a different object.
- **Reconstructions:** Soul Cinema stills (prompts carry the negative list from `QC_RULES.md`).
  - Review them on sheets, then animate only verified stills.
  - Check every clip in motion on frame strips for morphing, fake detail, modern objects and dragon prows.
  - Ships, statues of specific artefacts, and lettering fail often. Avoid them or prefer real photos.
- **Maps:** set each graphic's `dur` to its screen time (no slowed clips). Render every map, then check its last frame at full size and run the label-collision check (`mapcast`, docgfx).
  - Check: labels inside the frame, clear of the header, not overlapping; geography correct; borders marked approximate.
- **Narration:** Kokoro, voice bm_lewis, speed 0.92. Once the script is approved, never regenerate it.

## Stage 3: edit
- Order: `shotlist.py --accept-ids`, then `edit.py plan`, `placecheck.py`, `qc.py`, `edit.py prep`, `soundplan.py`, `edit.py video`, `edit.py audio` and `edit.py mux full`.
- Style targets:
  - median shot 4–6 s, never under 3 s, still holds 8 s or less
  - mostly hard cuts on phrase ends; dissolves only for time shifts; dip to black at act turns
  - shake only during quakes
  - one picture per place named, pinned with `{at:}`
  - no image reuse; a clip at most twice, at least 300 s apart.

## Stage 4: the four QC passes (all are mandatory)
1. **Historical accuracy.** Check every image, reconstruction, map, date, label and graphic against `research.md` and the sources. Mark each one VERIFIED in `review.json` and register every text in `text_register.json`.
2. **Narration sync.** Run `qc.py` (SYNC, REUSE, TEXT) and `placecheck.py`. Then read the plan against the narration sentence by sentence.
3. **Cinematic quality.** Check pacing, shot lengths, camera moves, visual variety, transitions, graphics, grade and sound, using frame sheets and the audio plan.
4. **Final render.** Run `python3 production/tools/final_check.py <film.mp4>`. It checks black frames, freezes, loudness and true peak, writes a frame sheet every 4 s, and reports repeated frames. Look at every sheet.
   - Check crops, text, transitions, audio glitches and narration mismatches.
   - Fix everything, re-render the affected parts, and run the pass again.

## Stage 5: deliver
- Encode with x264 at 3400k (maxrate 6000k) and AAC 256k, with faststart.
- Loudness: about -14 LUFS, true peak at -1.2 dBTP or lower (use the alimiter recipe in `RENDER_CHECKLIST.md`).
- Put the deliverables in `delivery/<film>/` via LFS:
  - the mp4
  - README
  - description under 5,000 characters, with chapters and the reconstruction disclosure
  - pinned_comment.txt with the full credits
  - titles, tags and a thumbnail.
- Fill in the scorecard (`production/SCORECARD.md`) with evidence. Any category below target goes back to Stage 3 or 4.
- Add lessons to `production/LESSONS.md` and improve this skill or the tools.
- Report to the owner:
  - the QC passes done and what was corrected
  - the scorecard
  - credits used per provider
  - whether the film meets the standard.

## Continuous-3D films (Tollense pattern, `production/tollense/world/`)
- One Three.js page for the whole timeline; key every label and camera move to aligned sentence times; render per chapter with `tools/render3d.sh N ...` (two background jobs for a film over ~6 min of chunks, because of the 2-hour limit).
- Camera: no gap over 6 s between keys inside a shot (add a slow push-in); clamp the camera above terrain; the subject named in a sentence must be on screen during that sentence.
- Models: `merge()` keeps source normals; moving instanced meshes need `frustumCulled = false`. Keep weak procedural organic models (skulls, animals, people) small, distant or brief.
- Before delivery: frame counts against `round(total*30)`, contact sheet per chunk, then `final_check.py` (its freeze test catches camera holds the sheets miss).
