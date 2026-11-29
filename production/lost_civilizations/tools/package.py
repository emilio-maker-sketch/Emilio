"""Build the upload package in delivery/great_pyramid/: description (with chapters), credits, titles, tags, captions, thumbnail."""
import os, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(REPO, 'delivery', 'great_pyramid')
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
    chapters = [(0, 'The diary in the cave')]
    for x in tl['items']:
        if x['type'] == 'card' and x.get('line1', '').startswith('CHAPTER'): chapters.append((x['start'], nice_title(x['line2']).replace("Builders'", "Builders'")))
    desc = ["How was the Great Pyramid really built? In 2013 archaeologists working in caves on Egypt's Red Sea coast found the oldest inscribed "
            "papyri yet known, among them the logbook of an inspector named Merer, who recorded how his crew carried white limestone down the Nile "
            "to Giza for Khufu's pyramid.",
            "",
            "This documentary follows the evidence, not the myths: the quarry beside the pyramid, copper tools and sand, granite from Aswan, "
            "the harbour at Wadi al-Jarf, a lost branch of the Nile that reached the plateau, the ramps and what the Hatnub quarry ramp does and "
            "does not prove, the town where the builders lived, what they ate, how they were buried, how many there were, and the rooms that "
            "scanning is still finding inside the pyramid today. No AI images: every picture is a real photograph or artwork.",
            "", "CHAPTERS"]
    desc += [f'{ts(t)} {name}' for t, name in chapters]
    desc += ["", "SOURCES AND FURTHER READING",
             "P. Tallet & M. Lehner, The Red Sea Scrolls (2021) and the Wadi al-Jarf papyri (Papyrus Jarf A and B); "
             "M. Lehner & Z. Hawass, Giza and the Pyramids (2017); AERA excavations at Heit el-Ghurab (the Lost City of the Pyramid Builders); "
             "H. Sheisha et al., PNAS 2022 (the Khufu branch of the Nile); Y. Gourdon & R. Enmarch, Hatnub quarry ramp (2018); "
             "K. Morishima et al., Nature 2017 (the Big Void); S. Procureur et al., Nature Communications 2023 (North Face Corridor); "
             "Herodotus, Histories 2.124-125 (tr. A. D. Godley); D. Stocks, Experiments in Egyptian Archaeology (2003).",
             "", "ABOUT THE IMAGES",
             "Every picture is a real photograph, archive photograph or artwork; there are no AI images in this film. Maps and diagrams are drawn for "
             "this video and are schematic. Reconstructions are labelled as models or later images. Narration is a synthetic voice (Kokoro).",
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
        "How Was the Great Pyramid Really Built? The Diary That Explains It\n"
        "The 4,500-Year-Old Diary That Explains How the Great Pyramid Was Built\n"
        "How the Great Pyramid Was Built: The Evidence, Not the Myths (No AI)\n")
    open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join([
        'great pyramid', 'great pyramid of giza', 'how were the pyramids built', 'how was the great pyramid built', 'how pyramids were built',
        'who built the pyramids', 'diary of merer', 'merer', 'wadi al-jarf', 'khufu', 'giza', 'pyramid builders', 'ancient egypt',
        'egyptian pyramids', 'ancient engineering', 'history documentary', 'archaeology documentary', 'scanpyramids', 'ancient world files']) + '\n')
    shutil.copy(os.path.join(B, 'captions.srt'), os.path.join(OUT, 'captions_en.srt'))
    # Thumbnail: a real photograph of the Great Pyramid from the south (cropped above the buses), one short line in the sky.
    W, H = 1280, 720
    src = Image.open(os.path.join(B, 'photos', '01-00-0.jpg')).convert('RGB'); sw, sh = src.size
    cw = sw; ch = int(cw * 9 / 16); y0 = 0
    th = src.crop((0, y0, cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    th = ImageEnhance.Color(ImageEnhance.Contrast(th).enhance(1.15)).enhance(1.1)
    g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([0, y, W, y], fill=int(max(0, (H * 0.42 - y) / (H * 0.42)) * 190))
    th = Image.composite(Image.new('RGB', (W, H), (8, 10, 20)), th, g)
    d = ImageDraw.Draw(th)
    f1 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 112); f2 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 64)
    for dx, dy in ((5, 5), (0, 0)):
        d.text((W / 2 + dx, 95 + dy), "HIS DIARY", font=f1, fill=(0, 0, 0) if dx else (245, 226, 170), anchor='mm')
        d.text((W / 2 + dx, 190 + dy), "4,500 YEARS OLD", font=f2, fill=(0, 0, 0) if dx else (255, 255, 255), anchor='mm')
    th.save(os.path.join(OUT, 'thumbnail.jpg'), quality=92)
    open(os.path.join(OUT, 'README.md'), 'w').write(
        "# How Was the Great Pyramid Really Built? (upload package)\n\n"
        "- `great_pyramid.mp4`: the film (Git LFS)\n- `titles.txt`: recommended title first (vidIQ score 97)\n"
        "- `description.txt`: paste as the YouTube description (chapters included)\n"
        "- `tags.txt`, `captions_en.srt`, `thumbnail.jpg`\n- `credits.txt`: full photo credits with links (post as the pinned comment)\n\n"
        "Suggested posting date: 5-6 December, a few days after Derinkuyu. Add Derinkuyu as an end-screen card (both are 'How was it built?').\n")
    print('package written to', OUT)

if __name__ == '__main__': main()
