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
- **Narration:** script errors found after recording (the "four small cities of the coast") must be caught in the claim check before approval. Approved narration may not be changed.

## Antioch (Dec 2026)
- A portrait of a real person must exist before a sentence leans on that person's face. The consul shot had no portrait; the owner accepted it.
- The YouTube description limit is 5,000 characters: move the full credits to the pinned comment.
- The true peak rose after the AAC encode: always run the alimiter recipe and re-measure.
- The full render needs disk space: purge this film's `build/parts` and `build/prep` before re-rendering.

## Earlier films
See `QC_RULES.md` (Carthage AI-image faults, Sample H viewer feedback, Legends clip fixes).
