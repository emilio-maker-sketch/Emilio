"""Render a graphic (map, timeline, counter) to a standalone clip in build/motion/g_<id>.mp4.

  python3 tools/gfxclip.py <id> [<id> ...]      specs live in gfx.json; "dur" is the clip length in seconds
Maps use docgfx.MapPro (real lon/lat, Natural Earth relief or satellite imagery). Timelines and counters are drawn here.
Every label must also be in text_register.json (qc.py checks it).
"""
import os, sys, json, subprocess, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import docstyle as D, docgfx as DG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'build')
W, H, FPS = D.W, D.H, 25
SPECS = json.load(open(os.path.join(ROOT, 'gfx.json')))

class Counter:
    """A large number counting up on a dark ground, with a small line of context and a source."""
    def __init__(self, spec):
        self.s = spec; self.bg = DG.navy_bg(11) * 0.55
        self.kick = D.rgba_text(spec['kicker'].upper(), D.F_SEMI, 28, D.ACCENT + (255,), track=0.24, shadow=4)
        self.sub = D.rgba_text(spec['sub'], D.F_MED, 34, (225, 228, 238, 255), shadow=4)
        self.src = D.rgba_text('SOURCE: ' + spec['source'], D.F_MED, 20, (170, 176, 200, 255))
    def frame(self, t, dur):
        a = self.bg.copy(); k = D.sstep((t - 0.2) / 1.6); st = 1000 if self.s['value'] >= 20000 else 10 if self.s['value'] >= 200 else 1; n = self.s['value'] if k >= 0.999 else int(round(self.s['value'] * k / st)) * st
        txt = self.s['fmt'].format(n=f'{n:,}'); num = D.rgba_text(txt, D.F_BLACK, 190, (255, 255, 255, 255), shadow=12)
        a = D.paste(a, self.kick, W / 2 - self.kick.shape[1] / 2, H * 0.30, D.sstep(t / 0.4))
        a = D.paste(a, num, W / 2 - num.shape[1] / 2, H * 0.36, D.sstep(t / 0.3))
        a = D.paste(a, self.sub, W / 2 - self.sub.shape[1] / 2, H * 0.62, D.sstep((t - 1.2) / 0.5))
        a = D.paste(a, self.src, 88, H - 70, D.sstep((t - 1.4) / 0.5))
        return a

class Chrono:
    """Disasters appearing one by one on a horizontal line, each date amber over a short white label; the line keeps
    growing to the right. Events take "t" (seconds into the clip) so they land on the words that name them."""
    def __init__(self, spec):
        self.s = spec; self.bg = DG.navy_bg(4)
        self.ev = [(e, D.rgba_text(e['date'], D.F_BLACK, 58, D.ACCENT + (255,), shadow=6), D.rgba_text(e['label'].upper(), D.F_SEMI, 26, (240, 242, 248, 255), track=0.12, shadow=4)) for e in spec['events']]
        self.hd = DG.header(spec.get('kicker', ''), spec['title'])
    def frame(self, t, dur):
        a = self.bg.copy(); Y = H * 0.55; n = len(self.ev); xs = [380 + (W - 760) * i / max(1, n - 1) for i in range(n)]   # inset: the edit's push-in crops ~10% at the edges
        z = 1 + 0.02 * t / dur; a = cv2.warpAffine(a, np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]], np.float32), (W, H))
        reach = xs[0] - 80
        for (e, dt, lb), x in zip(self.ev, xs):
            k = D.sstep((t - e['t']) / 0.45)
            if k > 0: reach = max(reach, x)
        cv2.line(a, (int(xs[0] - 80), int(Y)), (int(reach + 60), int(Y)), (120, 130, 170), 3, cv2.LINE_AA)
        for i, ((e, dt, lb), x) in enumerate(zip(self.ev, xs)):
            k = D.sstep((t - e['t']) / 0.45)
            if k <= 0: continue
            col = (255, 96, 40) if e.get('fire') else D.ACCENT
            cv2.circle(a, (int(x), int(Y)), int(17 * k), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(a, (int(x), int(Y)), int(11 * k), col, -1, cv2.LINE_AA)
            up = i % 2 == 0; y = Y - 40 - dt.shape[0] - lb.shape[0] if up else Y + 46
            a = D.paste(a, dt, x - dt.shape[1] / 2, y + 18 * (1 - k), k); a = D.paste(a, lb, x - lb.shape[1] / 2, y + dt.shape[0] + 2 + 18 * (1 - k), k)
        a = DG.draw_header(a, self.hd, t, 0.1)
        return a

def render(gid):
    spec = SPECS[gid]; dur = spec['dur']; out = os.path.join(B, 'motion', f'g_{gid}.mp4')
    if spec['type'] == 'map': g = DG.MapPro(spec, {}, os.path.join(B, 'flatmaps', gid + '.pro.jpg'))
    elif spec['type'] == 'counter': g = Counter(spec)
    elif spec['type'] == 'chrono': g = Chrono(spec)
    os.makedirs(os.path.join(B, 'flatmaps'), exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        fr = g.frame(i / max(1, n - 1), dur) if spec['type'] == 'map' else g.frame(t, dur)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(out, f'{dur:.1f}s')
    mid = os.path.join(B, 'flatmaps', f'check_{gid}.jpg')
    cv2.imwrite(mid, cv2.cvtColor(np.clip(g.frame(1.0, dur) if spec['type'] == 'map' else g.frame(dur - 0.05, dur), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

if __name__ == '__main__':
    for gid in sys.argv[1:] or list(SPECS): render(gid)
