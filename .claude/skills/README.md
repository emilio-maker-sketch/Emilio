# Installed skills (30 Nov)

| Source | Skills | Status here |
|---|---|---|
| github.com/21prnv/mapcast (MIT) | `mapcast` | **Works.** Run it through `production/tools/mapcast.sh` (tested: satellite map of Syria in 1.4 s). Shows modern borders only. |
| github.com/OpenMontageInc/OpenMontage (AGPL-3.0) | about 50 skills from its `.claude/skills`, plus `openmontage-playbooks` (its documentary, editing, sound, typography and storytelling guides) | The playbooks are guidance and need nothing installed. Most generator skills need paid API keys that are not set up: HeyGen (`create-video`, `avatar-video`, `text-to-speech`, `faceswap`, `video-translate`), ElevenLabs (`elevenlabs`, `music`, `sound-effects`, `speech-to-text`, `agents`), BFL/FLUX, fal.ai, Azure. They are installed but do nothing without keys. The local ones (`ffmpeg`, `video-edit`, `video-understand`, `manim*`, `remotion*`, `threejs*`, `d3-viz`) can run once their tools are installed. |
| github.com/Quriosity-agent/qcut | none | qcut is a desktop video-editor app (Electron). Its "skills" folder only lists 18 web-design skills from another repository (pbakaus/impeccable), with no files to copy, so nothing was installed. |
| github.com/bouclem/OpenAnimateMyMaps | none | A Next.js web app for animated maps, not a skill. mapcast covers the same need from the command line. |
