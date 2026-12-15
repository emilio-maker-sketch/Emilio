# Contributing

## Setup

You need Node.js 22+, ffmpeg and Chrome or Edge (see Requirements in [README.md](README.md)). There are no npm
dependencies to install.

```bash
node scripts/render.mjs --doctor   # checks Node, ffmpeg, ffprobe, encoders, drawtext and Chrome/Edge; exits non-zero if a required one is missing
node scripts/selftest.mjs          # end-to-end tests, about 2-4 minutes, no network needed
```

Run both before opening a pull request; CI runs the same commands on Linux, and on Windows the command-line,
rendering and helper tests (`SELFTEST_FILES=cli,render,unit`): without a GPU its software WebGL is too slow for the
rest. On a slow machine `SELFTEST_TIMEOUT=600` gives each render 600 s instead of 180 s.

With Blender installed and `blender` on PATH, the self-test also renders one frame with the Blender template
(`scripts/selftest/blender.test.mjs`, a few seconds on the CPU); without it that test is skipped, as on CI. The
Windows installer does not add Blender to PATH: for one shell, run
`$env:Path = "C:\Program Files\Blender Foundation\Blender 5.3;$env:Path"` (PowerShell) first; `--doctor` prints this
line with the folder of your install.
`SELFTEST_FILES=blender node scripts/selftest.mjs` runs that test alone.

## Pull requests

- One topic per pull request. Keep unrelated fixes in their own branch.
- Use [Conventional Commits](https://www.conventionalcommits.org): `fix:`, `feat:`, `docs:`, `ci:`, with an optional
  scope such as `docs(contract):`. Short, imperative, in English.
- If you change behaviour (renderer flags, output, error messages, math helpers), add or update a test in
  `scripts/selftest/` that would fail without your change. The tests are split by area (`blender`, `cli`, `render`, `media`,
  `qa`, `unit`), share `helpers.mjs`, and `scripts/selftest.mjs` runs the files in parallel; pass
  `--test-name-pattern="..."` to run some of them, or `SELFTEST_CONCURRENCY=1` for one file at a time.
- Update the README and `references/` when a user-visible option changes.
- A change meant to make the skill cheaper, faster or better (`SKILL.md`, `references/`, the starter) should come
  with numbers: run `evals/run.mjs` on the main branch and on yours with the same model (see
  [evals/README.md](evals/README.md); it costs money, so start with `--dry-run`).
- A release moves the `[Unreleased]` CHANGELOG entries under the new version and bumps `VERSION` in
  `scripts/render.mjs` to match (`--version` prints it; the self-test checks the two agree). After the tag, attach the
  skill zip for the web and desktop apps to the GitHub release:
  `git archive --format=zip --prefix=cinematic-3d-video/ -o cinematic-3d-video.zip vX.Y.Z`.
