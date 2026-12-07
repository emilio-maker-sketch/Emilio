# Channel analytics diagnosis: 2026-12-07

**Source:** YouTube Analytics API v2 (`ids=channel==MINE`) and Data API v3. All calls were made in this session on 2026-12-07 and were read-only. yutu has no analytics command, so the API was called from Python with a short-lived token.

**Windows** (both end on 2026-12-06, the last full day):
- 90 days: 2026-09-08 to 12-06
- 28 days: 2026-11-09 to 12-06

**Engaged views.** Since 2026-08-27, YouTube counts a long-form view from the first frame. That means a feed autoplay counts as a view, so **engaged views** are the honest number to compare.

**Not available:** impressions and click-through rate are **not in the public API**. They are only in YouTube Studio (Reach tab), so this report does not guess them.

**Shorts.** The channel has one Short ("The Oldest Temple on Earth", 14 s, 2 views in 90 days). The `creatorContentType` report puts every view in both windows under `videoOnDemand`, so there is no Shorts traffic to separate. The API refused `creatorContentType` as a filter on the per-video report, so videos were classed by length: ≤ 3 min is a Short.

## 1. Channel totals

| Window | Views | Engaged views | Watch minutes | Avg view duration | Avg % viewed | Subs gained / lost |
|---|---|---|---|---|---|---|
| 90 days | 10,280 | 4,055 (39%) | 31,731 | 7:24 | 17.0% | 36 / 6 |
| 28 days | 2,660 | 1,461 (55%) | 17,306 | 10:47 | 21.7% | 15 / 3 |

The last 28 days hold 55% of the 90-day watch time on 26% of the views. The new films are watched for longer, but they reach few people.

### By week

| Week starting | Views | Engaged | Watch min | Subs + | Subs − | What was uploaded |
|---|---|---|---|---|---|---|
| 09-08 | 3,549 | 978 | 5,093 | 7 | 1 | end of the Sept burst (about 12 films, 05–17 Sep) |
| 09-15 | 2,046 | 525 | 3,527 | 7 | 0 | |
| 09-22 | 391 | 166 | 774 | 0 | 0 | no uploads, 18 Sep to 24 Nov |
| 09-29 | 320 | 178 | 815 | 2 | 0 | |
| 10-06 | 389 | 227 | 1,061 | 2 | 0 | |
| 10-13 | 264 | 139 | 889 | 1 | 2 | |
| 10-20 | 243 | 137 | 826 | 0 | 0 | |
| 10-27 | 242 | 149 | 918 | 2 | 0 | |
| 11-03 | 204 | 117 | 546 | 0 | 0 | |
| 11-10 | 203 | 129 | 631 | 1 | 0 | |
| 11-17 | 196 | 97 | 561 | 0 | 0 | |
| 11-24 | 1,448 | 926 | 12,393 | 9 | 2 | Bronze Age, Pompeii, Constantinople, Pharaoh CT, Ides, Carthage, Derinkuyu |
| 12-01 (5 days) | 785 | 287 | 3,657 | 5 | 1 | 8 Legends, Great Pyramid, 10 Lost Civs |

Best days in the 28-day window:
- 28 Nov: 489 views, 4,654 watch minutes
- 26 Nov: 269 views, 3,011 minutes
- 5 Dec: 257 views, but only 75 engaged

## 2. Traffic sources

| Source | 90d views | 90d engaged | 90d watch min | 90d avg % | 28d views | 28d engaged | 28d watch min | 28d avg % |
|---|---|---|---|---|---|---|---|---|
| Browse (home and subscription feed, `SUBSCRIBER`) | 5,941 | 1,133 (19%) | 7,769 | 13.7% | 1,057 | 264 (25%) | 2,678 | 18.2% |
| YouTube search | 2,548 | 1,286 | 6,032 | 15.1% | 597 | 300 | 1,387 | 13.1% |
| Suggested videos | 1,461 | 1,333 (91%) | 15,030 | 19.9% | 864 | 772 (89%) | **11,757** | **24.7%** |
| Other (no link) | 137 | 128 | 920 | 16.4% | 66 | 59 | 583 | 17.7% |
| Other YouTube pages | 86 | 78 | 1,138 | 27.5% | 33 | 28 | 520 | 28.4% |
| External | 43 | 43 | 97 | 6.1% | 14 | 14 | 25 | 3.9% |
| Channel page | 33 | 29 | 109 | 8.1% | 14 | 13 | 25 | 4.2% |
| Playlists | 26 | 23 | 622 | 50.7% | 13 | 10 | 327 | 59.7% |
| Notifications / end screens | 4 | 2 | 11 | n/a | 1 | 1 | 0 | n/a |

Suggested videos are now the main engine: **68% of the 28-day watch time** comes from them. Browse produces views, but 75–81% of those views are not engaged.

### Top YouTube search terms

| Term (90d) | Views | Watch min | | Term (28d) | Views | Watch min |
|---|---|---|---|---|---|---|
| longyou caves | 152 | 309 | | longyou caves | 52 | 156 |
| hypogeum malta | 139 | 440 | | hypogeum malta | 42 | 193 |
| longyou caves documentary | 57 | 85 | | longyou caves documentary | 19 | 7 |
| cave spider | 36 | 43 | | cave spider | 13 | 16 |
| cave spiders | 32 | 105 | | edinburgh vaults | 10 | 51 |
| edinburgh vaults | 27 | 218 | | spider web | 9 | 20 |
| spider cave | 27 | 93 | | cave spiders | 6 | 9 |
| largest spider web in the world | 26 | 96 | | spider cave | 6 | 34 |
| biggest spider web | 19 | 58 | | lake toplitz | 3 | 0 |
| malta hypogeum | 19 | 84 | | last days of pompeii | 2 | 0 |
| edinburgh underground city | 18 | 71 | | egyptian history to fall asleep | 1 | 0 |
| labyrinth egypt | 17 | 51 | | herculaneum documentary | 1 | 0 |

**Search brings almost nothing to the new history films.** In 28 days, the only search terms for them were "last days of pompeii" (2 views) and a few one-view terms. All the other search traffic is for the 2025 underground or cave videos.

### Suggested-video sources (the videos ours were recommended next to, 90d)

| Views | Watch min | Channel: video |
|---|---|---|
| 19 | 167 | Heritage Malta: Hypogeum |
| 13 | 50 | The Why Files: Giants of Malta |
| 11 | 81 | Astraway: The Destruction of Pompeii (Documentary) |
| 8 | 164 | Elder Ages: Sumer's Most Famous Scholar… |
| 8 | 142 | ARCANUM MASTER: 40 Ancient Legends That Turned Out to Be True |
| 7 | 209 | Uncharted Mysteries: The Mysterious 240,000 Years Before the Great Flood |
| 7 | 174 | Warpath History: The Whole Truth About Tiberius… in 90 Minutes |
| 6 | 82 | Primeval Earth: Every Pyramid Building Theory Exposed |
| 5 | 63 | Arthur Revives the Past: The Alexandria Tsunami Tragedy |
| 5 | 78 | Deep Past: What the Sumerians Wrote Before the Bible Existed |
| 4 | 90 | Nils History: The Strangest Civilization in History |
| 4 | 79 | Bedtime & Historian: The Odyssey Explained |

The suggested traffic is spread thinly: no single source gives more than 19 views. YouTube is testing the films next to long ancient-history documentaries (Pompeii, legends, pyramids, Sumer, Rome) but has not yet found a seed that scales.

## 3. Per video (90 days; everything with ≥ 50 views, plus the newest)

All of these are long-form. The only Short had 2 views.

| Published | Video | Length | Views | Engaged | Watch min | Avg dur | Avg % | Subs |
|---|---|---|---|---|---|---|---|---|
| 2025-10-23 | Malta Hypogeum | 29m | 1,232 | 732 | 3,889 | 5:11 | 17.8 | 8 |
| 2025-11-13 | Spider web (15-min cut) | 15m | 895 | 485 | 1,884 | 3:44 | 24.0 | 2 |
| 2026-09-10 | China's Bronze Age Civilization | 28m | 821 | **127** | 274 | 1:58 | **6.9** | 0 |
| 2026-09-14 | Alexander in Egypt | 57m | 616 | 134 | 1,269 | 9:20 | 16.1 | 1 |
| 2025-10-21 | Longyou Caves | 41m | 596 | 316 | 1,544 | 4:42 | 11.3 | 1 |
| 2026-09-17 | Caesar in Egypt | 52m | 581 | 128 | 1,233 | 9:07 | 17.5 | 1 |
| 2026-11-27 | **Ides of March** | 57m | **504** | **376** | **4,902** | 11:43 | 20.3 | 1 |
| 2026-09-08 | Rose City (Petra) | 54m | 483 | 72 | 197 | 2:31 | **4.6** | 0 |
| 2026-09-12 | Iliad to fall asleep to | 52m | 469 | 275 | 1,449 | 5:14 | 9.9 | 3 |
| 2026-09-07 | 6 Cities Never Lost | 48m | 441 | 104 | 397 | 3:42 | 7.7 | 0 |
| 2026-09-08 | Odyssey to fall asleep to | 52m | 393 | 87 | 872 | 9:56 | 19.0 | 0 |
| 2026-12-02 | **8 Ancient Legends** | 58m | 352 | 98 | 1,752 | 16:56 | **28.9** | 2 |
| 2026-08-21 | N. America's Forgotten (Mound Builders) | 38m | 343 | 66 | 317 | 4:40 | 12.2 | 0 |
| 2026-09-15 | 5 Ancient Languages | 57m | 242 | 66 | 240 | 3:32 | 6.2 | 1 |
| 2026-11-26 | **Constantinople** | 53m | 233 | 126 | 1,033 | 7:26 | 13.9 | 1 |
| 2026-08-22 | 2 h Rome to fall asleep to | 119m | 225 | 32 | 578 | 17:54 | 15.0 | 0 |
| 2026-11-25 | **Bronze Age** | 65m | 220 | 119 | 2,319 | 18:18 | **28.0** | 1 |
| 2026-09-06 | African Kingdom (Great Zimbabwe) | 56m | 189 | 33 | 17 | 0:21 | **0.6** | 0 |
| 2025-10-31 | Edinburgh vaults | 47m | 184 | 122 | 771 | 5:59 | 12.6 | 1 |
| 2026-09-05 | 7 Ancient Mysteries | 19m | 164 | 28 | 59 | 1:57 | 10.2 | 1 |
| 2026-11-26 | **Pompeii** | 61m | 136 | 96 | 1,809 | 18:36 | **30.4** | 2 |
| 2026-11-28 | **Carthage** | 60m | 136 | 85 | 1,467 | 15:21 | 25.4 | 2 |
| 2026-12-04 | **Great Pyramid** | 50m | 126 | 54 | 713 | 12:05 | 23.9 | 1 |
| 2026-11-30 | **Derinkuyu** | 57m | 85 | 40 | 491 | 8:19 | 14.4 | 0 |
| 2026-11-26 | **Pharaoh CT scan** | 20m | 70 | 37 | 271 | 6:46 | **33.8** | 0 |
| 2026-12-06 | 10 Lost Civilizations | 32m | no Analytics rows yet (Data API: 23 views) | | | | | |
| 2026-12-07 | Antioch | 28m | published today (Data API: 0 views) | | | | | |

The September 2026 batch has the worst engaged share on the channel. For example, China Bronze Age had 821 views but only 127 engaged, and Rose City 72 of 483. These were mostly feed autoplays that never turned into watching.

The November–December films are the opposite: 18–30% average viewed and 10–18 minutes average watch on 50–65 minute films. They just get few views.

## 4. Audience retention (organic viewers, lifetime to date)

The API returns the curve in 1% steps. On a 50–65 minute film, 1% is about 30–40 s, so the first point stands in for the "30 s" mark. The two newest films (10 Lost Civilizations and Antioch) have no retention data yet.

Relative retention (RR) compares each film with all YouTube videos of similar length: 0.5 is the median, and below 0.5 is worse than typical.

| Film | Length | 1% (~30–40 s) | 2% (~60–80 s) | 10% | 50% | RR at 2% / 10% / 50% | Biggest drops |
|---|---|---|---|---|---|---|---|
| Great Pyramid | 50m | 94% | 57% | 41% | 20% | 0.47 / 0.56 / 0.15 | at ~1:00 −37 pts; ~2:31 −6; ~10:07 −6 |
| 8 Ancient Legends | 58m | 90% | 53% | 38% | 30% | 0.48 / 0.63 / 0.52 | ~1:10 −37; ~1:45 −10; ~10:32 −4 |
| Derinkuyu | 57m | 98% | **45%** | **22%** | **12%** | 0.33 / 0.34 / 0.44 | ~1:09 **−52**; ~3:27 −7; ~2:53 −5 |
| Carthage | 60m | 99% | 60% | 40% | 23% | 0.55 / 0.51 / 0.26 | ~1:12 −39; ~3:01 −5; ~21:48 −5 |
| Ides of March | 57m | 95% | 52% | 34% | 19% | 0.54 / 0.64 / 0.67 | ~1:09 −43; ~1:43 −7; ~6:20 −4 |
| Bronze Age | 65m | 97% | 59% | 38% | 27% | 0.52 / 0.46 / 0.35 | ~1:18 −38; ~3:55 −8; ~2:36 −5 |
| *Malta Hypogeum (2025, ref.)* | 29m | 96% | 67% | 32% | 13% | 0.49 / 0.45 / 0.29 | ~0:35 −29; ~0:52 −13 |
| *Spider web (2025, ref.)* | 15m | 97% | **80%** | **56%** | 19% | **0.63 / 0.74** / 0.24 | ~0:18 −17; ~0:28 −13 |
| *China Bronze Age (Sept 2026, ref.)* | 28m | 98% | 51% | 19% | 4% | 0.18 / 0.09 / 0.19 | ~0:34 −47; ~0:51 −21 |

**The pattern is the same in every new film.** Between roughly 0:40 and 1:15, **37–52% of the audience leaves in one step**. That is the single biggest loss in every curve.

After that, the curves are flat and healthy: roughly 1 point lost per minute, with relative retention near or above median by 10%. Ides of March and 8 Legends are still above median at 50%.

Derinkuyu has the worst opening by a wide margin.

## 5. Judgement (interpretation, not data)

**Why the videos are not being recommended, most important first:**

1. **The first minute loses half the audience.** Every new film loses 37–52% of viewers at about the 1:00–1:15 mark. That is roughly where the cold open ends and the title card or slower set-up begins. YouTube judges a new video mostly on the viewers it is first shown to; if half are gone in a minute, it stops widening the test. Everything after minute 2 is good, so the problem is the opening, not the film.
2. **Packaging does not turn feed impressions into watching.**
   - Only 19–25% of browse-feed views are engaged views. The September batch (e.g. China Bronze Age 6.9% viewed, Rose City 4.6%, African Kingdom 0.6%) taught YouTube that our home-feed tests are scrolled past.
   - CTR itself cannot be confirmed without Studio's Reach tab. The owner should read impressions and CTR for the last 10 uploads there.
3. **Search does not find the new topics.**
   - Search still works only for the 2025 underground or cave videos: Longyou, Hypogeum, spider web, Edinburgh.
   - The new films sit in crowded broad topics (Caesar, Pompeii, Carthage, pyramids). There, our new channel cannot rank, and search gave them almost no views in 28 days.
4. **Upload rhythm was a burst, then silence, then a burst.**
   - 2026: about 20 videos in late Aug to mid Sept, nothing for 9 weeks, then 11 films in 13 days (25 Nov to 7 Dec).
   - After the September stop, views fell from 3,549 to about 200–390 a week. The late-November burst gave one strong week, but each film got only one or two days before the next one took the subscriber feed.
5. **Length is not the problem.**
   - 50–65 minute films reach 10–18 minutes average watch and 24–30% viewed. That is good for the length.
   - The two shorter 2025 films (15 and 29 min) open better, but they were made in a different style, so length alone does not explain the gap.

**What the best performers have in common:**
- By engagement (Pompeii, Bronze Age, 8 Legends, Pharaoh CT, Carthage, Ides of March): all are the new cinematic films. Each is one clear story with a concrete question or event in the title.
- By reach (Malta Hypogeum, spider web, Longyou): a single unusual *place* with a searchable name, an "underground" or "hidden" hook, and a fast first 30 seconds (Spider web keeps 80% at 2%).
- Ides of March was the only new film to break out. It got 504 views and 4,902 watch minutes, the best 28-day figure on the channel.

**Five actions, ranked by expected impact:**

1. **Rebuild the first 75 seconds of future films, and of the 2–3 best existing ones if a re-upload or edit is approved.**
   - Cut the gap where the cold open hands over to the set-up.
   - Keep the hook's promise running straight into the first payoff.
   - Do not hold a title card or slow establishing shot before 1:15.
   - Target: at least 65% at the 2% point (now 45–60%).
   - Check it on every film with this report's retention query.
2. **Repackage the existing new films before making more.**
   - Use Studio's "Test & compare" to give Derinkuyu, Great Pyramid, Carthage and Constantinople a second title and thumbnail. Start with Derinkuyu, which has the worst opening and the fewest views.
   - Read impressions and CTR in Studio first; anything under about 4% is a packaging problem. This is a metadata change on the channel, so it needs the owner's OK.
3. **A steady rhythm: one long film every 3–4 days, without long pauses.** The 9-week silence cost the channel most of its September momentum. Spaced uploads also give each film its own two-day test.
4. **Pick topics where search and suggested already work.**
   - Search: unusual named places and "underground or hidden" mysteries (Longyou, Hypogeum, Edinburgh vaults, Derinkuyu-type).
   - Suggested: the formats our suggested sources show, such as "N legends that turned out to be true", Pompeii-style "last days of…", and "how was X built".
   - Search titles should lead with the searchable name.
5. **Use the playlist and end screen to feed suggested traffic.**
   - Playlist viewers watch 51–60%, the best on the channel, and suggested is already 68% of watch time.
   - Build two binge playlists ("Fall of Empires": Bronze Age, Carthage, Ides, Constantinople, Pompeii; "Underground worlds": Hypogeum, Longyou, Derinkuyu, Edinburgh).
   - Point every end screen at the next film in its playlist. End screens produced only 2 views in 90 days.

*Data pulled read-only. Nothing on the channel was changed.*
