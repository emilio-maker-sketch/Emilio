"""Split ElevenLabs chapter narration (build/narration/raw/NN.mp3) into paragraph wavs
with sentence timings, in the same format as narrate_local.py.

  python3 tools/narrate_align.py [chapter_id ...]
Aligns script words to faster-whisper word timestamps (difflib), cuts paragraphs in the
middle of the pause between them. The audio is never altered beyond cutting.
"""
import os, sys, re, json, difflib, subprocess
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from script_parse import chapters, ROOT

OUT = os.path.join(ROOT, 'build', 'narration'); RAW = os.path.join(OUT, 'raw'); SR = 24000
def sentences(p): return [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"‘“])', p) if x.strip()]
def toks(t): return [w for w in re.sub(r"[^a-z0-9' ]", ' ', t.lower().replace('-', ' ')).split() if w]

def main():
    model = WhisperModel('base.en', device='cpu', compute_type='int8')
    only = sys.argv[1:]; total = 0
    for ch in chapters():
        if only and ch['id'] not in only: continue
        src = os.path.join(RAW, ch['id'][:2] + '.mp3')
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        audio = np.frombuffer(pcm, dtype=np.float32)
        a16 = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
        segs, _ = model.transcribe(np.frombuffer(a16, dtype=np.float32), word_timestamps=True, language='en')
        hw = []  # (token, start, end)
        for s in segs:
            for w in s.words:
                for t in toks(w.word): hw.append((t, w.start, w.end))
        # script tokens with (para, sentence) ids
        st = []
        for pi, p in enumerate(ch['paras']):
            for si, s in enumerate(sentences(p['text'])):
                for t in toks(s): st.append((t, pi, si))
        sm = difflib.SequenceMatcher(None, [x[0] for x in st], [x[0] for x in hw], autojunk=False)
        tm = [None] * len(st)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n): tm[a + k] = (hw[b + k][1], hw[b + k][2])
        # interpolate missing
        for i in range(len(tm)):
            if tm[i] is None:
                prev = next((tm[j] for j in range(i - 1, -1, -1) if tm[j]), (0, 0))
                tm[i] = (prev[1], prev[1])
        matched = sum(1 for x in sm.get_matching_blocks() for _ in range(x[2]))
        # sentence spans
        span = {}
        for (t, pi, si), (s0, s1) in zip(st, tm):
            k = (pi, si); a0, a1 = span.get(k, (s0, s1)); span[k] = (min(a0, s0), max(a1, s1))
        npara = len(ch['paras']); dur = len(audio) / SR
        pstart = [min(v[0] for k, v in span.items() if k[0] == pi) for pi in range(npara)]
        pend = [max(v[1] for k, v in span.items() if k[0] == pi) for pi in range(npara)]
        cuts = [0.0] + [(pend[i] + pstart[i + 1]) / 2 for i in range(npara - 1)] + [dur]
        d = os.path.join(OUT, ch['id']); os.makedirs(d, exist_ok=True)
        rec = {'id': ch['id'], 'title': ch['title'], 'paras': [], 'voice': 'ElevenLabs Desmond (Higgsfield)'}
        for pi, p in enumerate(ch['paras']):
            c0, c1 = cuts[pi], cuts[pi + 1]
            seg = audio[int(c0 * SR): int(c1 * SR)]
            wav = os.path.join(d, f'{pi:02d}.wav'); sf.write(wav, seg, SR)
            sents = []
            for si, s in enumerate(sentences(p['text'])):
                s0, s1 = span[(pi, si)]
                sents.append({'text': s, 'start': round(max(0, s0 - c0), 3), 'end': round(min(c1, s1) - c0, 3)})
            rec['paras'].append({'wav': os.path.relpath(wav, ROOT), 'dur': round(len(seg) / SR, 3), 'sentences': sents})
        json.dump(rec, open(os.path.join(OUT, ch['id'] + '.json'), 'w'), indent=1)
        total += dur
        print(ch['id'], f'{dur/60:.2f} min', f'matched {matched}/{len(st)} words', flush=True)
    print(f'TOTAL {total/60:.1f} min')

if __name__ == '__main__': main()
