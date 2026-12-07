"""Sound effects for the rebuilt doc style (synthesized, no licences). Writes build/sfx/*.wav, 48 kHz mono.
  dig     picks striking dry earth, soil falling          hooves  donkeys walking on a dusty road
  stone   a heavy stone slab grinding and dropping        pop     a soft UI pop for a map label
  flare   a fire catching: whoomp + crackle tail          tickl   a light glassy tick (letters appearing)"""
import os, numpy as np, soundfile as sf
from sfx2 import bp, lp, hp, norm, t_, OUT, SR
rng = np.random.default_rng(31)

def dig(sec=12):
    out = np.zeros(int(sec * SR))
    for st in np.arange(0.3, sec - 0.5, 0.9) + rng.uniform(-0.15, 0.15, len(np.arange(0.3, sec - 0.5, 0.9))):
        i = int(st * SR); L = int(0.25 * SR); e = np.exp(-np.arange(L) / SR * 30)
        out[i:i + L] += (bp(rng.normal(0, 1, L), 150, 900) * 1.0 + bp(rng.normal(0, 1, L), 1500, 4000) * 0.35) * e
        j = i + int(0.18 * SR); M = int(0.6 * SR)
        out[j:j + M] += bp(rng.normal(0, 1, M), 2000, 7000) * np.exp(-np.arange(M) / SR * 7) * 0.12 * (rng.random(M) > 0.6)
    return norm(out, 0.7)

def hooves(sec=12):
    out = np.zeros(int(sec * SR)); t = 0.2
    while t < sec - 0.3:
        for k in range(4):
            i = int((t + k * 0.13 + rng.uniform(-0.02, 0.02)) * SR); L = int(0.07 * SR)
            out[i:i + L] += bp(rng.normal(0, 1, L), 300, 2200) * np.exp(-np.arange(L) / SR * 60) * rng.uniform(0.5, 1)
        t += 0.62
    return norm(out + lp(rng.normal(0, 1, len(out)), 500) * 0.03, 0.6)

def stone(sec=4.0):
    t = t_(sec); n = rng.normal(0, 1, len(t))
    grind = bp(n, 80, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * np.clip(t / 0.3, 0, 1) * np.clip((2.6 - t) / 0.4, 0, 1)
    thud = np.zeros_like(t); i = int(2.7 * SR); L = len(t) - i
    thud[i:] = lp(rng.normal(0, 1, L), 200) * np.exp(-np.arange(L) / SR * 9) * 2.5 + np.sin(2 * np.pi * 52 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 6) * 1.5
    return norm(grind + thud, 0.85)

def pop(sec=0.35):
    t = t_(sec); f = 900 * np.exp(-t * 18) + 500
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) + hp(rng.normal(0, 1, len(t)), 4000) * np.exp(-t * 90) * 0.2, 0.5)

def flare(sec=3.0):
    t = t_(sec); n = rng.normal(0, 1, len(t))
    whoomp = lp(n, 300) * np.clip(t / 0.08, 0, 1) * np.exp(-t * 2.2) * 2
    crack = np.zeros_like(t)
    for st in rng.uniform(0.1, sec - 0.1, 40):
        i = int(st * SR); L = int(0.01 * SR); crack[i:i + L] += hp(rng.normal(0, 1, L), 2500) * rng.uniform(0.2, 1) * np.exp(-st * 0.8)
    return norm(whoomp + crack * 0.6, 0.8)

def tickl(sec=0.2):
    t = t_(sec); return norm((np.sin(2 * np.pi * 2400 * t) + 0.5 * np.sin(2 * np.pi * 3600 * t)) * np.exp(-t * 45), 0.35)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [('dig', dig), ('hooves', hooves), ('stone', stone), ('pop', pop), ('flare', flare), ('tickl', tickl)]:
        sf.write(os.path.join(OUT, name + '.wav'), fn(), SR); print(name)
