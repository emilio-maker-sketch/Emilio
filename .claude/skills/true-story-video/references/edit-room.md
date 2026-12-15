# Edit a story someone can see

## Choose the opening

Write two genuinely different first frames if the opening is still undecided. One can present an ordinary action with an unexpected consequence. Another can give the viewer an anomalous trace to inspect. Write the exact first line and the shot that repays it for each. Pick the version whose question is legible on a small muted screen and whose answer the sources actually establish. For an editorial choice, identify who chose it. For a comparative test, keep the body, duration, caption style and audio treatment constant where possible.

Write the sentence someone might send with the clip. A sentence that needs three unfamiliar terms suggests either a smaller question or a more concrete object. Choose what changes the viewer’s understanding. A striking detail can go if it competes with that discovery.

## Make the proof editable

Keep a small table in the working draft. Each row should tell an editor what to put on screen and tell a fact-checker where to look.

| Time | Picture or action | Spoken words | Evidence and scope | What to hear or see |
| --- | --- | --- | --- | --- |
| When the claim lands | Name the subject, crop and change | Write the actual line | Give the primary locator and what kind of evidence it is | Name a feature the viewer can point to or hear |

Keep full-precision times in the edit. Use rounded times in public descriptions. Record rights on the specific image, recording or clip. Check the collection item's terms for the intended distribution, its credit line, and whether the crop or adaptation is allowed. Clear facts can support an original diagram while the archive image is being sought. A diagram can demonstrate a reported relationship. An authentic photograph or scan can show the original mark. Set the spoken claim accordingly.

If several agents are available and permitted, the researcher hands the editor the exact claim, primary locator, usable asset and remaining uncertainty. One editor owns the media timeline. Give a fresh reviewer the export, viewing brief and original sources. Let them describe the discovery and point to the feature before they see the intended answer. A single agent can perform the same passes sequentially and identify its own review as editorial.

Give the viewer a task just before the reveal. For a forensic image, establish the whole object, point to its orientation, move to the exact mark and hold the resulting frame through a natural reading. A nearby bright object can easily become the accidental subject of the edit. For an experiment, put the baseline and changed condition beside the measured outcome. For an archive story, align an entry or signature with the event it records. For a story resting on a witness, identify the speaker, occasion and scope of their account. Label a later reconstruction on its first appearance. Keep a modern comparison clearly separate in time and source.

Let voices, room sound, silence, music or motion serve a named beat. A change in intensity, date, place or point of view can motivate a cut. A fixed number of cuts per minute cannot tell the editor whether a detail had time to register. At the close, return to the opening object with the answer now visible. A second case earns its place when it helps settle the first question and has evidence of its own.

## Assemble and review

1. Preserve approved footage or lines to the extent the user selected them. Record the narration before locking the remaining durations. Give pronunciations of names, units and numbers a separate listen. ASR can flag an ambiguous take. Listen again when the recognizer confuses a homophone or technical term.
2. Set a shared timebase. Place picture, voice, captions, sound effects and music against the same zero. Retain separate source files for anything likely to change. For sonification, record the measured variable, the mapping into audible sound and any change of speed. Label it in the shot. Match the visual cursor to the same data, and give that playback a clear space in the mix.
3. Use real images for observations and clearly marked reconstructions for unrecorded actions. A two-dimensional drawing, a cutaway or a static archival detail can carry an entire reveal. Rebuild charts from checked values with readable units. See whether a person can read the smallest meaningful mark at the intended phone crop with platform controls in view.
4. Export and reopen the exact file that will be handed over. Inspect the first and last frames, the most crowded subtitle, and the key evidence shot. Listen for swallowed numerals, voice masked by music, a cut-off final word and sync at the reveal. If only a visual pass or an automated audio check was possible, record which was performed. Give image and audio credits in the release materials.

One portable assembly path, where the edit already has a silent picture, a synchronized mix and final styled subtitles, is to run this inside the media directory with an FFmpeg build that has libass. The picture and mix should already have the intended duration.

```sh
ffmpeg -i picture.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -vf "ass=captions.ass" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -ar 48000 -movflags +faststart master.mp4
```

With the skill directory as the working directory, this checks an exported film and its subtitle track. Python 3.8+ and FFmpeg are sufficient. The helper accepts an explicit FFmpeg executable, a PATH installation or the executable from an installed imageio-ffmpeg package.

```sh
python scripts/review_cut.py master.mp4 --srt captions.srt
```

Use `--contract path/to/cut.json` to check the declared picture size, frame rate, duration or audio requirement. The checker measures the primary picture and first audio stream. Under `expected`, set `audio` to `required`, `optional` or `absent`. Set `continuous_audio` to `true` when a full-length continuous mix is required. By default it reports internal timestamp jumps over 2 ms. A gap inside a word can survive a successful decode. Inspect any reported gap against the original mix. If the original covers it, remux the existing picture with a continuous encode of that mix and recheck. Intended silence can be written as silence in the mix.

Use `--frames new-review-folder` with a contract to save its marked frames as PNGs. A new project needs only its own `expected` fields and any `markers` worth visually checking. A marker's `at_s` is measured from the start of the picture. Concurrent speaker captions are reported as overlaps for editorial review. The helper returns JSON and exit 0 for passed automated checks, 1 for a failed check or 2 for an unavailable input or dependency. A passing report still needs a picture, sound and factual review. [FFmpeg documentation](https://ffmpeg.org/ffmpeg.html)

## Portability and tolerances

The checker can run without a contract. For example, the following complete contract checks a silent film of any size, length or frame rate and exports a frame at the opening when `--frames` is supplied.

```json
{
  "expected": {"audio": "absent"},
  "markers": [{"at_s": 0, "look_for": "Can a new viewer identify the subject?"}]
}
```

Supply an optional top-level `tolerances` object to override review policy for one film. Values are nonnegative numbers.

| Key | Default | Meaning |
| --- | ---: | --- |
| `audio_gap_ms` | 2 | Smallest internal audio timestamp jump to exceed before reporting |
| `boundary_frames` | 1 | Allowed difference at the end of a caption, at audio boundaries or against a requested picture duration |
| `cadence_ms` | 1 | Absolute time allowance between frames when checking a requested frame rate |
| `cadence_fraction` | 0.02 | Relative allowance per frame interval, combined with the absolute allowance by taking the larger value |
| `nominal_fps` | 0.01 | Allowed difference in the frame rate reported by the decoder, in frames per second |

Audio analysis uses a 48 kHz clock to compare sample timestamps across input rates. The source file is read in place. Story names, publishing accounts, reach goals and the values in the Parkes example are supplied by the individual project.
