# Lessons log (read before every film; newest first)

## The Tomb Robbers' Trial (31 Dec 2026)
- **First results (owner's analytics, 45 h after upload, 76 views):** 636 impressions, CTR 2.5% (the owner used their own thumbnail), 84% of views from Browse, so YouTube is recommending it; about 10x the Tutankhamun film's first days. Retention: about 40% gone in the first 30-40 s, then flat at 25-33% to 15 min, then a step down to about 17% when the main trial story ends (the papyrus in the statue, about 15:20) and the "it never stopped" epilogue begins. Small bumps at about 5:10-5:50 line up with the dense tomb ledger and the tallies (viewers replaying to read). Actions for the next film: open on the single strongest image and line (the burning coffin or the confession), not a roll-call of names; keep the title card out of the first minute's hook; end within about 2 minutes of the climax; keep text-heavy graphics large and short. Sample is small; re-check at 7 and 28 days.
- **Chapter titles over text graphics:** the chapter card stays up from cgap before the chapter to 1.8 s into it. Three chapters opened on a text graphic (the mayors card, the split screen, the tomb ledger) and the two texts overlapped. Before rendering, list every shot under each chapter title and swap out any graphic or captioned shot there (script in this film's session; add it to film.py check next time).
- **Caption stacks:** a five-name list ("Seti I ... Amenhotep I") left the fifth name alone for 1.85 s because POP_MAXLINES was 4. Set it to 5; check every pop is 3 s or longer after any plan change.
- **Wikimedia Commons rate limits:** the API and Special:FilePath both returned 429 for hours (also through Composio Surf). Do not work around it. Fetch photos at the very start of a film, slowly (tools/slowcommons.py: one request per 75 s, long back-off), and plan honest alternatives early. 13 planned photos were replaced by graphics, reconstruction holds and Met CC0 objects.
- **Labels on reused photos:** the Tutankhamun film's 1908 Library of Congress photo was relabelled "royal mummies today, Cairo", and a 1936 photo said "Today". Re-read the source title of every reused photo before writing its kicker.
- **Container restarts kill renders:** check every part's frame count after a restart (two parts were cut short); tools/rerender.py re-renders chosen parts and re-joins all 16.
- **Crops that hide a problem:** a crop meant to remove a modern-breed dog still showed it on the end frame of the push-in. Check both the start and end crop boxes, not only the first.
- **Higgsfield:** 949.5 of 1000 credits: about 200 stills at 1.5 (2k, including references and regenerations) = 301.5, and 162 four-second clips at 4 = 648. Budget stills at 1.5, not 1.

## Alexander's Tomb (Dec 2026)
- **Pass 4 catches what QC tools miss.** `qc.py` and `placecheck.py` were clean, but the frame sheets showed:
  - closer views ("D" crops) framed on empty or black sky (02 carriage sunset, 06 Sema, 12 corniche);
  - one chapter (11) built almost entirely from crops of one photo, which final_check flagged as a freeze.

  Before rendering, check every "D" crop against its source picture. Never chain more than three crops of one photo.
- **Detail crops on AI stills:** place them on the subject (carriage, mules, people), never on the top half of a sunset or night sky.
- **Partial re-renders:** `tools/splitparts.py` trims unchanged chapters frame-exactly out of the previous full render. Use it to re-render only the chapters that changed. Do not delete `build/parts` before the final render is accepted.
- **Before starting a long background render,** finish the whole Pass 4 review and collect every fix, so it only renders once.
- **Higgsfield split:** 132 stills (15.84 credits) plus 14 Hailuo clips (84 credits) made a 100-credit film. Clips go in the opening and at the key moments; stills and Commons photos cover the rest.
- **Opening:** the first 3 minutes have 41 shots (median 3.9 s), against 6.1 s for the whole film. Front-load the clips and maps.
- **Chapter numbering:** a sub-chapter file (07b) printed "CHAPTER 7B" on its card. Number chapters in the script, not from file names.
- **Thumbnails (measured, 9 Dec):** the two-panel STOLEN / FOUND? thumbnail with four text elements got 0.7% click-through. Busy split layouts with several small text lines fail at phone size. Use one subject, one word or two, high brightness and saturation (the style of the channel's best video). Check every thumbnail at 320 × 180 before delivery.
- **Channel's proven packaging (owner's analytics, 10 Dec) - use this by default:** the two most-viewed videos (Hypogeum 8.4% CTR, 3.6k views; Longyou 7.2%, 3.4k) have NO text on the thumbnail. Each is one immersive, warm golden-lit interior of the place with deep symmetrical perspective (tools/thumb_immersive.py). Titles name a specific searchable place plus a mystery ('The Underground Temple That Sings — Secrets of Malta's Hypogeum'). 45-62% of their views come from YouTube search. Text-heavy, face, arrow and split thumbnails all got 0.7-2% on this channel.
- **Titles:** put the hook in the first 40 characters; phones cut the rest.
- **Git:** never commit `build/audio` wavs (1.4 GB push failure). Ignore build scratch per film from the start.

## Helike (Dec 2026)
- **Commons search:**
  - Multi-word queries often return nothing or junk ("Helike" matches the plant Heracleum).
  - Run several rounds: specific, then broad, then exhibition or museum names.
  - Check every title and description. Unidentified museum photos ("Egyptian Museum 9") cannot be used.
- **No free photos for some subjects:**
  - the Thonis-Heracleion statues (copyright)
  - the Atlit-Yam well
  - the Aigio 1995 damage
  - the Olous walls.

  Plan the alternatives in pre-production; never relabel another object.
- **Wikimedia rate limits** (429) after heavy searching: download with a patient backoff (`tools/getpicks.py`) and do not search and download at the same time.
- **Soul Cinema fails on:**
  - ancient ships (dragon prows, galleons, ornate railings)
  - specific artefacts (a statue becomes a mermaid, a stele grows a ball)
  - dark night prompts (unreadable)
  - Neolithic people (stereotyped grass skirts)
  - "19th-century" scenes (railings, which are correct for 1817 only)

  Write prompts around details and wide views instead.
- **Maps:**
  - Labels at the frame edges or under the header are not caught by eye on 640 px sheets. Run the label-box check on the end frame of every map.
  - Zoomed satellite maps (zmax 11–14) show blocky tiles or dark sea-mask polygons; check every one at full size.
- **Pacing (found in pre-production, 7 Dec):**
  - The first Helike script had 234 shot lines for 44 minutes (median hold 11 s). Count shots per minute before generating anything: aim for about 8–9 per minute (a 45-minute film needs about 400).
  - `tools/paceview.py` shows every paragraph with its holds. `tools/addshots.py` inserts shots by anchor. `tools/autobeats.py` adds closer views to holds over 8.5 s.
  - With no credits left, closer views and extra Commons photos only brought the median down to 6.6 s. Plan the shot count in the script.
- **Soul Cinema, second round (7 Dec):** 26 of 64 stills were rejected. Each reason, and the prompt fix:
  - Egypt: domes and minarets → write "no domes, no minarets".
  - Roman shields drawn round → describe "large curved oval shields". This failed twice: avoid Roman legion scenes.
  - 19th-century scenes: utility poles and modern clothes → write "no people", and look for poles.
  - "1960s diver": modern kit → avoid.
  - Atlantis: medieval castles → avoid.
  - "Greek town on a grid": rows of temples or a modern village → avoid.
  - Any boat: a modern motorboat → write "no boats".
- **Wikimedia downloads:**
  - upload.wikimedia.org answers Python's urllib with a 429 "robot policy" error. curl with the same user agent works, so `getpicks.py` now uses curl.
  - 1920 px thumbnails are refused. Use 1280 px or 960 px.
  - Thumbnails of files smaller than the requested width fail. Fall back to the original.
- **Check Commons titles; a match on the name is not enough:** "Abu Qir Bay" was a racehorse. Two picks were the same file under different names (`baia_floor` = `baiae_underwater2`).
- **Graphics:** maps and counters were rendered at 6 s and then slowed in the edit. Render every graphic at its screen time (set `dur` in gfx.json from the timeline and scale the camera keys).
- **Disk:** `git lfs prune --verify-remote` freed 5.6 GB of old, already-pushed LFS copies without touching any working files.
- **Narration fact check:** the Canopus decree is dated 238 BC, but the narration says 239. This was reported to the owner. The on-screen label carries no date.
- **Narration:** script errors found after recording (the "four small cities of the coast") must be caught in the claim check before approval. Approved narration may not be changed.

## Antioch (Dec 2026)
- A portrait of a real person must exist before a sentence leans on that person's face. The consul shot had no portrait; the owner accepted it.
- The YouTube description limit is 5,000 characters: move the full credits to the pinned comment.
- The true peak rose after the AAC encode: always run the alimiter recipe and re-measure.
- The full render needs disk space: purge this film's `build/parts` and `build/prep` before re-rendering.

## Earlier films
See `QC_RULES.md` (Carthage AI-image faults, Sample H viewer feedback, Legends clip fixes).

## Who Killed Alexander the Great? (13 Dec 2026)
- **Worked:**
  - Cold open from moving clips with 2–4 s cuts.
  - Short cards (title 3 s, chapter 2 s, no lead): this answers the tomb film's 2:45–4:30 drop.
  - The real astronomical diary as evidence.
  - A theories timeline for the science chapter.
- **Weak:**
  - Two paragraphs carried by one clip plus its closer views for 40+ s (scholar 19:37, wounded soldier 23:45).
  - Plan at least two distinct sources for any paragraph longer than 25 s.
- **Process:**
  - Background renders stop at 2 h. The video stage finished, but final_check and the encode were cut off.
  - Always resume from the first unfinished stage (resume.sh), not from the start.
- **Voice (owner, 13 Dec):** the Kokoro bm_lewis voice sounds "bad". For the next film (Hagia Sophia), offer an ElevenLabs voice test through Higgsfield text2speech_v2 before narrating:
  - test Arthur, Desmond and Fraser on the cold open, about 1.8 credits each;
  - full narration costs about 0.003 credits per character;
  - get the owner's budget first.

## The Hidden Tunnels Beneath Hagia Sophia (13 Dec 2026)
- **Worked:**
  - The ElevenLabs Desmond voice, chosen by the owner from three tests. It used most of the 110-credit budget, so clips were limited to the key scenes.
  - The tighter paragraph gap (`LEAD, GAP = 0.6, 0.9` in edit.py) cut 26.4 to 25.2 min with no lost words. The paragraph wavs already carry about 0.4 s of silence.
  - Labels were checked against sources. Two misleading ones were fixed before the render: the map kicker (Constantinople was founded in 330, not 360) and the Fossati lithograph caption next to the line about Justinian's dome.
- **Weak / recurring:**
  - **Commons file titles can be wrong.** "Hagia Sophia at dusk" showed the Blue Mosque, with six minarets. Look at every photo before marking it VERIFIED; never trust the title.
  - The REUSE check counts a D crop of a clip as another showing of that clip. Crop a different source, or move the anchor.
  - 8 of the 36 Commons downloads failed on the first try. Rerun `getpicks.py`; it only fetches the missing ones.
- **Process:**
  - The render hit the 2-hour background limit again, at chapter 13 of 17. engine2 keeps finished segments, so `resume.sh` (render.sh from the video stage on) carries on where it stopped.
  - For a film over 20 min, start with resume-from-video in mind, or split the video stage across two background tasks.
  - Low disk: delete only the regenerable `build/audio` of films already delivered, and only with the owner's OK.

## 390 Skulls Under a Roman Arena (Cartagena, 15 Dec 2026)
- **Worked:**
  - The Met Open Access API (`tools/fetch_museums.py` with new `cg_*` topics) filled the picture gaps for free, with no rate limit. It found a 1539 engraving of the actual capture of Cartagena (Pencz), Continence of Scipio prints and plates, Fantuzzi's Roman army on the march, Neptune prints and real Roman and Iberian objects.
  - Each label was checked against the museum record.
  - The free graphics carried the numbers: counters (390, 22, 35, 8,000, 500, 20), a three-possibilities timeline and an amphitheatre close-up map.
- **Weak / recurring (fix in tools before the next film):**
  - **`crop=` in plan/p1.py is ignored.** edit.py reads crops only from review.json (`crop` field). Three rejected regions reached the first render:
    - the modern harbour in the arena still;
    - imperial rectangular shields in the battle still;
    - the fires in the skull pit, at the very end.
    - Rule: put every protective crop in review.json and check the frame at that time on the sheet.
  - **A closer view (D) of a cropped still is low-res.** apply.py sizes D against the full source width, but edit.py applies it inside the parent crop. After a protective crop, use D widths of 0.85 or more, or no D.
  - **commons_meta.json race:** a background `upget.py` loop rewrites the file from a stale copy. Do not edit it while `retryget.sh` runs, or re-add entries afterwards.
  - **Wikimedia 429 (rate limit):** only standard-width thumbnails (1280px) on upload.wikimedia.org came through, about 30% per round, and a container restart killed the loop. Start the slow retry loop on day one. Use The Met / AIC for anything that does not need to show the real place.
  - Graphic review keys must be `g_<id>` (the motion filename), not `<id>`; otherwise every M shot is skipped as unreviewed.
  - Chapter titles in narration json need the "CHAPTER N: NAME" form for the cards.
  - A Commons file title that 404s on its description page means the licence can't be confirmed. Drop that photo (the Hannibal re-enactor photo was removed).
- **Budget:** narration took 60.7 of 80 Higgsfield credits. Plan picture sources assuming no more than about 20 credits for stills and clips when the voice is ElevenLabs.

## The Battle No One Wrote Down (Tollense, 15 Dec 2026), first continuous-3D film
- **Worked:**
  - One Three.js world (valley, studio, map zones chosen by camera height) rendered frame by frame for the whole 11:57 timeline. No slideshow stills: the camera never stops being in a 3D space, which answers the owner's "3d animation should be continuous" note.
  - Every label, pin and counter is keyed to aligned sentence times (`S(ch, i)`), so narration sync is exact by construction. Chunk drift across 13 chunks stayed within ±1 frame.
  - Chapter chunks (`tools/render3d.sh N ...`) make fixes cheap: re-render only the chapter you touched (≈10 min per chapter at 2 fps, 4 workers).
  - `final_check.py` freezedetect caught three 7–11 s camera holds that the contact sheets did not show. Run it before calling a 3D film done.
- **Weak / recurring (fix before the next 3D film):**
  - **Procedural organic models are the ceiling.** Skull (side view), horse and figurine warriors read as stylised/low-poly. With no 3D credits, keep organic hero objects off-screen or in silhouette, or budget ~3–12 credits per hero model (Higgsfield text-to-3D) next time.
  - **Camera holds:** a gap of more than ~6 s between keys leaves the camera nearly still (the past-last-key drift decays). Rule: no key gap over 6 s inside a shot; add a slow push-in key.
  - **Empty openings:** an object that "appears on" a later sentence leaves the first sentence over empty frame. Bring the subject in on the sentence that names it.
  - Shading: `merge()` must keep the source normals; instanced crowds that move need `frustumCulled = false`; valley camera must be clamped above the terrain.
- **Process:**
  - The 2-hour background limit stopped the full render at chunk 11 of 13. Render in two background jobs (chunks 0–6, 7–12) from the start.
  - Disk is the constraint (≈1.3 GB free): delete `build/r3d/video.mp4` after the encode; never commit `mix3d.wav` (131 MB, rejected by GitHub).
- **Budget:** narration 35.25 Higgsfield credits (ElevenLabs Desmond); everything visual was free (procedural 3D, Natural Earth map, Kevin MacLeod / original score).
- **Owner feedback after delivery (16 Dec):** "the skull still is fake animated, looks terrible" and "in the beginning you show animation for 0.5 sec then show real photo".
  - Rule: never show a weak procedural model of a famous object when a real, openly licensed photo of a comparable object exists. Search Openverse first (`api.openverse.org`; Wikimedia and Flickr results with licences); label it "for comparison".
  - Rule: an insert at the film start must be opaque from frame 0 (`hard_in` in tools/photo_inserts.py), never a cross-fade over a fraction of a second of something else.
  - Flickr's image host blocks this server (403/429); use the Wikimedia copy of the same file when Openverse lists one.

## POV: You Live in Pompeii (18 Dec 2026), first "POV: Ancient Deaths" episode, real images only
- **Worked:**
  - Owner said 3D hurt retention, so this film uses only real material. The Met Open Access and the Art Institute of Chicago (api.artic.edu, IIIF at www.artic.edu) gave public-domain photos of the casts, paintings of eruptions, villa frescoes buried in 79, coins minted in 79 and Roman objects, with no rate limits.
  - New engine `pompeii_pov/tools/film.py`:
    - shots keyed to sentence indices; sub-pixel Ken Burns; running clock; number cards; chapter cards; lower thirds with credits;
    - automatic split of holds over 5.2 s; motion floor; automatic reframing of repeated image+framing.
  - Local Kokoro narration at speed 0.85 gives the length exactly; timeline.py measures it before any image work.
- **Weak / recurring:**
  - Wikimedia, Openverse and Flickr all rate-limited this server (429/403) for a whole day. Plan without Commons: museum APIs first.
  - Disk filled twice (full-resolution museum downloads). Always resize on download (2400 px) and keep at least 2 GB free before a render.
  - **GitHub LFS budget exceeded on 18 Dec:** the final mp4 could not be pushed. It was sent to the owner directly and kept locally (ignored in git). The owner must raise the LFS budget, or deliveries move elsewhere.
  - A satellite zoom closer than about zoom 12 (Sentinel-2) is blurry: do not use it for a single building.


## Tutankhamun bloodline (Dec 2026): first Composio-funded film
- **Worked:**
  - ElevenLabs "Daniel" at about 150 wpm via Composio; 4,400 words gave a 32.8 min film for about $2.
  - Whisper back-transcription catches misreads.
  - Gemini Omni 720p clips at $0.56 each were consistently clean. 41 of 43 were usable untrimmed; 2 needed trims.
  - Library of Congress (`www.loc.gov/pictures`, no known restrictions) and the Met v1.1 API replace Wikimedia when Commons is rate-limited (429).
  - Pexels via Composio GetAnyAPI gives modern colour photos (the mask, KV62).
- **Needed fixes:**
  - The Met API moved to `/v1.1/search`, and its images come from `images2.metmuseum.org`.
  - LoC images come from `tile.loc.gov`, which also rate-limits: fall back to the 640 px previews and upgrade slowly.
  - Archive.org serves files from rotating data nodes; allow the node it names.
- **Editor:**
  - AI clips need fps-aware playback and a cap at the clip's end.
  - Low-resolution archival photos must use print mode, not Ken Burns.
  - Stereo cards need a left-half crop.
  - Big captions must auto-fit the frame width.
  - Lower thirds must fade out before the cut.
- **Git:**
  - Never commit while a mix is writing `_mix_pre.wav` (722 MB blocked the push).
  - Keep `build/maps` and `build/gfx` out of git; they regenerate from code.
  - Commit narration mp3s and paid clips: they are paid assets.
- **Script:** Momento's style transfers well: callbacks (mosquito, skull fragments, Hatshepsut's statues), one recurring number (the 25% red line), and a "why didn't they stop" chapter.

## Tutankhamun v3 footage re-edit (29 Dec 2026)
- **Worked:**
  - Measure the footage share by the source path of each shot, not by a motion classifier (it read 69% where the truth was 19%).
  - 4-second Gemini Omni clips at $0.28 are the cheapest way to move from stills to motion; insert them as extra shots and don't stretch them.
  - Free Pexels clips via `vidiq_find_broll` (1 credit per search) cover today's sites. Download them with curl, because ffmpeg can't use the proxy.
- **Weak:**
  - About 20% of generated clips were unusable: Tiye in Nefertiti's crown, burned-in text, wrong coffin shapes, a European crown, cavalry, coins, monk robes.
  - Name crowns explicitly in prompts. The blue crown still comes out flat-topped, so accept that or use a real relief instead.
- **Owner feedback (30 Dec):**
  - Big words came too often in a row and cut away before their animation finished: 24 of 54 were under 2.5 s, and the shortest was 1.1 s.
  - Fixed in the engine with a minimum 3 s hold and stacked list captions; see QC_RULES.
- **Recurring:**
  - Rendering with 3 workers still ran out of memory once in a 2-hour render. Check part durations after every render and re-render short parts on their own.
  - Use 2 workers for films over 30 minutes.

## Tutankhamun Momento re-edit (29 Dec 2026)
- **Worked:**
  - `momento_fx.py` look: split-tone grade, grain, dust, serif lower thirds, pop counters, annotations, chapter titles.
  - Hard cuts by default.
  - A pacing floor in `segments()`: no new still under 1.3 s.
  - 39 Gemini Omni clips via Composio, at about $0.42 each.
- **Moving footage:** about 19% of runtime, up from 14%. 45% would need about 90 more clips (about $40) for a 33 min film. Budget clips by runtime share, not by count.
- **Render crash:**
  - One pool worker was killed for running out of memory (about 3.7 GB per worker).
  - The `multiprocessing.Pool` hung forever and left a truncated part (p09 was 71 s instead of 123 s).
  - Fix: after any render, check every part's duration against N/16 frames before concatenating, and re-render only the bad part. Use 3 workers, or watch memory, for clip-heavy films.
- **Title graphic bug:** the old `card_title.png` had the channel kicker drawn over line 1 of a two-line title, with the gold rule through line 2.
  - It shipped in the earlier delivery and was caught only on the final-render sheet.
  - Rule: check every two-line card at full size before rendering.
- **Accuracy catch:** a big caption ("A LOCK OF HAIR") sat over a Tiye scarab and implied the scarab held the hair.
  - The lock-of-hair clip (m25) showed an octagonal box, not the real nested human-shaped coffins, so it was dropped. The caption now sits on a labelled line-drawing illustration.
  - Rule: a big caption naming an object must sit on that object, or on a neutral background.
- **Still weak:** heavy reuse of photos (the mask, the Carter photos, Tiye objects) under different crops, and long holds on animated diagrams (the keys graphic about 32 s, the coefficient scale about 28 s). More real photos or clips are needed there.
