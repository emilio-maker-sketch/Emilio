"""Section 3 of PREPRO.md: one row per narration paragraph with its planned shots (from the script shot lines)."""
import glob, re, os
def kind(src):
    if '/photos/' in src: return 'real photo'
    if '/gen/' in src: return 'reconstruction (still)'
    if '/motion/c_' in src: return 'reconstruction (clip)'
    if '/motion/g_' in src: return 'map / graphic'
    return src
rows = []
for f in sorted(glob.glob('script/*.md')):
    ch = os.path.basename(f)[:-3]; p = 0; para = None
    for ln in open(f):
        ln = ln.rstrip()
        if not ln or ln.startswith('#'): continue
        if ln.startswith('>'):
            m = re.search(r'\|\s*\|\s*(.*?)\s*\{src: ([^}]+)\}', ln); at = re.search(r'\{at: ([^}]+)\}', ln)
            if m: rows.append((f'{ch}.{p}', para if para else '', m.group(1)[:90], kind(m.group(2)), at.group(1) if at else 'paragraph start')); para = None
        else:
            p += 1; para = ' '.join(ln.split()[:8]) + '…'
print('| Ch.para | Narration (first words) | Visual | Kind | Cut on |\n|---|---|---|---|---|')
for r in rows: print('| ' + ' | '.join(x.replace('|', '/') for x in r) + ' |')
