# Lessons log (read before every film; newest first)

## Helike (Dec 2026, in production)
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
