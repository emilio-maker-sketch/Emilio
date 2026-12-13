"""python3 tools/fetchgen.py IDX:STAMP_JOBID ...  -> downloads build/gen/<name>.png (name from build/stillreq.json) and records job ids"""
import sys, json, os, subprocess
R = json.load(open('build/stillreq.json')); J = json.load(open('build/genjobs.json')) if os.path.exists('build/genjobs.json') else {}
B = 'https://d8j0ntlcm91z4.cloudfront.net/user_3Mc7GAxjMygvfwG6Iy4auLp26uo/hf_'
for a in sys.argv[1:]:
    i, s = a.split(':'); name = R[int(i)]['name']
    subprocess.run(['curl', '-s', '--max-time', '60', B + s + '.png', '-o', f'build/gen/{name}.png'], check=True)
    J[name] = s.split('_')[-1]
json.dump(J, open('build/genjobs.json', 'w'), indent=1); print('ok', len(sys.argv) - 1)
