# Documentary QC rules (permanent, every film)

Accuracy comes before aesthetics. A scene that fails any check below is fixed or removed before delivery.
Each rule exists because a mistake happened. The tools enforce the rules; the eye checks are still done by hand.

## Workflow (do not skip steps)
1. **Narration first.** Write and time the narration. Every shot line sits under the sentence it illustrates.
2. **Exact subject per shot.** The shot line names the subject, place, period and grade. A general topic is not a subject.
3. **Verify every image by looking at it.** Do not trust the filename, the folder or the generation prompt.
   - Record the result in `review.json`: `VERIFIED`, `UNCERTAIN` or `REJECTED`, with a note.
   - Only `VERIFIED` images can reach the timeline. `edit.py plan` drops everything else and lists it in `build/skipped.json`.
4. **Mark the subject.** Every verified image gets a `focus` point (and an optional `focus2`) marked on a grid sheet (`tools/gridsheet.py`).
   - All zooms, pans, detail framings and crops are computed around that point.
   - There are no automatic "interest" guesses and no generic centre zooms.
5. **Register every word on screen.** Quotes, attributions, numbers, dates, labels, map names, split labels and lower thirds go in `text_register.json`, each with its source.
   - `qc.py` fails any text that is not in the register.
   - A quote that is also spoken must match the narration word for word, or be marked as reviewed indirect speech.
6. **Run `tools/qc.py`.** It writes `QC_REPORT.md`, a scene-by-scene table with an image / zoom / text / sync status for every shot.
   - Nothing is delivered while it reports failures.
7. **Render, then inspect the render.** Run `tools/aisheet.py` and look at every AI image at full size. Extract a frame from the middle of every shot and the end of every transition, and look at all of them on sheets.
   - Check maps for geography, text for spelling and overlap, and zooms for subject framing.
   - Run blackdetect and loudness (`qc.py --render`).
8. **Review the whole film again** before export. Fix in place; do not redesign scenes that pass.

## Picture-to-words rules
- **The picture shows what the narration is naming, when it names it.** If a sentence says "Petra", "the pyramids of Giza" or "the Colosseum", that place is on screen while those words are spoken, not a different site, a generic ruin or the previous picture.
- A sentence that lists several places gets one picture per place, each pinned to its words with `{at: first words}` on the shot line. The cut lands on those words.
- Comparisons show both sides ("steeper than the pyramids of Giza" cuts to Giza, then back).
- Never write a line about a place for which there is no verified picture. Change the line, or find the picture.
- Run `tools/placecheck.py` after `edit.py plan`. It lists every picture on screen while a different place is named. Fix each one, or record in `placecheck_ok.json` why it is right (for example "Ugarit's harbour, where ships from Crete and Egypt came").
- No picture is shown in more than two framings in a row. If a paragraph is longer than its pictures, find more pictures; do not stretch one.
- Reuse a verified asset under a new shot id with `{src: build/photos/<file>}` (or `{src: gfx/<id>}` for a map), so that edits never re-attach images to the wrong lines.

## Image rules
- The image must show the subject being spoken about, in the right place and period.
  - Africa is not Athens. A Punic city is not a Greek acropolis or a whitewashed Aegean island.
  - Third-century BC Rome had no medieval round towers.
  - Ancient galleys had rams and oar banks; they were not Viking longships.
- Reject an image when any of these appear:
  - AI-generated writing or gibberish lettering.
  - Anachronisms: domes, minarets, pointed arches, medieval crenellated castles, paper books, feather quills, modern piers, roads, trousers or buildings.
  - The wrong people for the claim.
- Cropping a small flaw out is allowed. Record the crop in `review.json` and check the cropped frame.
- Use a real photograph or artwork only when its title and its content both confirm the subject. If the location cannot be confirmed, reject it.
- AI reconstructions are artistic interpretations. Never present them as photographs or archival records, and say so in the description.
- If no verified image exists for a sentence, use an accurate neutral visual (a map, a diagram, a text-free texture), not a borrowed or approximate picture.
- No image is reused outside deliberate detail beats.
- A photo of a modern reconstruction (a replica ship) or of a site as it is today (a medieval castle on an ancient hill) carries a lower third that says so, e.g. "a modern reconstruction" or "today".
- A split-screen label must describe what its picture actually shows (a stele is not an urn).
- After the render, re-check every AI image at about 1000 px or larger (four per sheet at 1400 × 788 each), not as thumbnails or 640 px frames: the 640 px pass on *The Fall of Carthage* missed 38 more faults. Look at the background, the wrists, the feet and every hand-held object as closely as the subject. Reject on sight:
  - wristwatches (check every bare wrist), stirrups, denim trousers, modern cups and mugs, food wrappers, chef's knives, modern anvils
  - Viking-style dragon-prow longships and rope-ladder shrouds, cast-iron bollards, drain grates, pop-up gazebo canopies
  - pointed or horseshoe arches, agave and other New World plants, Renaissance or modern buildings behind a "period" street
  - satellite dishes, air-conditioning units, power lines and utility poles, electric light in windows
  - electric cables, wall lamps, street lamps, metal railings, glass lanterns, glass bottles
  - sunglasses, metal-nib pens, printed paper or maps with fake lettering, patio umbrellas
  - domes, church bell towers, medieval round towers and castle walls, great helms, valved brass trumpets
  - apartment blocks, marinas with white motorboats, concrete buildings, modern field patterns behind a "period" scene
  - AI images made to look like a real excavation or archive photograph

## Zoom and crop rules
- The subject stays in frame for the whole move. Pans and tracks travel toward the subject, never away from it.
- Detail beats are framings centred on the marked subject (or `focus2`), at no more than about 1.6× enlargement.
- Low-resolution sources (under about 900 px across the used area) get no detail beats.
- Never crop out faces, the main object or key architecture. Never stretch or distort.

## Text rules
- Never invent a quotation. Use a published translation of the ancient text, mark it "(translated)" and cite book and chapter.
- Paraphrase is narration, not a quote card.
- Dates and numbers come from the claim register in `research.md`. Approximate dates carry "c.", and timelines are in chronological order.
- Map labels are checked against coordinates. Distances are computed, not guessed.
- Every map is inspected on a check sheet (`build/gfxcheck`, last frame) at full size. Look for:
  - labels hidden by routes, pulses or the camera zoom
  - a city label with no dot
  - shading that misses land it should cover (Picenum, Sardinia), or that covers places it should not (all the Balearics, Spain before the Barcids)
- Territory polygons run out into the sea so that the land mask draws the coast. Inland borders are softened and the map says "borders approximate".
- No decorative text. If a piece of text cannot be verified, leave it out.

## Technical rules
- Script edits must not shift shot ids silently. `shotlist.py` refuses until assets and `review.json` are renamed.
- No gaps between shots, no black stretches outside intended dips, loudness about -14 LUFS with true peak under -1 dB.
- Keep a backup of anything replaced (`build/gen_rejected`, `build/clips_rejected`).
- Credit only the photos that are actually on screen. `package.py` reads them from the timeline.
- No still holds longer than about 8 s. When a graphic outlasts its animation, the tail is split into several reframings of the last picture, each kept above 900 source pixels across.
- `qc.py` also compares file contents, so one picture saved under two names counts as a reuse.

## Added 30 Nov (viewer feedback, Sample H)
- A shot never reappears after a title or chapter card. The shot before a title ends when the title has faded in. It must not keep running underneath and flash up as the title fades out (fixed in engine2.render_segment).
- Never reuse the same clip within about a minute, and never under a title right after it was on screen.
- Don't use AI clips that morph or look fake (e.g. a face appearing out of smooth sand). Prefer real photos or a believable clip.
- Photos of objects are framed so the whole object is visible; no tight crops of seals or tablets.
- Chapter openers: 5 s card plus 1.5 s before the narration. Never 10 s or more of music only.

## Added 1 Dec (viewer feedback on Ancient Legends: "same image for 20 s", "sped-up video")
- Match Sample H's pace: a new picture about every sentence. Sample H has a median shot of about 4 s and a maximum of about 10 s. Target a median of 4–6 s. `qc.py` fails any still over 13.5 s and any animated graphic over 22 s (PACE). The 8 s rule above was never enforced, because engine 2 films each picture as one continuous move. The pace is set in the script, by giving every sentence its own picture with an `{at:}` anchor.
- No two pictures of the same person within a minute, even when they are different files (e.g. two portraits of Schliemann at 0:01 and 0:30).
- Watch every clip at normal speed before use. Check what happens in the part actually shown: buildings growing, crowds rushing or morphing are rejected.
- A clip plays at its natural speed, stretched at most 1.5 times. Show each clip at most twice in a film, and never twice within 5 minutes (`qc.py` REUSE clip).
- Anchors inside a paragraph must follow the narration order (`tools/scriptedit.check_order`). An out-of-order anchor silently gives a shot 0 s, which then makes its neighbour a long hold.
- Frame QC means watching motion (`tools/annot.py`, clip strips at playback rate), not only sampled stills.
- Tall pictures (narrower than 1.2:1: statues, paintings, manuscript pages, tondos) are shown whole, centred at 92% of frame height over a blurred, darkened copy of themselves, with a slow straight push. They are never cropped to a widescreen strip (`edit.prep_image`, `engine2.Shot2`). Before 1 Dec, 40% of the shots in Ancient Legends were cropped this way.

## Added 15 Dec (Cartagena)
- **No burned-in captions** (owner, 15 Dec: the reference channel uses YouTube subtitles). Deliver `build/captions.srt` as `<Film>_subtitles_en.srt` and upload it to YouTube instead of relying on auto-captions.
- **Pre-render frame check is mandatory.** After `edit.py prep`, build a contact sheet of every prepared frame (build/prep/*.npz `img`) and review it before the video stage. Crops, faces cut at the chin, blank paper and anachronisms are caught here, not in the 2-hour render.
- **Protective crops go in review.json (`crop`)**, never only in the plan: edit.py ignores plan `crop=` on G/P shots.
- A closer view (D) of a cropped still must be ≥0.85 of its parent, or it drops below 900 px.
- Never run two renders/encodes at once on this disk; check `df` (≥3 GB free) before the mux.

## Big-word captions (owner feedback, 30 Dec 2026, Tutankhamun)
- A big word stays on screen for at least 3.0 s, and its pop-in and count-up animation must finish before the next cut takes it away. Captions run on their own timeline (`momento_fx.schedule_pops`), not on the shot underneath.
- No rapid-fire big words. Words that come within 6 s of each other build up as one list caption: each line pops in on its word, with a maximum of 4 lines. Separate captions are at least 1.2 s apart.
- Check: print the caption schedule (`film._pops_init()`) before rendering. No caption may hold under 2.3 s after its last line appears.
