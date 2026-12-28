"""Audio for the Pompeii POV film: narration (build/narration_full.wav), one score cue per chapter with ducking,
sound design keyed to sentence indices (tremors, the eruption, falling stones, the sea, the crowd at Misenum),
-14 LUFS. Writes build/mix.wav (48 kHz stereo)."""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MUS = os.path.join(R, '..', 'cartagena', 'build', 'music'); SFX = os.path.join(R, '..', 'cartagena', 'build', 'sfx')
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

# ---- score: chapter -> cue (mood follows the story: calm town, unease, dread, terror, grief, wonder, finale)
PLAN = ['Score L1 - Cold open.mp3', 'Echoes of Time v2.mp3', 'Ossuary 2 - Turn.mp3', 'Score L3 - Dread.mp3', 'Lightless Dawn.mp3',
        'Despair and Triumph.mp3', 'Ossuary 6 - Air.mp3', 'Dark Times.mp3', 'Anguish.mp3', 'Eternal Hope.mp3', 'Long Note Two.mp3',
        'Ossuary 5 - Rest.mp3', 'Score L2 - Revelation.mp3', 'Lost Frontier.mp3', 'Score L4 - Finale.mp3']
GAIN = [0.5, 0.4, 0.45, 0.5, 0.48, 0.45, 0.42, 0.5, 0.5, 0.42, 0.45, 0.45, 0.48, 0.42, 0.5]
music = np.zeros((N, 2), np.float32)
for k, f in enumerate(PLAN):
    a_ = 0.0 if k == 0 else T(k) - CG
    b_ = (T(k + 1) - CG + 1.2) if k + 1 < len(CH) else TL['total']
    x = load(os.path.join(MUS, f)); L = int((b_ - a_) * SR)
    if len(x) < L: x = np.concatenate([x, x[int(4 * SR):]] * 3)
    seg = x[:L] * GAIN[k]; fi, fo = int(2.0 * SR), int(2.6 * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(a_ * SR); music[s:s + L] += seg[:N - s]
env = np.convolve(np.abs(voice), np.ones(960) / 960, 'same'); act = (env > 0.01).astype(np.float32)
att, rel = 1 - np.exp(-1 / (0.06 * SR)), 1 - np.exp(-1 / (0.5 * SR)); sm = np.empty_like(act); y = 0.0
for i in range(0, N, 480):
    t_ = act[i:i + 480].max(); y += (att * 480 if t_ > y else rel * 480) * (t_ - y); y = min(max(y, 0), 1); sm[i:i + 480] = y
music *= (1 - 0.62 * sm)[:, None]

# ---- sound design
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
put('heartbeat.wav', S(8), 0.16, 0.8, 5.5)                    # "in about eighteen hours..."
put('riser.wav', E(11) - 2.0, 0.2, 0.3); put('boom.wav', E(11) + 0.6, 0.3)     # into the title
bed('room.wav', S(2), S(12), 0.05)                              # the town
bed('crowd.wav', S(12), S(16), 0.035)
bed('crowd.wav', S(20), S(23), 0.05)                            # the amphitheatre riot
put('rumble.wav', S(26), 0.12, 1.0, 4.0)                        # small tremors
put('rumble.wav', S(34), 0.3, 1.2, 6.0); put('impact.wav', S(35), 0.2); put('stone.wav', S(36), 0.18)   # the earthquake of 62/63
put('rumble.wav', S(46), 0.12, 1.0, 3.5)
put('sub.wav', S(54) - 0.3, 0.3); put('boom.wav', S(54), 0.45); put('rumble.wav', S(54) + 0.4, 0.3, 2.0, 8.0)   # the mountain tears open
bed('drone.wav', S(55), S(76), 0.06)
bed('stone.wav', S(57), S(75), 0.07)                            # pumice falling
for i in (59, 60, 61): put('thud.wav', S(i) + 0.2, 0.14)
put('impact.wav', S(73) + 1.5, 0.22)                            # roofs collapse
bed('waves.wav', S(84), S(99), 0.06)                            # at sea
put('stone.wav', S(92), 0.12)
bed('fire.wav', S(102), S(104), 0.06); bed('night.wav', S(104), S(109), 0.05)
put('rumble.wav', S(110), 0.25, 1.0, 5.0)
bed('wind.wav', S(116), S(136), 0.06)
put('sub.wav', S(121), 0.25); put('rumble.wav', S(121), 0.3, 2.0, 9.0); put('impact.wav', S(122), 0.25)   # the surge reaches Herculaneum
put('rumble.wav', S(137), 0.3, 1.2, 6.0); bed('waves.wav', S(138), S(142), 0.08)
put('boom.wav', S(139) + 1.0, 0.25); bed('crowd.wav', S(144), S(147), 0.06); bed('wind.wav', S(142), S(155), 0.08)
put('sub.wav', S(149), 0.25); put('rumble.wav', S(149), 0.3, 1.5, 7.0)
bed('dig.wav', S(168), S(171), 0.05); bed('dig.wav', S(171), S(175), 0.04)
put('paper.wav', S(208), 0.12); put('scratch.wav', S(209) + 1.0, 0.1)
put('rumble.wav', S(219), 0.2, 1.0, 5.0)
put('heartbeat.wav', S(226), 0.14, 0.8, 4.0)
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
