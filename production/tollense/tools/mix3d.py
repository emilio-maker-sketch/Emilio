"""Audio for the 3D Tollense film: narration placed on the global timeline (build/timeline3d.json), score cues
per chapter with sidechain ducking under the voice, light sound design (whooshes on cuts, wind bed, battle
ambience, title hit), loudness-normalised to -14 LUFS. Writes build/mix3d.wav (48 kHz stereo)."""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly, lfilter

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MUS = os.path.join(R, '..', 'cartagena', 'build', 'music'); SFX = os.path.join(R, '..', 'cartagena', 'build', 'sfx')
SR = 48000
TL = json.load(open(os.path.join(R, 'build/timeline3d.json'))); CH = TL['chapters']; N = int(TL['total'] * SR) + SR
CUTS = json.load(open(os.path.join(R, 'build/cuts.json')))

def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

# ---- voice
voice = np.zeros(N, np.float32)
for c in CH:
    for p in c['paras']:
        a, sr = sf.read(os.path.join(R, p['wav']), dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        a = resample_poly(a, SR, sr).astype(np.float32); i = int(round(p['t0'] * SR)); voice[i:i + len(a)] += a[:N - i]
tmp = os.path.join(R, 'build', '_v.wav'); sf.write(tmp, voice, SR)
proc = subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-af', 'highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3dB',
                       '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
voice = np.frombuffer(proc, np.float32)[:N].copy(); voice = np.pad(voice, (0, N - len(voice))); os.remove(tmp)

# ---- score: one cue per chapter (start, end) with crossfades
T = lambda k: CH[k]['t0']; GAP = TL['gap']
CUES = [  # file, start, end, gain, offset
    ('Score L1 - Cold open.mp3', 0.0, T(1) - 0.6, 0.55, 0), ('Echoes of Time v2.mp3', T(1) - 2.6, T(2) - 0.8, 0.42, 0),
    ('Ossuary 2 - Turn.mp3', T(2) - 2.6, T(3) - 0.8, 0.5, 0), ('Lightless Dawn.mp3', T(3) - 2.6, T(4) - 0.8, 0.45, 0),
    ('Score L2 - Revelation.mp3', T(4) - 2.6, T(5) - 0.8, 0.5, 0), ('Score L3 - Dread.mp3', T(5) - 2.6, T(6) - 0.8, 0.5, 0),
    ('Ossuary 6 - Air.mp3', T(6) - 2.6, T(7) - 0.8, 0.5, 0), ('Despair and Triumph.mp3', T(7) - 2.6, T(8) - 0.8, 0.45, 0),
    ('Lost Frontier.mp3', T(8) - 2.6, T(9) - 0.8, 0.42, 0), ('Unwritten Return.mp3', T(9) - 2.6, T(10) - 0.8, 0.42, 0),
    ('Long Note Two.mp3', T(10) - 2.6, T(11) - 0.8, 0.5, 0), ('Score L4 - Finale.mp3', T(11) - 2.6, TL['total'], 0.5, 0),
]
music = np.zeros((N, 2), np.float32)
for f, a, b, g, off in CUES:
    x = load(os.path.join(MUS, f)); i0 = int(off * SR); L = min(int((b - a) * SR), len(x) - i0)
    seg = x[i0:i0 + L] * g; fi, fo = int(2.4 * SR), int(3.0 * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(a * SR); music[s:s + L] += seg[:N - s]
# ducking: music -9 dB under the voice, smooth
env = np.abs(voice); k = int(0.02 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
act = (env > 0.01).astype(np.float32)
att, rel = 1 - np.exp(-1 / (0.06 * SR)), 1 - np.exp(-1 / (0.5 * SR))
sm = np.empty_like(act); y = 0.0
for i in range(0, N, 480):                         # 10 ms blocks are plenty
    t = act[i:i + 480].max(); y += (att * 480 if t > y else rel * 480) * (t - y); y = min(max(y, 0), 1); sm[i:i + 480] = y
duck = 1 - 0.65 * sm
music *= duck[:, None]

# ---- sound design
sfx = np.zeros((N, 2), np.float32)
def put(name, t, g, fade=0.0, dur=None):
    x = load(os.path.join(SFX, name)) * g
    if dur: x = x[:int(dur * SR)]
    if fade: n = min(len(x), int(fade * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    s = int(t * SR); L = min(len(x), N - s)
    if s >= 0 and L > 0: sfx[s:s + L] += x[:L]
for c in CUTS: put('whoosh.wav', c - 0.35, 0.16, 0.2)
title_t = CH[0]['s'][15][1] - 3.2
put('riser.wav', title_t - 3.0, 0.22, 0.3); put('boom.wav', title_t, 0.35)
for k in range(1, len(CH)): put('swell.wav', CH[k]['t0'] - GAP, 0.12, 0.6)   # under each chapter card
# beds: wind across the valley scenes, a low battle ambience where the armies are on screen
wind = load(os.path.join(SFX, 'wind.wav')) * 0.06
reps = int(np.ceil(N / len(wind))); bed = np.tile(wind, (reps, 1))[:N]; sfx += bed
BATTLE = [(51.2, 59.4, 0.05), (285.1, 294.0, 0.12), (322.3, 332.3, 0.12), (338.9, 353.5, 0.1), (432.8, 447.9, 0.12), (541.8, 545.3, 0.1),
          (616.3, 621.1, 0.1), (649.2, 666.1, 0.12), (699.0, 704.9, 0.08)]
crowd = load(os.path.join(SFX, 'crowd.wav')); march = load(os.path.join(SFX, 'march.wav'))
for a, b, g in BATTLE:
    for src, gg in ((crowd, g), (march, g * 0.6)):
        L = int((b - a) * SR); x = np.tile(src, (int(np.ceil(L / len(src))), 1))[:L] * gg; f = min(L // 3, int(0.8 * SR))
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; s = int(a * SR); sfx[s:s + L] += x[:N - s]
sfx *= (1 - 0.4 * sm)[:, None]

mix = music + sfx + np.repeat(voice[:, None], 2, 1)
# fade in/out
f = int(0.8 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; f = int(2.0 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
pre = os.path.join(R, 'build', '_mix_pre.wav'); sf.write(pre, mix, SR, subtype='FLOAT')
# two-pass loudnorm to -14 LUFS, -1.5 dBTP
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.84:level=false")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-ar', str(SR), '-c:a', 'pcm_s16le', os.path.join(R, 'build', 'mix3d.wav')], check=True)
os.remove(pre)
print('mix3d.wav', round(N / SR, 2), 's; measured input', j['input_i'], 'LUFS')
