# Blender path (photoreal, simulations)

Use this only when the brief needs path-traced realism or physics that a real-time engine cannot fake well. For logo
reveals, product spins, abstract motion graphics and fly-throughs the Three.js path is faster to iterate and good enough.

## Requirements
Blender 4.x or 5.x on PATH (`blender --version`), ffmpeg. The template has been run on Blender 5.3, with Cycles on an
NVIDIA GPU through OptiX, on an AMD GPU through HIP and on the CPU, and on Blender 4.2 LTS (4.2.23) and 4.5 LTS (4.5.17)
on HIP and the CPU, where it gave the same picture (SSIM 0.994 and 0.999 against 5.3); 4.0, 4.1, 4.3 and 4.4 have not
been run. Blender is not available in every environment; check
`blender --version` first and tell the user to install it from blender.org (Windows: `winget install BlenderFoundation.Blender`)
if it is missing. The Windows installer does not add Blender to PATH: call it by its full path, e.g.
`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`. `node scripts/render.mjs --doctor` reports Blender
(optional): its version when it is on PATH, otherwise the newest install it finds (Program Files on Windows,
`/Applications/Blender.app` on macOS) with that full path and the line that puts it on PATH.

## Run
```bash
blender -b -P templates/blender/render_blender.py -- --out frames --frames 240 --fps 30 --res 1920x1080 --samples 64
ffmpeg -framerate 30 -i frames/frame_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv" -c:v libx264 -crf 18 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv video.mp4
```
The script builds a hero object on a glossy floor, three coloured area lights and an orbiting camera. Treat it as a
template: copy it, replace the hero (import a `.glb`/`.fbx` with `bpy.ops.import_scene.gltf`), the materials and the
camera path. The first run should be a test: `--frames 2 --samples 16` and read the console output.

The console names the device: `Cycles GPU: HIP [...]` (or OPTIX, CUDA, METAL, ONEAPI), `Cycles CPU (--device cpu)`, or
`No GPU device found for Cycles; rendering on CPU`. `--device` picks it:
- `auto` (default): the first GPU backend Cycles finds, else the CPU.
- `gpu`: stop with exit code 1 when there is no GPU, instead of a slow render on the CPU.
- `cpu`: always the CPU, e.g. when the GPU is busy or its driver fails.

The CPU is much slower: on a laptop with a Ryzen 5 7535HS and an RX 6550M, a 1920x1080 frame at 64 samples took about
36 s on the CPU and about 13 s on the GPU (HIP; the first frame 17 s, which includes loading the GPU kernels), and the
frames matched (SSIM 0.99999). Budget for it before rendering a long sequence on the CPU.

## Practical notes
- **Test small, render once:** 1 frame at 50% resolution and 16 samples to judge composition; then 2-3 frames at full quality; then the sequence.
- **Time budget:** frames x seconds-per-frame. A 10 s / 30 fps clip is 300 frames; at 10 s/frame that is 50 minutes. Cycles samples
  and resolution are the levers (denoising lets 32-64 samples look clean). EEVEE is far faster but its engine identifier changed
  across versions (`BLENDER_EEVEE_NEXT` in 4.2-4.4); if you switch, try both names in a `try/except TypeError`.
- **Render a PNG sequence, never a movie file:** a crash loses nothing, you can resume with `scene.frame_start`, and ffmpeg does the encode.
- **Resume after a crash:** pass `-s <start> -e <end> -a` on the command line, or set the frame range in the script.
- **Camera moves:** animate an empty (`pivot`) the camera is parented to, as the template does; keyframe default Bezier interpolation gives an eased move.
- **Colour:** the encode line converts with the BT.709 matrix and tags the file BT.709, like `render.mjs`; without it
  ffmpeg uses BT.601 and players shift saturated colours. Use `AgX` (4.x) or `Filmic` view transform; "Standard" clips highlights.
- **Multi-scene videos:** render each scene's frames to its own folder, encode each with identical settings, join as in `references/formats.md`.
