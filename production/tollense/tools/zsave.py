"""Save finished Z Image results: python3 tools/zsave.py 'sid=url' ... (also kept in build/zurls.json)."""
import os, sys, json, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.path.join(R, 'build', 'gen'); os.makedirs(G, exist_ok=True)
P = os.path.join(R, 'build', 'zurls.json'); U = json.load(open(P)) if os.path.exists(P) else {}
for a in sys.argv[1:]:
    sid, url = a.split('=', 1); U[sid] = url
json.dump(U, open(P, 'w'), indent=1)
for sid, url in U.items():
    out = os.path.join(G, f'z_{sid}.png')
    if os.path.exists(out): continue
    r = subprocess.run(['curl', '-sf', '-o', out, url]); print(sid, 'ok' if r.returncode == 0 else 'FAIL')
