# Hand over a film another editor can change

The default finished-film delivery is an approved master MP4 beside a ZIP containing the editable production. “Show me the film first” sets the review and publication order. A request that explicitly limits delivery to the MP4, a pitch, a script or an audit sets a narrower scope.

## Keep the edit while making the film

Use names that suit the project and language. Put an editor's guide and `edit-pack.json` at the ZIP root (a single enclosing folder is also supported). Group the following material so it opens on a different computer.

| What goes in the ZIP | What the next editor must be able to do |
| --- | --- |
| Full-length, silent picture without burned dialogue subtitles | Add a new subtitle or dub on the same cut. Keep intentional evidence labels legible. Explain which titles are baked, supply editable artwork or a project for changeable titles, and indicate which sidecar to use for reassembly. |
| Approved full mix and a separate, time-aligned stem for each sound layer actually used | At timeline zero, solo narration, music, effects or sonification and hear the same timing as the master. Keep the applied gain/ducking or give its settings. Use the approved mix alone for normal playback. An intentionally silent film lists an empty audio group. |
| Editable captions, timed shot list and exact spoken or on-screen text | Reword one line, locate its shot, and find the source asset or editable graphic for that beat. Include each commissioned subtitle language. If the film has no captions, record how its titles or picture carry the story. |
| Cover, editable visual inputs, source and rights notes | Reframe a shot or replace an asset. Include the used image, recording, layered graphic or a regeneration source with relative paths. For rights-limited originals give the primary locator, credit, terms and retrieval steps, and record any effect on rebuilding offline. When claims depend on data, include the used rows or figure, units and transformation. |
| Assembly guide and, when relevant, release materials | Open a native project with its media relinked, or follow an editor-neutral timeline and import recipe. State canvas, frame rate, timeline zero, track order and export settings. For a distribution brief include the agreed cover crops, post copy, credits and a blank tracking sheet for the requested metrics. |

Take the clean picture and stems from the production timeline while they still exist. If recovering an older film, look for the actual approved edit, recording and mix. If only a flattened export survives, name which layers can actually be recovered and which edits would require rebuilding. Preserve the user's approved master. Put working media in the ZIP and use relative paths throughout. Include the files needed to open a native project or repeat a scripted graphic, and list any installable dependencies.

## Describe this cut

Create a UTF-8 `edit-pack.json`. Set `master_sha256` to the SHA-256 of the final MP4. The paths below illustrate one voiced film. Choose the actual names, formats and layers of the new film.

```json
{
  "master_sha256": "<64 hex digits from this master>",
  "guide": "EDIT.md",
  "picture": "picture/clean.mp4",
  "shots": "edit/shots.csv",
  "credits": "sources/credits.md",
  "cover": "covers/portrait.jpg",
  "visuals": ["sources/scanned-page.jpg"],
  "captions": ["captions/en.srt"],
  "audio": {
    "mix": "audio/approved.wav",
    "narration": "audio/voice.wav",
    "music": "audio/music.wav"
  }
}
```

List editable SRTs in `captions`, or `[]` when the film uses none. List at least one visual input, editable project or graphic in `visuals`. For a film with audible sound, `audio` lists `mix` plus the named source layers. A sole untreated layer may be the same file as the mix. For an intentionally silent film use `"audio": {}`. Include additional production files in the ZIP alongside those indexed here.

## Test the delivered pair

1. Open the delivered master and check the key evidence shot. Run the [pair checker](../scripts/check_edit_pack.py) with Python and FFmpeg, supplying the **actual files that will be delivered**. The command below runs from the installed skill directory.

   ```sh
   python scripts/check_edit_pack.py "/path/to/film.mp4" "/path/to/film-edit.zip"
   ```

   The checker verifies the master digest, ZIP integrity, indexed files, picture timing, SRT timing and audio file durations. `--ffmpeg` accepts an explicit executable path. It cannot judge which words are burned into an image or identify a voice mixed into a music stem.
2. Extract the final ZIP into a fresh directory. Use its guide to preview the clean picture, place the supplied mix at zero and enable the appropriate captions. Check opening, reveal and ending against the master. Toggle the captions or change one line. For a layered mix, solo a stem and check an entrance or deliberate silence. For a title-led silent film, change a title through the supplied editable material. Fix and repackage any missing dependency you can recover.
3. Deliver both links. Say what an editor can change, which elements remain baked or require an external source, and what you verified. Create documents and tracks only for work present in the film or requested in the brief.
