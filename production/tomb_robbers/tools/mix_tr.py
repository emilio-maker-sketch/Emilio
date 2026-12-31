"""Audio for the tomb-robbery film (adapted from the Tutankhamun mixer): narration (build/narration_full.wav), one score cue per chapter with ducking,
sound design keyed to sentence indices (tremors, the eruption, falling stones, the sea, the crowd at Misenum),
-14 LUFS. Writes build/mix.wav (48 kHz stereo)."""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MUS = os.path.join(R, '..', 'helike', 'build', 'music'); SFX = os.path.join(R, '..', 'helike', 'build', 'sfx')
SR = 48000
TL = json.load(open(os.path.join(R, 'build', 'timeline.json'))); CH = TL['chapters']; N = int(TL['total'] * SR) + SR
SENTS = [s for c in CH for p in c['paras'] for s in p['s']]
S = lambda i: SENTS[i][0]; E = lambda i: SENTS[i][1]; T = lambda k: CH[k]['t0']; CG = TL['cgap']

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

# ---- voice
a, sr = sf.read(os.path.join(R, 'build', 'narration_full.wav'), dtype='float32')
voice = resample_poly(a, SR, sr).astype(np.float32); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
tmp = os.path.join(R, 'build', '_v.wav'); sf.write(tmp, voice, SR)
proc = subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-af', 'highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3dB',
                       '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
voice = np.frombuffer(proc, np.float32)[:N].copy(); voice = np.pad(voice, (0, N - len(voice))); os.remove(tmp)

# ---- score: one cue per chapter (14 chapters)
PLAN = ['Score L1 - Cold open.mp3', 'Echoes of Time v2.mp3', 'Ossuary 2 - Turn.mp3', 'Score L3 - Dread.mp3', 'Lost Frontier.mp3', 'Dark Times.mp3',
        'Ossuary 6 - Air.mp3', 'Anguish.mp3', 'Long Note Three.mp3', 'Score L2 - Revelation.mp3', 'Lightless Dawn.mp3', 'Long Note Two.mp3',
        'Despair and Triumph.mp3', 'Score L4 - Finale.mp3']
GAIN = [0.5, 0.4, 0.42, 0.45, 0.42, 0.45, 0.4, 0.45, 0.42, 0.45, 0.42, 0.4, 0.45, 0.5]
music = np.zeros((N, 2), np.float32)
for k, f in enumerate(PLAN):
    a_ = 0.0 if k == 0 else T(k) - CG
    b_ = (T(k + 1) - CG + 1.2) if k + 1 < len(CH) else TL['total']
    x = load(os.path.join(MUS, f)); L = int((b_ - a_) * SR)
    while len(x) < L: x = np.concatenate([x, x[int(4 * SR):]])
    seg = x[:L] * GAIN[k]; fi, fo = int(2.0 * SR), int(2.6 * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(a_ * SR); music[s:s + L] += seg[:N - s]
env = np.convolve(np.abs(voice), np.ones(960) / 960, 'same'); act = (env > 0.01).astype(np.float32)
att, rel = 1 - np.exp(-1 / (0.06 * SR)), 1 - np.exp(-1 / (0.5 * SR)); sm = np.empty_like(act); y = 0.0
for i in range(0, N, 480):
    t_ = act[i:i + 480].max(); y += (att * 480 if t_ > y else rel * 480) * (t_ - y); y = min(max(y, 0), 1); sm[i:i + 480] = y
music *= (1 - 0.62 * sm)[:, None]

# ---- sound design (keyed to sentence indices in build/sentences.txt)
sfx = np.zeros((N, 2), np.float32)
def put(name, t, g, fade=0.0, dur=None):
    x = load(os.path.join(SFX, name)) * g
    if dur: x = x[:int(dur * SR)]
    if fade: n = min(len(x), int(fade * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    s = int(t * SR); L = min(len(x), N - s)
    if s >= 0 and L > 0: sfx[s:s + L] += x[:L]
def bed(name, a_, b_, g):
    src = load(os.path.join(SFX, name)); L = int((b_ - a_) * SR)
    x = np.tile(src, (int(np.ceil(L / len(src))), 1))[:L] * g; f = min(L // 3, int(1.2 * SR))
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; s = int(a_ * SR); sfx[s:s + L] += x[:N - s]
for k in range(1, len(CH)): put('swell.wav', T(k) - CG, 0.12, 0.6)
put('dig.wav', S(0), 0.1, 0.8, 4.0); bed('night.wav', S(0), S(12), 0.04)          # the tunnel
put('fire.wav', S(11), 0.08, 0.8, 4.0); put('sting.wav', S(14), 0.14)                 # coffins on fire / the papyrus exists
put('riser.wav', S(20) - 1.2, 0.16, 0.3); put('boom.wav', S(21), 0.24)                # into the title
bed('wind.wav', S(25), S(30), 0.05); bed('room.wav', S(40), S(52), 0.03)
put('march.wav', S(52), 0.07, 1.0, 5.0); bed('wind.wav', S(54), S(78), 0.04)          # the inspection
put('dig.wav', S(59), 0.08, 0.8, 3.0); put('sting.wav', S(65), 0.14); put('impact.wav', S(71), 0.12)
put('paper.wav', S(76), 0.1); put('sting.wav', S(77), 0.1)
bed('wind.wav', S(82), S(95), 0.04); put('thud.wav', S(94), 0.1)
bed('crowd.wav', S(100), S(110), 0.05); bed('fire.wav', S(100), S(106), 0.03)           # the march to Paser's house
bed('room.wav', S(116), S(140), 0.03); put('paper.wav', S(116), 0.1); put('scratch.wav', S(131), 0.08)
put('heartbeat.wav', S(156), 0.13, 0.8, 7.0); put('fire.wav', S(163), 0.08, 0.6, 3.0); put('boom.wav', S(163) + 1.6, 0.16)
put('sting.wav', S(172), 0.12); put('impact.wav', S(186), 0.1)
put('paper.wav', S(194), 0.1); put('sting.wav', S(200), 0.12); put('scratch.wav', S(203), 0.08)
put('stone.wav', S(220), 0.1); bed('drone.wav', S(222), S(229), 0.04)
put('tick.wav', S(233), 0.07, 0.5, 3.0); bed('wind.wav', S(236), S(240), 0.05); put('boom.wav', S(239), 0.16)
put('waves.wav', S(245), 0.05, 1.0, 6.0); put('sting.wav', S(250), 0.12); bed('drone.wav', S(253), S(257), 0.04)
# --- Momento sound layer (MOMENTO_SYSTEM.md): sub boom on every number pop, foley on the new clips, silence drops on punchlines
import sys as _s; _s.path.insert(0, os.path.join(R, 'tools')); import film as _F
for g in _F.segments():
    if g.get('big'): put('sub.wav', g['t0'] + 0.05, 0.16); put('pop.wav', g['t0'] + 0.05, 0.06)
    if g.get('ann'): put('scratch.wav', g['t0'] + 0.4, 0.07)
DROPS = []
for d in [21, 71, 163, 205, 250]: put('boom.wav', S(d), 0.16)
env = np.ones(N, np.float32)
for d in DROPS:
    a = int(S(d) * SR); b = int((S(d) + 2.8) * SR); r = int(0.25 * SR); r2 = int(1.2 * SR)
    env[a - r:a] = np.minimum(env[a - r:a], np.linspace(1, 0.06, r)); env[a:b] = 0.06; env[b:b + r2] = np.minimum(env[b:b + r2], np.linspace(0.06, 1, r2))
music *= env[:, None]
sfx *= (1 - 0.35 * sm)[:, None]

mix = music + sfx + np.repeat(voice[:, None], 2, 1)
f = int(0.8 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; f = int(2.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
pre = os.path.join(R, 'build', '_mix_pre.wav'); sf.write(pre, mix, SR, subtype='FLOAT')
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', pre, '-af', 'loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.76:level=false")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-ar', str(SR), '-c:a', 'pcm_s16le', os.path.join(R, 'build', 'mix.wav')], check=True)
os.remove(pre); print('mix.wav', round(N / SR, 2), 's; measured', j['input_i'], 'LUFS')
