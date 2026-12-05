# Ancient World Files — unified editing style (Dec 2026)

Built from two references, both by the channel "Um Documentário":
- **R1** "Os primeiros humanos" (youtu.be/TWRBYSRcHu4). Studied through 348 storyboard frames, the full transcript and vidIQ's AI viewing (see REFERENCE_ANALYSIS.md).
- **R2** "A tragédia de Miyako" (youtu.be/ZVgiR9yIcGo), a disaster film and the closest model for the Antioch film. Studied through the full transcript (vidIQ) and a scene-by-scene AI analysis of the edit (Higgsfield video analysis, 5 Dec 2026).

**What I could not do.** YouTube blocks downloads from this server, so I have not watched either video frame by frame myself. Observations about motion and sound come from the two AI analyses, and are marked as such in REFERENCE_ANALYSIS.md.

## Comparison

| | R1 (human origins) | R2 (Miyako tsunami) | What we take |
|---|---|---|---|
| Shot length | 3–6 s, 8–10 s in reflective passages | 4–7 s, rarely under 3 s, drone shots 8–10 s | Median 4–6 s; never under 3 s; long holds only on aerial "breath" shots |
| Where cuts land | Voice rhythm and music beats | End of the narrator's phrase, with the image held a beat; act turns on music shifts | Cut on phrase ends (`{at:}` anchors); big turns on a music change |
| Picture mix | ~80–85% AI video, ~12–15% graphics, almost no real photos | ~65–70% AI video, 15–20% stills with 2.5D, 5–10% real, ~5% graphics | **Moving footage for every reconstruction beat.** Real photos and artefacts stay real (our accuracy rule), shown with 2.5D depth rather than flat zooms |
| Camera | Slow drone pushes, orbits, macro tracking, no handheld | Constant-speed drone glides, low tracking along structures, macro rack focus; **synthetic shake only during the quake** | The same, plus a shake layer that switches on only for the earthquake |
| Disaster staging | — | Domestic details first (a rattling glass, a clock), then a wide high view of the impact, then a slow, grey aftermath | Lamp flames, dust falling from a roof beam, a cup shaking → high wide shot of the city falling → ash-grey dawn |
| Motifs | — | Bookends: the sea wall, the tsunami stones, the calm horizon | **Mount Silpius above the city** and **the river Orontes** as recurring "calm" cutaways; the **Tyche of Antioch** as the city's emblem across the centuries |
| Graphics | Flat maps with pill labels, navy explainer panels, CONTEXT cards with sources, condensed chapter titles | Gold "CAPÍTULO XX" kicker with a thin line over a big white title; lower-left CONTEXT box with source; burnt-in key phrases; clock and date stamps | Gold kicker + white condensed title; CONTEXT box with source line; **time stamps** ("13 DECEMBER, AD 115 · BEFORE DAWN"); key-phrase titles |
| Transitions | Hard cuts; short dissolves between eras | ~90% hard cuts; dissolves only for time shifts and into documents; brief exposure flashes at seismic peaks; dip to black at act turns | The same |
| Grade | Warm teal and orange, clean | Act by act: warm calm → cold grey rupture → night with orange fire → ash dawn → neutral present | Grade set per section, not one look for the whole film |
| Sound | Orchestral pads, sub-bass drops, nature ambience, music-only breaks | Piano and cello minimalism, ticking, sub-bass risers; **music drops out at the moment of impact**, leaving rumble and wind; silence for grief | Section-specific beds; the score stops at impact; foley on details (lamp, dust, stone); silence after the death tolls |
| Human scale | "Imagine…" passages | Named people and hands, between aerial shots | Real named people from the sources only (Trajan, Pedo, Malalas, Euphrasius, Justin, Evagrius). **No invented characters.** Hands and details for anonymous townspeople |
| Hook | — | Calm wide → date → time → the cause → the false safety → "this is the story of…" → cut to black → title | The same structure, with ancient facts |

## Rules that do not change
- Accuracy rules (QC_RULES.md) override style. R2 invents witnesses and quotes; we never do.
- No on-screen AI labels. AI reconstructions are never presented as photographs or records. The description says which scenes are reconstructions.
- The narration, once recorded, is never edited, shortened or re-voiced.

## Tool per task
- **Moving reconstructions:** Higgsfield. Soul Cinema still (0.12 cr), verified by eye, then image-to-video with Hailuo 2.3 Fast (4 cr per 6 s at 768p) or Hailuo 2.3 (6 cr) for hero shots.
- **Real objects, places and people:** Wikimedia Commons, with 2.5D depth parallax (engine2).
- **Ancient maps:** docgfx (real coordinates, approximate borders marked). **"Where is it today" maps:** mapcast (modern borders, labelled as today).
- **Titles, CONTEXT boxes, time stamps:** docstyle (PIL), Inter Display.
- **Narration:** Kokoro (local), voice bm_lewis.
- **Music:** existing CC BY tracks plus ElevenLabs Music via Higgsfield for section cues. **Effects:** local sfx library.
- **Assembly and render:** engine2 plus FFmpeg (x264, AAC, true-peak limiter).

## Budget
- At most 60 credits per day per provider. Every spend is logged in `antioch/build/credits_log.json`.
