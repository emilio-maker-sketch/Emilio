# Furra e Arte Qato: Christmas bakllava ad, round 2 QC report

**File:** `FurraQato_Bakllava_Krishtlindje_16x9_v2.mp4`
**Specs:** 16:9, 1920×1080, 24 fps, H.264 + AAC 256 kbps, **42.4 s**, loudness **−14.3 LUFS** (online standard)

## 1. Editing improvements

| Before (round 1) | Now (round 2) |
|---|---|
| Opened on a slow, static shot of a room | **Cold open (0–2.4 s):** a golden macro of the bakllava layers, a fast push-in and a light glint over the syrup, with a soft festive "shimmer" sound |
| Every shot ran about 5 s with the same 0.5 s dissolve | Shots of **2.4–5.4 s**, with transitions that vary (quick cut, fade, longer dissolve) and are used deliberately |
| Several shots had no camera movement | A **slow push-in on every shot**. The home shot has a **speed ramp** (real time, then 1.6×) |
| No serving close-up | **New shot:** a server lifts one piece, showing the walnut filling and the syrup dripping |
| — | **Match cuts:** round sheet → round tray, and raw tray with walnuts → **match-dissolve** → the baked tray |
| Two hero-shot moves | Three different hero framings: **macro** of the layers (moving across them), **wide** pull-out with **shallow depth of field** and **a light sweep across the syrup** |
| One grade | A warmer, more consistent golden grade (contrast, saturation, warm highlights, vignette) across all shots |
| Music + voice only | **Synced SFX:** shimmer (opening), whoosh (first transition), fireplace (home), kneading, rolling pin, walnuts falling into the tray (×2), sheet being laid, knife/cut on the lift, soft whoosh on the dissolve, sparkle on the logo |
| End card | The end-card reveals are timed to the voice: the logo, then "Furra e Arte Qato" as it is spoken, then the slogan, the CTA and "Gëzuar Festat!" |

The music is ducked automatically under the voice (sidechain), and the whole mix is normalised to −14 LUFS / −1.5 dBTP.

## 2. Albanian pronunciation: what was tested and corrected

**Check method:** every take was transcribed with **Whisper large-v3 (Albanian)** and compared word by word with the script, so errors could be measured objectively rather than only by ear. A lower WER (word error rate) is better.

| Voice / engine | WER | Result |
|---|---|---|
| **Alistair – ElevenLabs v4 (current voice)** | **0.24** | **Best: kept** |
| ElevenLabs Multilingual v2: Brian, Bill, George, Daniel (8 takes, with and without phonetic respelling) | 0.57–0.83 | Strong English accent (ë dropped, ç → "q", "që" → "kë"). **Rejected** |
| vidIQ voiceover (Bill), full script | 0.38 | Worse ("Qato" → "katu", "me" → "në", "Porositni" → "por osip"). **Rejected** |

**Correction made:** the brand name **"Qato"** was coming out as **"Kato"**, a plain k instead of the soft palatal **q**. I regenerated only the phrase "Furra e Arte Qato", using the phonetic respelling **"Kjato"** for the voice engine. (The on-screen text still reads correctly "Qato".) The new phrase was spliced in, loudness-matched, into the original take. Whisper now hears it as "kjato" (palatalised), which is closer to the Albanian q.

### ⚠️ Words I could not verify reliably (flagged, not guessed)

Please have a native speaker listen to these:

| Word in the script | What Whisper hears | Note |
|---|---|---|
| **çdo** (×3) | "gjdo" | The ç may sound softer than intended. This is a common Whisper confusion too, so I cannot verify it |
| **shije / Shija** | "shie" / "shigja" | The j may be weak |
| **siç e do tradita** | "si që do tradita" | The ç at the end of "siç" is not clear |
| **na bashkon** | "në bashkon" | The vowel in "na" may be reduced |
| **bakllava-** (all forms) | "baklava-" | The Albanian **ll** (dark l) is not distinct. No available engine produced it correctly |
| **Krishtlindje** | "kryshtlindje" | A small difference in the vowel i |
| **Porositni bakllavanë** | "porosit një baklavan" | Probably fine acoustically (it is how Whisper splits the word), but please check |
| "Qato" | "kjato" | Fixed (see above), but final confirmation needs a native ear |

## 3. Which parts of the voiceover were regenerated

- **Regenerated:** the phrase "Furra e Arte Qato" (start of the last line). Two variants were made ("Kjato" and "Kiato"); "Kjato" was chosen and spliced in.
- **Tested but not used:** 8 Multilingual v2 takes and one full vidIQ take, all worse than the current voice.
- **Kept:** the other 5 lines from the Alistair (ElevenLabs v4) voice, the best Albanian result available.

## 4. Remaining limitations

1. **No native Albanian voice** exists in any of the services available here (Higgsfield, vidIQ, ElevenLabs via Composio). Some sounds (ll, ç) are therefore not perfect. **Best solution:** record the narration with a native Albanian speaker (even on a phone, in a quiet room). I can swap it into the edit straight away and keep the same timing.
2. **Credits:** Higgsfield credits are now used up (0.05 left), so I could not regenerate the `çdo` lines. With about 1–2 more credits I could try a respelled `çdo` ("chdo").
3. **Authentic photos vs. AI images:** the brief asks to continue using authentic photos of the bakllava. Your original screenshot was low quality, and in the last round you asked for a higher-quality bakllava. So the product shots (macro, wide and serving) are **AI-generated to match your real bakllava** (round tray, radial diamond cut, golden layers, walnuts). They should not be presented as a photo of the actual product. If you send real high-quality photos or video (even from a phone), I will replace them.
4. **Resolution:** the AI video sources are 768p, so the final export is **1080p**. 4K would be an upscale with no real gain in detail.
5. **Contact details:** no phone number, address or social accounts were added, because they were not provided. If you send them, I will add them to the end card.
6. **Logo:** the original logo is used unchanged (aspect ratio preserved, no redesign).

## QC checklist

- [x] 16:9, 1080p, 42.4 s (within 35–45 s)
- [x] Original logo, undistorted
- [x] Albanian text checked (ë, ç correct on screen)
- [x] Message about making the pastry sheets in-house ("Petët i hapim vetë, një nga një" + VO)
- [x] No invented contact details
- [x] Picture and audio the same length, no black gaps
- [x] Loudness −14.3 LUFS, consistent across the ad
- [x] VO intelligible in the final mix (same score as the clean voice track)
- [ ] Native-speaker check of the flagged words (needs you)
