"""Real-photo inserts over the continuous 3D film.

python3 tools/photo_inserts.py render     # build/inserts/NN.mp4, one clip per insert
python3 tools/photo_inserts.py composite  # build/r3d/video.mp4 + inserts + mix -> delivery mp4
python3 tools/photo_inserts.py stills     # one mid frame per insert -> build/inserts/sheet.jpg

photo_inserts.json: [{img, t0, t1, a:[x0,y0,x1,y1], b:[...], kicker, title, sub, credit}]
a/b are the start/end view rectangles in normalised image coordinates (16:9 is forced around their centre).
Sub-pixel camera (cv2.warpAffine, float matrix) so the slow push never jitters.
"""
import json, os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, XF = 1920, 1080, 30, 0.4
FONTS = os.path.join(ROOT, 'world', 'fonts')
F_K = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 22)
F_T = ImageFont.truetype(os.path.join(FONTS, 'InterDisplay-ExtraBold.otf'), 48)
F_S = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 23)
F_C = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 17)
OUT = os.path.join(ROOT, 'build', 'inserts')


def ease(x):
    return 0.5 - 0.5 * np.cos(np.pi * min(max(x, 0), 1))


def rect16x9(r, iw, ih):
    x0, y0, x1, y1 = r[0] * iw, r[1] * ih, r[2] * iw, r[3] * ih
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > 16 / 9: h = w * 9 / 16
    else: w = h * 16 / 9
    w, h = min(w, iw, ih * 16 / 9), min(h, ih, iw * 9 / 16)
    cx, cy = min(max(cx, w / 2), iw - w / 2), min(max(cy, h / 2), ih - h / 2)
    return cx, cy, w


def text_layer(it):
    """RGBA overlay: lower third (gold bar, kicker, title, sub) and a small credit, like the 3D page's .lt."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # soft dark gradient at the bottom for legibility
    g = np.zeros((H, W, 4), np.uint8); ramp = np.clip((np.arange(H) - H * 0.55) / (H * 0.45), 0, 1) ** 1.6
    g[..., 3] = (ramp[:, None] * 150).astype(np.uint8); im = Image.alpha_composite(im, Image.fromarray(g, 'RGBA')); d = ImageDraw.Draw(im)
    x, y = 115, H - 97
    lines = [(it.get('sub'), F_S, (234, 223, 203, 255)), (it.get('title'), F_T, (255, 255, 255, 255)), (it.get('kicker'), F_K, (255, 198, 64, 255))]
    top = y
    for txt, f, col in lines:
        if not txt: continue
        if f is F_K:
            # letter-spaced uppercase kicker
            s = txt.upper(); w = sum(d.textlength(ch, font=f) + 7 for ch in s)
            top -= 30; cx = x
            for ch in s: d.text((cx, top), ch, font=f, fill=col); cx += d.textlength(ch, font=f) + 7
        else:
            top -= (58 if f is F_T else 32); d.text((x, top), txt, font=f, fill=col)
    if any(it.get(k) for k in ('kicker', 'title', 'sub')):
        d.rectangle([x - 22, top + 4, x - 19, y - 4], fill=(255, 198, 64, 255))
    if it.get('credit'):
        c = it['credit']; tw = d.textlength(c, font=F_C)
        d.text((W - 40 - tw, H - 40), c, font=F_C, fill=(235, 228, 215, 190))
    return np.array(im)


def grade(fr):
    """Match the film: slight warmth, lifted blacks, vignette."""
    f = fr.astype(np.float32) / 255
    f = f * np.array([0.96, 0.99, 1.04], np.float32)  # BGR: warm
    f = 0.025 + f * 0.96
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    f *= (1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


VIG = None


def render_one(i, it, still=False):
    src = cv2.imread(os.path.join(ROOT, it['img']), cv2.IMREAD_COLOR)
    ih, iw = src.shape[:2]
    A, B = rect16x9(it.get('a', [0, 0, 1, 1]), iw, ih), rect16x9(it.get('b', it.get('a', [0, 0, 1, 1])), iw, ih)
    dur = it['t1'] - it['t0'] + XF; n = int(round(dur * FPS))
    txt = text_layer(it); ta = txt[..., 3:4].astype(np.float32) / 255; trgb = txt[..., 2::-1].astype(np.float32)
    path = os.path.join(OUT, f'{i:02d}.mp4')
    frames = [n // 2] if still else range(n)
    p = None if still else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                             '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in frames:
        e = ease(k / max(n - 1, 1))
        cx, cy, w = [a + (b - a) * e for a, b in zip(A, B)]
        s = W / w
        M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
        fr = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        fr = grade(fr).astype(np.float32)
        tin = min(max((k / FPS - 0.5) / 0.5, 0), 1)  # text fades in after the cross-fade
        if it.get('hard_in'): fr0 = min(k / (FPS * 0.6), 1.0)  # fade up from black at the film start
        else: fr0 = 1.0
        fr = fr * (1 - ta * tin) + trgb * ta * tin
        fr = np.clip(fr * fr0, 0, 255).astype(np.uint8)
        if still: return fr
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return path


def load():
    return json.load(open(os.path.join(ROOT, 'photo_inserts.json')))


def composite():
    items = load(); lst = os.path.join(ROOT, 'build', 'r3d', 'list.txt')
    import glob
    with open(lst, 'w') as f:                       # read the chapter chunks directly: no 430 MB joined copy on a full disk
        for c in sorted(glob.glob(os.path.join(ROOT, 'build', 'r3d', 'c??.mp4'))): f.write(f"file '{c}'\n")
    args = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', os.path.join(ROOT, 'build', 'mix3d.wav')]
    fl, last = [], '0:v'
    for i, it in enumerate(items):
        args += ['-i', os.path.join(ROOT, it['clip']) if 'clip' in it else os.path.join(OUT, f'{i:02d}.mp4')]
        d = it['t1'] - it['t0'] + XF; t0 = it['t0'] - XF / 2
        fin = f"fade=t=in:st=0:d={XF}:alpha=1,"
        if it.get('hard_in'):  # opaque from its first frame (film start): no 3D flash before it
            t0 = it['t0']; fin = ''
        fl.append(f"[{i + 2}:v]format=yuva420p,{fin}fade=t=out:st={d - XF:.3f}:d={XF}:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[p{i}]")
        fl.append(f"[{last}][p{i}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t0 + d:.3f})'[o{i}]"); last = f'o{i}'
    out = os.path.join(ROOT, '..', '..', 'delivery', 'tollense', 'Tollense_full.mp4')
    args += ['-filter_complex', ';'.join(fl), '-map', f'[{last}]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '3400k', '-maxrate', '6000k',
             '-bufsize', '12000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out]
    subprocess.run(args, check=True); print('ENCODED', out)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); cmd = sys.argv[1]; items = load()
    if cmd == 'render':
        only = [int(x) for x in sys.argv[2:]] or range(len(items))
        for i in only:
            if 'clip' in items[i]: continue   # a ready-made clip (e.g. maps2.py), used as it is
            print(render_one(i, items[i]), flush=True)
    elif cmd == 'stills':
        items = [it for it in items if 'clip' not in it]
        tiles = [cv2.resize(render_one(i, it, still=True), (640, 360)) for i, it in enumerate(items)]
        for i, t in enumerate(tiles): cv2.putText(t, f"{i} {items[i]['t0']:.1f}s", (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[r:r + 3]) for r in range(0, len(tiles), 3)]
        cv2.imwrite(os.path.join(OUT, 'sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('sheet')
    elif cmd == 'composite':
        composite()
