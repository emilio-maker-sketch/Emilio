"""Build the upload package in delivery/ancient_legends/: description (with chapters), credits, titles, tags, captions, thumbnail."""
import os, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(REPO, 'delivery', 'ancient_legends')
B = os.path.join(ROOT, 'build')
FONTS = os.path.join(ROOT, '..', 'assets', 'fonts')

SMALL = {'a', 'an', 'and', 'of', 'the', 'over', 'in', 'on', 'to', 'at', 'for', 'from', 'by'}
def nice_title(t):
    w = t.lower().split()
    cap = lambda x: '-'.join(p[:1].upper() + p[1:] for p in x.split('-'))
    return ' '.join(x if (i and x in SMALL) else cap(x) for i, x in enumerate(w))

def ts(t): m, s = divmod(int(t), 60); h, m = divmod(m, 60); return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'

def main():
    os.makedirs(OUT, exist_ok=True)
    tl = json.load(open(os.path.join(B, 'timeline.json')))
    chapters = [(0, 'Introduction')]
    NUM = {'EIGHT': 8, 'SEVEN': 7, 'SIX': 6, 'FIVE': 5, 'FOUR': 4, 'THREE': 3, 'TWO': 2, 'ONE': 1, 'TEN': 10, 'NINE': 9, 'EIGHT': 8, 'SEVEN': 7, 'SIX': 6, 'FIVE': 5, 'FOUR': 4, 'THREE': 3, 'TWO': 2, 'ONE': 1}
    for x in tl['items']:
        if x['type'] == 'card' and x.get('line1', '').startswith(('LEGEND', 'EPILOGUE')): chapters.append((x['start'], (f"#{NUM[x['line1'].split()[-1]]} " if x['line1'].startswith('LEGEND') else 'Epilogue: ') + nice_title(x['line2'])))
    desc = ["For centuries, scholars treated these stories as myths: a doorway to the underworld that killed every living thing, a sunken Egyptian port, "
            "kings buried with their horsemen, a King David many thought never existed, a forgotten empire, the labyrinth of Minos, golden Mycenae "
            "and Troy itself. Then archaeologists started digging.",
            "",
            "Eight ancient legends that turned out to be true, counting down from the Gate to Hell at Hierapolis to Troy: what the ancient "
            "writers said, what was found, and how much of each story is really true.",
            "", "CHAPTERS"]
    desc += [f'{ts(t)} {name}' for t, name in chapters]
    desc += ["", "SOURCES AND FURTHER READING",
             "D. Traill, Schliemann of Troy (1995); H. Pfanz et al., Archaeological and Anthropological Sciences (2018) on the Plutonium of Hierapolis; "
             "F. D'Andria on the Plutonium excavations; F. Goddio and D. Fabre, Egypt's Sunken Treasures (2008); Herodotus, Histories 2 and 4; "
             "S. Rudenko, Frozen Tombs of Siberia (1970); K. Čugunov, H. Parzinger and A. Nagler on Arzhan 2; A. Biran and J. Naveh, IEJ 1993 and 1995 (Tel Dan); "
             "A. Lemaire on the Mesha Stele; T. Bryce, The Kingdom of the Hittites (2005); B. Hrozný (1915); A. Evans, The Palace of Minos; "
             "J. Chadwick, The Decipherment of Linear B (1958); O. Dickinson, The Aegean Bronze Age (1994); M. Korfmann on Troy VI; "
             "J. Latacz, Troy and Homer (2004); E. Cline, The Trojan War: A Very Short Introduction (2013).",
             "", "ABOUT THE IMAGES",
             "Artefacts, sites, inscriptions and documents are shown in real photographs and archive photographs. A few dramatised scenes "
             "(divers, horsemen, burial mounds, excavation scenes, the gas of the Plutonium) are AI-generated reconstructions and short AI-animated clips: "
             "artistic impressions of things no camera saw, not evidence or archive footage. Maps are drawn for this video from real "
             "coordinates on satellite imagery; positions and extents marked as approximate are approximate. Narration is a synthetic voice (Kokoro).",
             "", "MUSIC", json.load(open(os.path.join(ROOT, 'music.json')))['credit']]
    used = sorted({c['file'].rsplit('.', 1)[0] for c in json.load(open(os.path.join(ROOT, 'music.json')))['cues']})
    desc += ['Tracks: ' + ', '.join(f'"{u}"' for u in used if not u.startswith('Score '))]
    if any(u.startswith('Score ') for u in used): desc += ['Original score (cold open, Gate to Hell, discoveries and finale): generated for this video with vidIQ.']
    cr = {}
    items = tl['items']; srcs = {x.get('src', '') for x in items} | {sd.get('src', '') for x in items for sd in x.get('sides', [])}
    on_screen = set()
    for s_ in srcs:   # photos may come from this film's build or another production's (each folder has its own credits.json)
        if '/photos/' not in s_: continue
        d = os.path.dirname(os.path.abspath(s_)); k = os.path.splitext(os.path.basename(s_))[0]
        cj = json.load(open(os.path.join(d, 'credits.json'))); key = os.path.relpath(d, ROOT) + ':' + k
        if k in cj: cr[key] = cj[k]
        on_screen.add(key)
    lines = ['IMAGE CREDITS (Wikimedia Commons; full links in the pinned comment / credits file)']; full = ['IMAGE CREDITS (Wikimedia Commons)']
    miss = sorted(on_screen - set(cr)); assert not miss, f'photos on screen without a credit: {miss}'
    for k, c in sorted(cr.items()):
        if k not in on_screen: continue
        art = ' '.join((c['artist'] or 'unknown').split()).replace(' (talk)', '')
        art = {'Unknown authorUnknown author': 'unknown'}.get(art, art)
        full.append(f"- {c['title'][5:].rsplit('.', 1)[0]} · {art} · {c['license']} · {c['page']}")
        lines.append(f"- {c['title'][5:].rsplit('.', 1)[0][:30].rstrip(' ,-(')} · {art[:22].strip()} · {c['license'].replace('Public domain', 'PD')}")
    tail = ['', 'Maps and diagrams: made for this video with Natural Earth data (public domain); borders and positions approximate.',
            'Satellite imagery: Sentinel-2 cloudless (https://s2maps.eu) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), CC BY 4.0.', 'Sound effects: synthesized for this video.']
    full += tail
    short = desc + [''] + lines + tail
    if len('\n'.join(short)) >= 5000:   # YouTube limit: keep the full list in credits.txt and point to it
        short = desc + ['', f'IMAGE CREDITS: {len(lines) - 1} photographs from Wikimedia Commons (CC BY, CC BY-SA, CC0 and public domain). '
                            'Every author, licence and link is listed in the pinned comment.'] + tail
    open(os.path.join(OUT, 'description.txt'), 'w').write('\n'.join(short) + '\n')
    open(os.path.join(OUT, 'credits.txt'), 'w').write('\n'.join(full) + '\n')
    n = len('\n'.join(short)); print('description', n, 'chars'); assert n < 5000, 'description too long for YouTube'
    open(os.path.join(OUT, 'titles.txt'), 'w').write(
        "8 Ancient Legends That Turned Out to Be True\n"
        "8 Ancient Myths That Archaeologists Proved Were Real\n"
        "8 Legends Everyone Thought Were Myths, Until They Were Found\n")
    open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join([
        'ancient legends', 'legends that were true', 'myths that were real', 'ancient history', 'archaeology documentary', 'history documentary',
        'gate to hell', 'hierapolis', 'plutonium', 'thonis heracleion', 'sunken city', 'scythians', 'pazyryk', 'house of david', 'tel dan stele',
        'hittites', 'hattusa', 'knossos', 'labyrinth', 'minotaur', 'mycenae', 'mask of agamemnon', 'troy', 'schliemann', 'trojan war', 'ancient world files']) + '\n')
    shutil.copy(os.path.join(B, 'captions.srt'), os.path.join(OUT, 'captions_en.srt'))
    # Thumbnail: the real photograph of the Mask of Agamemnon, two short lines over a dark band at the top.
    W, H = 1280, 720
    src = Image.open(os.path.join(B, 'photos', 'ref_07-04-2.jpg')).convert('RGB'); sw, sh = src.size   # the Mask of Agamemnon (stable name: shot ids move when the script changes)
    from PIL import ImageFilter   # the whole mask (frame objects whole): full photo under the title, soft-edged over a blurred copy of itself
    bg = src.crop((0, (sh - int(sw * 9 / 16)) // 2, sw, (sh + int(sw * 9 / 16)) // 2)).resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    th = ImageEnhance.Brightness(bg).enhance(0.55)
    fh = 520; fg = src.resize((int(sw * fh / sh), fh), Image.LANCZOS)
    fm = Image.new('L', fg.size, 0); ImageDraw.Draw(fm).rectangle([40, 40, fg.width - 40, fg.height - 1], fill=255); fm = fm.filter(ImageFilter.GaussianBlur(25))
    th.paste(fg, ((W - fg.width) // 2, H - fh), fm)
    th = ImageEnhance.Color(ImageEnhance.Contrast(th).enhance(1.15)).enhance(1.1)
    g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([0, y, W, y], fill=int(max(0, (H * 0.45 - y) / (H * 0.45)) * 200))
    th = Image.composite(Image.new('RGB', (W, H), (12, 8, 6)), th, g)
    d = ImageDraw.Draw(th)
    f1 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 104); f2 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 60)
    for dx, dy in ((5, 5), (0, 0)):
        d.text((W / 2 + dx, 92 + dy), "8 LEGENDS", font=f1, fill=(0, 0, 0) if dx else (245, 226, 170), anchor='mm')
        d.text((W / 2 + dx, 186 + dy), "THAT WERE TRUE", font=f2, fill=(0, 0, 0) if dx else (255, 255, 255), anchor='mm')
    th.save(os.path.join(OUT, 'thumbnail.jpg'), quality=92)
    open(os.path.join(OUT, 'README.md'), 'w').write(
        "# 8 Ancient Legends That Turned Out to Be True (upload package)\n\n"
        "- `ancient_legends.mp4`: the film (Git LFS)\n- `titles.txt`: recommended title first (vidIQ score 93)\n"
        "- `description.txt`: paste as the YouTube description (chapters included)\n"
        "- `tags.txt`, `captions_en.srt`, `thumbnail.jpg`\n- `credits.txt`: full photo credits with links (post as the pinned comment)\n\n"
        "This film contains AI-generated dramatisations (not labelled on screen; disclosed in the description). When uploading, answer YES to YouTube's 'altered or synthetic content' question.\n")
    print('package written to', OUT)

if __name__ == '__main__': main()
