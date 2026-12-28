# Tutankhamun bloodline: pre-production record

- **Script:** approved v2, 4,389 words, 17 chapters. Locked.
- **Narration:** ElevenLabs Multilingual v2, voice "Daniel", via Composio. 186 paragraphs, 32.8 min with pauses. Every paragraph was transcribed back with Whisper (small.en); no misreadings, only number formatting.
- **Sentence analysis:** `build/sentences.txt` (524 sentences, each with its duration). Every claim is mapped to `research.md` T1–T47.

## Visual plan (`tools/build_tut.py`, 483 shots)

**Real images first:**
- Library of Congress (64): 1920s tomb photographs, Carter, Carnarvon, the Abydos list.
- The Met (68): Hatshepsut's reassembled statues, a head of Tutankhamun, Tiye's marriage scarab, two Amarna letters, linen from the embalming cache, Ptolemaic queens.
- Pexels (29): the mask, the KV62 burial chamber, Deir el-Bahari, the Hattusa Lion Gate.
- Davis 1907 plates: Sitamun's chair, front and back.

**Reconstructions:** 43 Gemini Omni clips, used only where no photograph can exist (the 1925 workroom, embalming, Amarna being built, the Hittite messenger, the chisel erasures). Every clip was checked on frame strips. Trims applied:
- c04 candle shot: first 4.5 s only, before an inaccurate mask appears.
- c12 army shot: first 3.5 s only, infantry and no chariots.

**Graphics:**
- Family-tree states, built wedding by wedding: the Ahmose pair, the Thutmose experiment, Amenhotep III and Tiye, and Tutankhamun's parents, wife and daughters.
- The inbreeding scale with the 25% red line.
- The two-keys gene diagram.
- The Abydos list with the four missing rulers.
- The Gabolde cousin loops.
- Text cards for the bodies with no free photograph: the Elder Lady, the Younger Lady, the KV55 coffin, the lost ring.
- An illustrated card for the two small coffins.

**Maps (MapPro, Sentinel-2):**
- Egypt to the Valley of the Kings.
- The Theban west bank (the cache).
- Thebes to Amarna (about 280 km).
- Egypt to Hattusa.
- Prince Zannanza's route, marked illustrative.
- Abydos.

**Badges:** 29 date and place stamps (`clock.json`).

## Sound (`tools/mix_tut.py`)
- One cue per chapter, from the Kevin MacLeod library plus channel score.
- Voice ducking.
- Sound design keyed to sentences: steps, candle, knives, marching, chisels, hooves, heartbeats at the reveals.
- Loudness: −14 LUFS, true peak −2 dBTP.

## Grade
- A warm documentary grade on stills and AI clips; maps ungraded.
- Archival 640–1024 px photographs are shown as framed prints on a blurred background, never over-zoomed.
