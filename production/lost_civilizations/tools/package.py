"""Build the upload package in delivery/lost_civilizations/: description (with chapters), credits, titles, tags, captions, thumbnail."""
import os, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(REPO, 'delivery', 'lost_civilizations')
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
    NUM = {'TEN': 10, 'NINE': 9, 'EIGHT': 8, 'SEVEN': 7, 'SIX': 6, 'FIVE': 5, 'FOUR': 4, 'THREE': 3, 'TWO': 2, 'ONE': 1}
    for x in tl['items']:
        if x['type'] == 'card' and x.get('line1', '').startswith(('NUMBER', 'EPILOGUE')): chapters.append((x['start'], (f"#{NUM[x['line1'].split()[-1]]} " if x['line1'].startswith('NUMBER') else 'Epilogue: ') + nice_title(x['line2'])))
    desc = ["Ten civilisations that the world forgot, some for thousands of years, and the people who found them again: a farmer's plough at "
            "Ugarit, a colossal stone head in a Mexican cane field, a Swiss explorer in disguise at Petra, railway engineers at Harappa, "
            "a royal archive of clay tablets in Anatolia, and Schliemann's trench through the mound of Troy.",
            "",
            "Counting down from Ugarit to Troy: the Olmecs, Great Zimbabwe, the Kingdom of Kush, the Nabataeans of Petra, the Sumerians, the "
            "Minoans, the Indus Valley civilisation and the Hittites. For each one: how it was lost, how it was found, and what we still "
            "cannot read or explain.",
            "", "CHAPTERS"]
    desc += [f'{ts(t)} {name}' for t, name in chapters]
    desc += ["", "SOURCES AND FURTHER READING",
             "M. Yon, The City of Ugarit at Tell Ras Shamra (2006); E. Cline, 1177 BC (2014); C. Pool, Olmec Archaeology and Early Mesoamerica (2007); "
             "I. Pikirayi, The Zimbabwe Culture (2001); UNESCO World Heritage listings for Great Zimbabwe, Meroe, Petra, Hattusa and Troy; "
             "C. Rilly on Meroitic; S. Parcak & C. Tuttle, BASOR 2016 (Petra platform); British Museum and Penn Museum on the Royal Cemetery at Ur; "
             "A. Evans, The Palace of Minos; G. Possehl, The Indus Civilization (2002); J. M. Kenoyer on Harappa; "
             "T. Bryce, The Kingdom of the Hittites (2005); J. Latacz, Troy and Homer (2004).",
             "", "ABOUT THE IMAGES",
             "Artefacts, sites and documents are shown in real photographs and archive photographs. Dramatised scenes (people at work, cities "
             "as they may have looked, the 1928 discovery) are AI-generated reconstructions: artistic impressions of events no camera saw, not "
             "evidence or archive footage. Maps are drawn for this video from real coordinates; routes on them are schematic. Narration is a synthetic voice (Kokoro).",
             "", "MUSIC", json.load(open(os.path.join(ROOT, 'music.json')))['credit']]
    used = sorted({c['file'].rsplit('.', 1)[0] for c in json.load(open(os.path.join(ROOT, 'music.json')))['cues']})
    desc += ['Tracks: ' + ', '.join(f'"{u}"' for u in used)]
    cr = json.load(open(os.path.join(B, 'photos', 'credits.json')))
    lines = ['IMAGE CREDITS (Wikimedia Commons; full links in the pinned comment / credits file)']; full = ['IMAGE CREDITS (Wikimedia Commons)']
    items = tl['items']; srcs = {x.get('src', '') for x in items} | {sd.get('src', '') for x in items for sd in x.get('sides', [])}
    on_screen = {os.path.splitext(os.path.basename(s_))[0] for s_ in srcs if '/photos/' in s_}   # credit only photos that are actually in the film
    miss = sorted(on_screen - set(cr)); assert not miss, f'photos on screen without a credit: {miss}'
    for k, c in sorted(cr.items()):
        if k not in on_screen: continue
        art = ' '.join((c['artist'] or 'unknown').split()).replace(' (talk)', '')
        art = {'Unknown authorUnknown author': 'unknown'}.get(art, art)
        full.append(f"- {c['title'][5:].rsplit('.', 1)[0]} · {art} · {c['license']} · {c['page']}")
        lines.append(f"- {c['title'][5:].rsplit('.', 1)[0][:30].rstrip(' ,-(')} · {art[:22].strip()} · {c['license'].replace('Public domain', 'PD')}")
    tail = ['', 'Maps and diagrams: made for this video with Natural Earth data (public domain); borders and positions approximate.', 'Sound effects: synthesized for this video.']
    full += tail
    short = desc + [''] + lines + tail
    if len('\n'.join(short)) >= 5000:   # YouTube limit: keep the full list in credits.txt and point to it
        short = desc + ['', f'IMAGE CREDITS: {len(lines) - 1} photographs from Wikimedia Commons (CC BY, CC BY-SA, CC0 and public domain). '
                            'Every author, licence and link is listed in the pinned comment.'] + tail
    open(os.path.join(OUT, 'description.txt'), 'w').write('\n'.join(short) + '\n')
    open(os.path.join(OUT, 'credits.txt'), 'w').write('\n'.join(full) + '\n')
    n = len('\n'.join(short)); print('description', n, 'chars'); assert n < 5000, 'description too long for YouTube'
    open(os.path.join(OUT, 'titles.txt'), 'w').write(
        "10 Lost Civilizations That Were Forgotten for Thousands of Years\n"
        "10 Lost Civilizations History Forgot, and How They Were Found\n"
        "10 Ancient Civilizations That Vanished, Then Were Rediscovered\n")
    open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join([
        'lost civilizations', 'ancient civilizations', 'forgotten civilizations', 'lost cities', 'ancient history', 'ugarit', 'olmecs',
        'great zimbabwe', 'kingdom of kush', 'meroe', 'petra', 'nabataeans', 'sumerians', 'minoans', 'knossos', 'indus valley civilization',
        'mohenjo daro', 'harappa', 'hittites', 'hattusa', 'troy', 'archaeology documentary', 'history documentary', 'ancient world files']) + '\n')
    shutil.copy(os.path.join(B, 'captions.srt'), os.path.join(OUT, 'captions_en.srt'))
    # Thumbnail: the real photograph of the Treasury at Petra, two short lines over a dark band at the top.
    W, H = 1280, 720
    src = Image.open(os.path.join(B, 'photos', '05-01-1.jpg')).convert('RGB'); sw, sh = src.size
    cw = sw; ch = int(cw * 9 / 16); y0 = max(0, min(sh - ch, int(sh * 0.30 - ch / 2)))
    if ch > sh: ch = sh; cw = int(ch * 16 / 9); y0 = 0
    th = src.crop(((sw - cw) // 2, y0, (sw - cw) // 2 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    th = ImageEnhance.Color(ImageEnhance.Contrast(th).enhance(1.15)).enhance(1.1)
    g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([0, y, W, y], fill=int(max(0, (H * 0.45 - y) / (H * 0.45)) * 200))
    th = Image.composite(Image.new('RGB', (W, H), (12, 8, 6)), th, g)
    d = ImageDraw.Draw(th)
    f1 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 104); f2 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 60)
    for dx, dy in ((5, 5), (0, 0)):
        d.text((W / 2 + dx, 92 + dy), "10 LOST", font=f1, fill=(0, 0, 0) if dx else (245, 226, 170), anchor='mm')
        d.text((W / 2 + dx, 186 + dy), "CIVILIZATIONS", font=f2, fill=(0, 0, 0) if dx else (255, 255, 255), anchor='mm')
    th.save(os.path.join(OUT, 'thumbnail.jpg'), quality=92)
    open(os.path.join(OUT, 'README.md'), 'w').write(
        "# 10 Lost Civilizations (upload package)\n\n"
        "- `lost_civilizations.mp4`: the film (Git LFS)\n- `titles.txt`: recommended title first (vidIQ score 88)\n"
        "- `description.txt`: paste as the YouTube description (chapters included)\n"
        "- `tags.txt`, `captions_en.srt`, `thumbnail.jpg`\n- `credits.txt`: full photo credits with links (post as the pinned comment)\n\n"
        "This film contains AI-generated dramatisations (not labelled on screen; disclosed in the description). When uploading, answer YES to YouTube's 'altered or synthetic content' question.\n")
    print('package written to', OUT)

if __name__ == '__main__': main()
