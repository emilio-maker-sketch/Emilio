"""Build the upload package in delivery/derinkuyu/: description (with chapters), credits, titles, tags, captions, thumbnail."""
import os, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(REPO, 'delivery', 'derinkuyu')
B = os.path.join(ROOT, 'build')
FONTS = os.path.join(ROOT, '..', 'assets', 'fonts')

SMALL = {'a', 'an', 'and', 'of', 'the', 'over', 'in', 'on', 'to', 'at', 'for', 'from'}
def nice_title(t):
    w = t.lower().split()
    cap = lambda x: '-'.join(p[:1].upper() + p[1:] for p in x.split('-'))
    return ' '.join(x if (i and x in SMALL) else cap(x) for i, x in enumerate(w))

def ts(t): m, s = divmod(int(t), 60); h, m = divmod(m, 60); return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'

def main():
    os.makedirs(OUT, exist_ok=True)
    tl = json.load(open(os.path.join(B, 'timeline.json')))
    chapters = [(0, 'A city under the town')]
    for x in tl['items']:
        if x['type'] == 'card' and x.get('line1', '').startswith('CHAPTER'): chapters.append((x['start'], nice_title(x['line2']).replace('Kaymakli', 'Kaymaklı')))
    desc = ["How was Derinkuyu built? Beneath a small town in Cappadocia, central Turkey, lies an underground city cut by hand at least eight levels "
            "and about 85 metres down into soft volcanic rock.",
            "",
            "In 1963 a man renovating his house knocked through a wall and found a passage behind it. This documentary follows what was found: "
            "how the soft tuff of Cappadocia was carved with hand tools, how air shafts and wells kept people alive below, how the rolling stone doors "
            "worked, who may have begun the city and when, why it was enlarged during the Arab raids on Byzantine Cappadocia, and how it was forgotten "
            "after the 1923 population exchange. The last chapter separates what is known from what is repeated: there is no evidence for 18 levels, "
            "and the famous figure of 20,000 people has no published calculation behind it.",
            "", "CHAPTERS"]
    desc += [f'{ts(t)} {name}' for t, name in chapters]
    desc += ["", "SOURCES AND FURTHER READING",
             "Ö. Aydan & R. Ulusay, 'Geomechanical evaluation of Derinkuyu antique underground city' (Rock Mechanics and Rock Engineering, 2013); "
             "V. Kalas, 'Cappadocia's rock-cut courtyard complexes' (in Housing in Late Antiquity, 2007); "
             "R. M. Dawkins, Modern Greek in Asia Minor (1916); Xenophon, Anabasis 4.5.25; "
             "Acoustical Society of America (2025) on the well shaft; UNESCO World Heritage listing 357 (1985); "
             "R. Ousterhout, Visualizing Community (2017), for Byzantine Cappadocia.",
             "", "ABOUT THE IMAGES",
             "Every picture is a real photograph, archive photograph or artwork; there are no AI images in this film. Maps and diagrams are drawn for "
             "this video and are schematic. Narration is a synthetic voice (Kokoro).",
             "", "MUSIC", json.load(open(os.path.join(ROOT, 'music.json')))['credit']]
    used = sorted({c['file'].rsplit('.', 1)[0] for c in json.load(open(os.path.join(ROOT, 'music.json')))['cues']})
    desc += ['Tracks: ' + ', '.join(f'"{u}"' for u in used)]
    cr = json.load(open(os.path.join(B, 'photos', 'credits.json')))
    lines = ['IMAGE CREDITS (Wikimedia Commons; full links in the pinned comment / credits file)']; full = ['IMAGE CREDITS (Wikimedia Commons)']
    items = tl['items']; srcs = {x.get('src', '') for x in items} | {sd.get('src', '') for x in items for sd in x.get('sides', [])}
    on_screen = {os.path.splitext(os.path.basename(s_))[0] for s_ in srcs if '/photos/' in s_}   # credit only photos that are actually in the film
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
        "How Was Derinkuyu Built? The Underground City Beneath Cappadocia\n"
        "Derinkuyu: Who Dug the Underground City Beneath Cappadocia?\n"
        "A Man Knocked Through His Cellar Wall and Found an Underground City\n")
    open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join([
        'derinkuyu', 'derinkuyu underground city', 'how was derinkuyu built', 'underground city', 'underground cities', 'cappadocia',
        'cappadocia underground city', 'kaymakli', 'kaymakli underground city', 'ozkonak', 'turkey history', 'byzantine cappadocia',
        'ancient engineering', 'history documentary', 'ancient history', 'archaeology documentary', 'ancient world files']) + '\n')
    shutil.copy(os.path.join(B, 'captions.srt'), os.path.join(OUT, 'captions_en.srt'))
    # Thumbnail: a real photograph of a Derinkuyu stairway going down into the dark (the film's first shot), one short line that adds to the title.
    W, H = 1280, 720
    src = Image.open(os.path.join(B, 'photos', '00-00-0.jpg')).convert('RGB'); sw, sh = src.size
    cw = sw; ch = int(cw * 9 / 16); y0 = max(0, min(sh - ch, int(sh * 0.55 - ch / 2)))
    th = src.crop((0, y0, cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    th = ImageEnhance.Contrast(ImageEnhance.Brightness(th).enhance(1.08)).enhance(1.15)
    g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([0, y, W, y], fill=int(max(0, (y - H * 0.45) / (H * 0.55)) * 200))
    th = Image.composite(Image.new('RGB', (W, H), (6, 5, 4)), th, g)
    d = ImageDraw.Draw(th); f1 = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 168)
    for dx, dy in ((6, 6), (0, 0)):
        d.text((W / 2 + dx, H - 150 + dy), '85 M DOWN', font=f1, fill=(0, 0, 0) if dx else (240, 222, 180), anchor='mm')
    th.save(os.path.join(OUT, 'thumbnail.jpg'), quality=92)
    open(os.path.join(OUT, 'README.md'), 'w').write(
        "# How Was Derinkuyu Built? (upload package)\n\n"
        "- `derinkuyu.mp4`: the film (Git LFS)\n- `titles.txt`: recommended title first\n- `description.txt`: paste as the YouTube description (chapters included)\n"
        "- `tags.txt`, `captions_en.srt`, `thumbnail.jpg`\n- `credits.txt`: full photo credits with links (post as the pinned comment)\n\n"
        "Before publishing: add a link to the channel's earlier (2025) Derinkuyu video at the end of the description and as an end-screen card, "
        "and score the title in vidIQ (5 credits) if wanted.\n")
    print('package written to', OUT)

if __name__ == '__main__': main()
