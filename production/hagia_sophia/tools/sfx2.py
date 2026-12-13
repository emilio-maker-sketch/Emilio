"""More synthesized sound design for engine 2 (no licences needed). Writes build/sfx/*.wav, 48 kHz mono.

  sting   the AncientMysteries chapter signature: a low hit with a rising shimmer before it
  sub     a deep, short low-frequency hit for a reveal line
  swell   a reversed-cymbal rise that ends on a cut or a reveal
  room    museum / archive room tone
  scratch a reed stylus pressed into clay (scribes)
  rumble  distant low rumble under fire and destruction
"""
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'build', 'sfx'); SR = 48000
rng = np.random.default_rng(23)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def norm(x, pk=0.9): return (x / (np.abs(x).max() + 1e-9) * pk).astype(np.float32)
def t_(sec): return np.arange(int(sec * SR)) / SR

def sub(sec=3.0):
    t = t_(sec); f = 48 * np.exp(-t * 0.9) + 30
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    click = lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 40) * 0.3
    return norm(s + click)

def swell(sec=3.0):
    t = t_(sec); n = rng.normal(0, 1, len(t))
    s = hp(n, 2500) * 0.7 + bp(n, 600, 2500) * 0.3
    env = (t / sec) ** 2.6; env[-int(0.04 * SR):] *= np.linspace(1, 0, int(0.04 * SR))
    return norm(s * env, 0.7)

def sting(sec=6.0):
    pre = swell(2.0); t = t_(sec - 2.0)
    f = 55 * np.exp(-t * 0.5) + 36
    low = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 0.9)
    body = lp(rng.normal(0, 1, len(t)), 220) * np.exp(-t * 3) * 0.6
    tail = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * (1.4 + i * 0.3)) * 0.12 for i, fr in enumerate((220, 329.6, 440, 659)))
    hit = norm(low + body + tail)
    return norm(np.concatenate([pre * 0.6, hit]))

def room(sec=30):
    n = rng.normal(0, 1, int(sec * SR))
    s = lp(n, 400) * 0.6 + bp(n, 400, 2000) * 0.08 + np.sin(2 * np.pi * 50 * t_(sec)) * 0.01
    return norm(s, 0.35)

def scratch(sec=6):
    out = np.zeros(int(sec * SR))
    for st in rng.uniform(0.2, sec - 0.3, 26):
        L = int(rng.uniform(0.04, 0.12) * SR); i = int(st * SR)
        out[i:i + L] += bp(rng.normal(0, 1, L), 1800, 6000) * np.hanning(L) * rng.uniform(0.4, 1.0)
    return norm(out, 0.6)

def rumble(sec=30):
    n = rng.normal(0, 1, int(sec * SR)); g = 0.6 + 0.4 * np.interp(np.linspace(0, 8, int(sec * SR)), np.arange(9), rng.random(9))
    return norm(lp(n, 120, 4) * g, 0.8)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [('sub', sub), ('swell', swell), ('sting', sting), ('room', room), ('scratch', scratch), ('rumble', rumble)]:
        sf.write(os.path.join(OUT, name + '.wav'), fn(), SR); print(name)
