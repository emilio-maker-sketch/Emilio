"""ElevenLabs paragraph mp3 -> wav (44.1k) + whisper sentence timings + transcript check.
Writes build/narration/<chapter>/<nn>.wav, build/narration/<chapter>.json, build/narration/check.txt"""
import os, re, json, glob, subprocess, difflib
import soundfile as sf
from faster_whisper import WhisperModel
from script_parse import ROOT
SR = 44100
def sentences(p): return [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"‘“])', p) if x.strip()]
def words(s): return re.findall(r"[a-z0-9']+", s.lower())
m = WhisperModel('small.en', device='cpu', compute_type='int8')
out = os.path.join(ROOT, 'build', 'narration'); os.makedirs(out, exist_ok=True)
check = []
for f in sorted(glob.glob(os.path.join(ROOT, 'script', '*.md'))):
    cid = os.path.basename(f)[:-3]; txt = open(f).read().split('\n\n')
    title = txt[0][2:].strip(); paras = [p.strip() for p in txt[1:] if p.strip()]
    d = os.path.join(out, cid); os.makedirs(d, exist_ok=True); rec = {'id': cid, 'title': title, 'paras': []}
    for i, p in enumerate(paras):
        mp3 = os.path.join(ROOT, 'build', 'narr_mp3', f'{cid}__{i:02d}.mp3'); wav = os.path.join(d, f'{i:02d}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ar', str(SR), '-ac', '1', '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.05', wav], check=True)
        a, _ = sf.read(wav); dur = len(a) / SR
        a16 = subprocess.run(['ffmpeg','-v','error','-i',wav,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
        import numpy as np
        segs, _ = m.transcribe(np.frombuffer(a16, np.float32), word_timestamps=True, language='en', beam_size=5)
        ws = [w for s in segs for w in s.words]
        heard = ' '.join(w.word.strip() for w in ws)
        sents = sentences(p); counts = [len(words(s)) for s in sents]
        # map script words to whisper words by sequence alignment
        sw = [w for s in sents for w in words(s)]; hw = [words(w.word)[0] if words(w.word) else '' for w in ws]
        sm = difflib.SequenceMatcher(None, sw, hw, autojunk=False)
        idx = {}
        for a0, b0, n in sm.get_matching_blocks():
            for k in range(n): idx[a0 + k] = b0 + k
        res, pos = [], 0
        for s, c in zip(sents, counts):
            ks = [idx[j] for j in range(pos, pos + c) if j in idx]
            st = ws[ks[0]].start if ks else None; en = ws[ks[-1]].end if ks else None
            res.append({'text': s, 'start': st, 'end': en}); pos += c
        # fill gaps proportionally
        for j, r in enumerate(res):
            if r['start'] is None: r['start'] = res[j-1]['end'] if j else 0.0
            if r['end'] is None: r['end'] = res[j+1]['start'] if j + 1 < len(res) and res[j+1]['start'] else dur
        res[0]['start'] = 0.0; res[-1]['end'] = round(dur, 3)
        for r in res: r['start'] = round(max(0, r['start'] - 0.05), 3); r['end'] = round(min(dur, r['end'] + 0.05), 3)
        ratio = difflib.SequenceMatcher(None, sw, hw, autojunk=False).ratio()
        check.append(f'{ratio:.2f}\t{cid}/{i:02d}\t{dur:.1f}s\tHEARD: {heard}')
        rec['paras'].append({'wav': os.path.relpath(wav, ROOT), 'dur': round(dur, 3), 'sentences': res})
    json.dump(rec, open(os.path.join(out, cid + '.json'), 'w'), indent=1); print(cid, sum(p['dur'] for p in rec['paras']))
open(os.path.join(out, 'check.txt'), 'w').write('\n'.join(sorted(check)))
