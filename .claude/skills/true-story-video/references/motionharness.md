# An editable MotionHarness Pro handoff

Use the approved cut as the timing and framing reference. Run `mh doctor` and read `mh skill --reference pro --section "Authoring rules"` for the installed CLI. Create the working project with `mh new ./film-pro --type pro`, or continue the existing Pro project. Match the canvas, frame rate, cut points, duration and mix. [Official project and packaging guide](https://github.com/MotionHarness/motionharness/blob/main/README.zh-CN.md) · [Official authoring guide](https://github.com/MotionHarness/motionharness/blob/main/products/cli/skills/mh-author/SKILL.md)

## Build the controls the next editor needs

- Give each caption a saved text field and an independently adjustable time window in Studio. For a title-led silent cut, expose the actual on-screen titles.
- Assemble the picture from the shot sources. Put the important evidence on a selectable instance and bind useful controls to its rendering, such as crop, scale or the position of an annotation. Reserve the full-length master for comparison. When reusing a flattened shot, identify its time range, baked elements and available edits in the handoff.
- Add each sound layer actually used as its own named, time-aligned audio instance. Mix the stems to match the approved gains and timing. Specify any combined layers surviving in an older recording.
- Keep media and fonts inside the project, with project-relative references and redistribution licenses or permissions. Include credits and font license files. Identify any licensed substitution and its effect on the approved cut.

## Test the file that will be delivered

Pack the current work with the official CLI. For a fresh Pro unpack with CLI 0.2.5, keep the project's `pnpm-lock.yaml` and check that Node.js and pnpm 10+ are on `PATH`, even when `mh doctor` reports ready. Use fresh paths and keep the authoring directory and edit ZIP out of the reopened project's media search path.

```sh
mh pack ./film.vmg --project ./film-pro
mh unpack ./film.vmg ./reopened
mh inspect --view summary --project ./reopened
mh render ./baseline.mp4 --project ./reopened
mh unpack ./film.vmg ./edit-test
```

1. Confirm the reopened project type is Pro. Decode the baseline export and compare its timing, opening, evidence reveal, ending and audio with the approved master.
2. In the disposable `edit-test` copy, change a visible Pro control at a known time, such as a caption's text and in-point or an evidence crop. If the cut has sound, also mute one stem during a passage where you can hear it. Use Studio (`mh open ./edit-test --local-only`) or the saved-value commands in `mh skill --reference pro --section "Common edits"`.
3. Run `mh render ./edited.mp4 --project ./edit-test`. Compare decoded pixels in the affected region and audio samples in the chosen passage against the baseline. Check that the intended edit is visible, the muted part drops out and the other layers still play. For a silent film, verify the visual change and continued silence.
4. Deliver the original tested `.vmg` as a separate link. Identify the controls, any baked elements and the edits you verified. If the available project is Standard or the Pro export cannot be verified, mark the requested Pro handoff as incomplete and deliver the usable files within the brief.
