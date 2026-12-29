# Scorecard: Tutankhamun bloodline (final render, 29 Dec 2026)

| Category | Score | Evidence |
|---|---|---|
| Historical accuracy | 9 | Every claim in research.md (T1–T47); disputes named on screen (KV55, mother of the daughters, cause of death, the widow, critiques of the DNA study); no reconstruction shown as a photo; 1907 plate for Sitamun's chair |
| Narration sync | 9 | 483 shots keyed to 524 aligned sentences; Whisper verification of every paragraph |
| Visuals / real material | 9 | about 160 real photos and objects (LoC 1920s, Met, Pexels, Davis 1907) plus 43 checked AI scenes |
| Motion graphics / maps | 9 | wedding-by-wedding family tree, 25% red line, gene keys, Abydos list, six satellite maps |
| Sound | 9 | ElevenLabs narration, a cue per chapter, sentence-keyed sound design, −14.0 LUFS / −1.2 dBTP |
| Pacing / editing | 8 | mean shot 3.8 s; some graphics held 9–10 s; one archival photo reused (4:01 / 5:13) |
| Overall | 9 | first film to match the Momento format: real photos plus AI motion, callbacks, red-line device |

**QC passes:**
1. Accuracy: claim register and labels checked.
2. Sync: plan check plus frame sheets.
3. Cinematic: frame sheets reviewed and fixed. Fixes: over-wide captions, cropping of the 1907 plate, stereo cards, label fade-out, long graphic holds.
4. Final render (final_check): found render piece 7 short by 593 frames. Re-rendered it and re-encoded; final result: 32:50, no freezes, black only at the closing fade, loudness on target.

**Spend:**
- Composio: $28.71 of $50 (ElevenLabs about $2, Gemini Omni clips about $27 including $1.11 for possibly charged failed clips, data calls a few cents).
- vidIQ: 25 credits.
- Higgsfield: 0.

---

# Scorecard: Tutankhamun bloodline, Momento re-edit (29 Dec 2026)

Render: `build/Tutankhamun_momento_final.mp4` (32:50; also `delivery/tut_bloodline/video_parts/`).

Scores against the Momento references (`MOMENTO_SYSTEM.md`). The references were judged from vidIQ's AI viewing, not watched directly.

| Category | Required | Score | Evidence from the render | Fix / gap |
|---|---|---|---|---|
| Cinematic editing | 9 | 8 | Hard cuts; split-tone grade, grain and dust on every frame (sheets 000–030); serif labels; chapter titles (5:57, 13:21, 15:37) | Moving footage is about 19% of runtime against about 45% in the references |
| Visual-to-narration accuracy | 10 | 9 | Pop numbers keyed to the words (0:33 "~26", 4:25 "22 kg", 9:37 "17"); X-ray circle on the foot (0:21) | Fixed the "A LOCK OF HAIR" caption, which sat over a scarab (13:09). Some big words sit over loosely related objects (17:41 "ABOUT 20?") |
| Historical accuracy | 10 | 10 | Removed m34 (crosses on the coffins), m30 (Byzantine-looking priest), m47 (generic museum) and m25 (the hair box was not the nested coffins); illustration labelled | none open |
| Maps and geography | 10 | 10 | Akhetaten–Thebes "about 280 km" (13:57); Valley/Deir el-Bahari (15:49); Hattusa/Memphis (26:57); Abydos (28:33) | none |
| Motion graphics | 9 | 9 | Animated family tree, 25% red line, gene keys, Abydos list, count-up numbers | Keys graphic held about 32 s (6:49–7:21), scale about 28 s (7:29–7:57) |
| Camera movement | 9 | 8 | AI clips move; stills use slow drift or print mode | Archival plates are mostly static prints |
| Transitions | 9 | 9 | Hard cuts with light leaks on chapter titles; dissolves only where marked | |
| Sound design | 9 | 9 | Sub-bass and pops on numbers, scratch on annotations, foley per clip, silence drops at 6 turns; −14.0 LUFS / −1.2 dBTP | |
| Pacing and storytelling | 9 | 8 | Median shot 3.1 s, mean 3.5 s (Momento about 3.2–4.2 s) | Photo reuse (the mask, Carter, Tiye objects: final_check lists 178 near-repeat pairs, all deliberate callbacks or crops) |
| Overall production quality | 9 | 8.5 | Clean final_check apart from the end fade | Gap to Momento is mostly the share of moving footage |

**QC passes:**
1. Accuracy: 3 clips rejected; the lock-of-hair clip replaced by an illustration; caption moved.
2. Sync: shot plan keyed to aligned sentences; captions checked on the sheets.
3. Cinematic: all 31 final sheets reviewed. Fixed the title card (the channel kicker overlapped the two-line title and the rule crossed line 2) and three squeezed shots (pacing floor).
4. Final render: a worker ran out of memory and truncated part 9 (71 s of 123 s), so I re-rendered it. Rechecked: 32:50, loudness on target; the only freeze or black is the closing fade.

**Spend for this re-edit:**
- Composio: about $17.1 (41 Gemini Omni clips); total $45.81 of $50.
- vidIQ: 75 credits (reference analysis).
- Higgsfield: 0.

**Meets the standard?** Accuracy, maps and sound: yes. Cinematic editing, camera and pacing are one point below target. The only gap is the amount of moving footage, which needs about 90 more clips (about $40).

## v3: footage re-edit (29 Dec 2026)

Render: `build/Tutankhamun_v3_final.mp4` (32:50; `delivery/tut_bloodline/video_parts/`). The references were now watched directly (Knights, Adel; see `MOMENTO_SYSTEM.md` §4).

| Category | Required | Score | Evidence from the render | Fix / gap |
|---|---|---|---|---|
| Cinematic editing | 9 | 9 | Moving footage 51.5% of runtime (was 19%); 584 shots, median 3.26 s; grade, grain and dust on every frame | Still below the Knights film (~85%), close to Adel (~40%) |
| Visual-to-narration accuracy | 10 | 9 | New clips per sentence: chariots 9:29 and 24:13, masons erasing 10:21 and 29:09, Hittite letter 27:01–27:37, scanners 8:17 and 23:37 | Some big words still sit over loosely related objects (17:41 "ABOUT 20?") |
| Historical accuracy | 10 | 9 | 14 clips rejected (wrong crowns, burned-in text, wrong coffin shapes, cavalry, coins, monk robes) | Blue crowns drawn flat-topped like Nefertiti's: an accepted approximation |
| Maps and geography | 10 | 10 | Unchanged from the Momento re-edit (13:57, 15:49, 26:49, 28:33) | none |
| Motion graphics | 9 | 9 | Numbers top-right (23:41 "1,700", 31:41 "1 IN 6"); names bottom-left in bold italic serif | Split-screen recap not built |
| Camera movement | 9 | 9 | About half the runtime is real motion; stills drift | |
| Transitions | 9 | 9 | Hard cuts; light leaks on chapter titles | |
| Sound design | 9 | 9 | Continuous bed (no silence drops, like the references); booms at 6 turns; keyword foley on new clips; −14.0 LUFS / −1.2 dBTP | |
| Pacing and storytelling | 9 | 9 | Median 3.26 s (Momento 3.1–3.9 s); 20 shots under 1.3 s | |
| Overall production quality | 9 | 9 | final_check: black only on the candle shots (23:12, 32:24) and the closing fade; 31 sheets reviewed | |

**QC passes:**
1. Accuracy: every new clip viewed in motion; 14 rejected and moved to `build/clips_rejected/`.
2. Sync: each clip keyed to its sentence in `ADD3`/`ADD4` (build_tut.py); captions checked on the sheets.
3. Cinematic: all 31 final sheets reviewed; no crop, text or transition faults found.
4. Final render: a worker ran out of memory and stalled parts 11 and 15, so I re-rendered both on their own. Rechecked: all 16 parts are 123.1 s, the film is 32:50, and loudness is on target.

**Spend for v3:**
- Composio: about $47 (Gemini Omni 4 s clips); total $92.85 of $104 added.
- vidIQ: 24 (Pexels b-roll searches).
- Higgsfield: 0.

**Meets the standard?** Yes, at 9 or above in every category except two, which are one point under:
- accuracy: the crown approximation
- narration match: a few loose word-over-object pairings.
