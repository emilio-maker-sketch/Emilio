# Third-party skills (installed 15 Dec 2026, code reviewed before install)
All MIT-licensed; each folder keeps its LICENSE.
- true-story-video — github.com/EH-bitcoin/true-story-video (skill folder only). Inspectable-detail documentary method + ffmpeg cut reviewer.
- subtle-captions — github.com/0xpratzyy/subtle (site/tests/docs omitted). Local animated captions. Do NOT use its optional Sarvam cloud transcription (owner privacy rule); use local faster-whisper.
- cinematic-3d-video — github.com/cumalibilgic/cinematic-3d-video (examples/evals omitted). Three.js scenes rendered frame by frame; set CHROME_PATH to the preinstalled Chromium.
- map-animation — github.com/iart-ai/map-animation-skills (skill folder only). Instructions only; Earth Studio/After Effects path not available here, vector overlay guidance applies to our docgfx maps.
- subtle-captions/template/render.mjs: local patch — passes SUBTLE_CHROME as Remotion browserExecutable (Remotion's browser download host is blocked here).
- subtle-captions/template/render.mjs: local patch — SUBTLE_COMPACT=1 renders the caption overlay as VP9+alpha and converts it to QuickTime RLE (ProRes 4444 needs ~2 GB per minute; disk is limited here).
