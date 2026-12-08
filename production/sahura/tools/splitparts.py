"""Rebuild build/parts/<chapter>.mp4 for unchanged chapters by cutting them frame-exactly out of build/full.mp4."""
import json, os, subprocess, sys
FPS = 30; d = json.load(open('build/timeline.json')); skip = set(sys.argv[1:])
order = sorted({x['chapter'] for x in d['items'] if 'chapter' in x}); os.makedirs('build/parts', exist_ok=True)
for ch in order:
    its = [x for x in d['items'] if x.get('chapter') == ch and x['type'] in ('shot', 'card', 'title')]; t0 = min(x['start'] for x in its)
    nxt = [x['start'] for x in d['items'] if x['type'] in ('shot', 'card') and x['start'] > t0 and x.get('chapter') != ch]
    n = int(round(((min(nxt) if nxt else d['duration']) - t0) * FPS)); a = int(round(t0 * FPS))
    if ch in skip: continue
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/full_v1.mp4', '-vf', f'trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS', '-an',
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS), f'build/parts/{ch}.mp4'], check=True)
    print('cut', ch, n, flush=True)
