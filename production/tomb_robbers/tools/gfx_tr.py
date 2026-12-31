"""Graphics for the tomb-robbery film -> build/gfx/<name>.png (1920x1080). Facts: research.md (R4-R8, R19, R24).
Style matches the Tutankhamun film (dark warm ground, Cinzel names, Inter labels, gold / red accents)."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tut_bloodline', 'tools'))
import gfx_tut as G
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'gfx'); os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
GOLD, RED, CREAM, DIM = G.GOLD, G.RED, G.CREAM, G.DIM
CIN, CINs, INT, INTs, INTb = G.CIN, G.CINs, G.INT, G.INTs, G.INTb
CINL = G.F('Cinzel.ttf', 96); CINM = G.F('Cinzel.ttf', 52)
def save(im, n): im.save(os.path.join(OUT, n + '.png'))

def title():
    im = G.bg(); d = ImageDraw.Draw(im)
    G.spaced(d, (W / 2, 330), 'ANCIENT WORLD FILES', INTs, GOLD, 8, 'm')
    d.text((W / 2, 470), "THE TOMB ROBBERS'", font=CINL, fill=CREAM, anchor='mm')
    d.text((W / 2, 590), 'TRIAL', font=CINL, fill=CREAM, anchor='mm')
    d.rectangle([W / 2 - 90, 668, W / 2 + 90, 671], fill=GOLD)
    G.spaced(d, (W / 2, 712), 'THEBES  ·  YEAR 16 OF RAMESSES IX  ·  ABOUT 1110 BC', INTs, DIM, 5, 'm')
    save(im, 'title')

def portrait(path, box):
    p = Image.open(path).convert('RGB'); w, h = p.size
    x0, y0, x1, y1 = [int(v) for v in (box[0] * w, box[1] * h, box[2] * w, box[3] * h)]
    return p.crop((x0, y0, x1, y1))

def mayors():
    im = G.bg(); d = ImageDraw.Draw(im)
    L = portrait(os.path.join(ROOT, 'build/stills/ch_paser.png'), (0.30, 0.0, 0.85, 1.0)).resize((760, 760))
    R = portrait(os.path.join(ROOT, 'build/stills/ch_pawero.png'), (0.25, 0.0, 0.80, 1.0)).resize((760, 760))
    for img, x in ((L, 140), (R, 1020)):
        im.paste(img, (x, 110)); d.rectangle([x - 2, 108, x + 762, 872], outline=GOLD, width=2)
    d.text((520, 930), 'PASER', font=CINM, fill=CREAM, anchor='mm'); d.text((520, 985), 'mayor of Thebes, east bank', font=INT, fill=GOLD, anchor='mm')
    d.text((1400, 930), 'PAWERO', font=CINM, fill=CREAM, anchor='mm'); d.text((1400, 985), 'mayor of the west bank, chief of the Medjay', font=INT, fill=GOLD, anchor='mm')
    d.text((W / 2, 490), 'VS', font=CINM, fill=GOLD, anchor='mm')
    save(im, 'mayors')

def paser_fade():
    p = Image.open(os.path.join(ROOT, 'build/stills/ch_paser.png')).convert('RGB').resize((W, H))
    p = ImageEnhance.Color(p).enhance(0.15); p = ImageEnhance.Brightness(p).enhance(0.55)
    save(p, 'paser_fade')

ROWS = [('Amenhotep I', 'INTACT'), ('Intef, with his dog on the stela', 'INTACT'), ('Nubkheperre Intef', 'tunnel begun · INTACT'),
        ('Sekhemre-wepmaat Intef', 'stela bored · INTACT'), ('Sobekemsaf and queen Nubkhaas', 'VIOLATED'), ('Seqenenre Tao', 'INTACT'),
        ('the second Seqenenre Tao', 'INTACT'), ('Kamose', 'INTACT'), ('Ahmose-Sapair', 'INTACT'), ('Mentuhotep', 'INTACT')]
def ledger(name, shown, status_upto, total=False):
    im = G.bg(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([300, 70, 1620, 1010], 14, fill=(46, 38, 26), outline=(110, 92, 60), width=2)
    G.spaced(d, (W / 2, 108), 'INSPECTION OF THE ROYAL TOMBS', INTs, GOLD, 6, 'm')
    d.text((W / 2, 150), 'Year 16, third month of the flood season, day 18', font=INTs, fill=DIM, anchor='mm')
    y = 205
    for i, (k, st) in enumerate(ROWS[:shown]):
        hi = i == shown - 1 and not total
        d.text((360, y), f'{i + 1}.', font=INT, fill=DIM)
        d.text((410, y - 6), k, font=CIN, fill=CREAM if hi or total else (205, 195, 175))
        if i < status_upto:
            col = RED if st == 'VIOLATED' else (150, 200, 120)
            d.text((1560, y), st, font=INT, fill=col, anchor='ra')
        y += 66
    if total:
        d.line([360, y + 4, 1560, y + 4], fill=(110, 92, 60), width=2)
        d.text((360, y + 24), 'TOTAL: 10 royal tombs · 9 intact · 1 violated', font=G.F('InterDisplay-ExtraBold.otf', 40), fill=CREAM)
        d.text((360, y + 84), 'tombs of the citizens of Thebes: "the thieves had violated them all"', font=INTs, fill=DIM)
    d.text((W / 2, 1040), 'after Papyrus Abbott (translation T. E. Peet, 1930) · illustration', font=G.F('Inter-SemiBold.otf', 17), fill=DIM, anchor='mm')
    save(im, name)

def tally(name, n, bad, label, all_red=False):
    im = G.bg(); d = ImageDraw.Draw(im)
    gap = 150; x0 = W / 2 - gap * (n - 1) / 2
    for i in range(n):
        x = x0 + i * gap; col = RED if (all_red or i in bad) else GOLD
        d.polygon([(x, 430), (x - 55, 560), (x + 55, 560)], outline=col, fill=(60, 20, 16) if (all_red or i in bad) else (40, 32, 20), width=4)
    d.text((W / 2, 680), label, font=INTb, fill=CREAM, anchor='mm')
    save(im, name)

def years():
    im = G.bg(); d = ImageDraw.Draw(im)
    d.line([360, 540, 1560, 540], fill=DIM, width=3)
    for x, top, sub, col in ((480, 'YEAR 13', 'the robbery', RED), (1440, 'YEAR 16', 'the inspection and the trials', GOLD)):
        d.ellipse([x - 14, 526, x + 14, 554], fill=col)
        d.text((x, 470), top, font=INTb, fill=CREAM, anchor='mm'); d.text((x, 610), sub, font=INT, fill=col, anchor='mm')
    d.text((W / 2, 760), 'reign of Ramesses IX', font=INTs, fill=DIM, anchor='mm')
    save(im, 'years')

ROSTER = [('HAPIWER', 'stone-cutter'), ('SETEKHNAKHT', 'carpenter'), ('HAPIRO', 'stone-cutter'), ('IRENAMUN', 'carpenter'),
          ('AMENEMHAB', 'field-labourer'), ('KAEMWESE', 'water-bearer'), ('AHAUTINUFER', ''), ('AMENPANEFER', 'quarryman')]
def roster(k):
    im = G.bg(); d = ImageDraw.Draw(im)
    G.spaced(d, (W / 2, 150), 'THE EIGHT MEN IN THE PYRAMID', INTs, GOLD, 6, 'm')
    for i, (nm, job) in enumerate(ROSTER[:k]):
        cx = 330 + (i % 4) * 420; cy = 380 + (i // 4) * 330; hi = i == k - 1
        d.rounded_rectangle([cx - 185, cy - 90, cx + 185, cy + 90], 12, fill=(24, 18, 12), outline=RED if (hi and i == 7) else (GOLD if hi else (110, 92, 60)), width=3 if hi else 2)
        d.text((cx, cy - 18), nm, font=CIN, fill=CREAM, anchor='mm'); d.text((cx, cy + 30), job, font=INT, fill=GOLD, anchor='mm')
    d.text((W / 2, 1040), 'names as recorded in Papyrus Amherst (translation T. E. Peet, 1930)', font=G.F('Inter-SemiBold.otf', 17), fill=DIM, anchor='mm')
    save(im, f'roster{k}')

def split():
    im = G.bg(); d = ImageDraw.Draw(im)
    A = Image.open(os.path.join(ROOT, 'build/stills/a46.png')).convert('RGB').resize((900, 506))
    B = Image.open(os.path.join(ROOT, 'build/stills/a81.png')).convert('RGB').resize((900, 506))
    im.paste(A, (40, 240)); im.paste(B, (980, 240))
    d.text((490, 190), 'THE COPPERSMITH', font=CIN, fill=CREAM, anchor='mm'); d.text((490, 800), 'points at an empty, unused tomb', font=INT, fill=GOLD, anchor='mm')
    d.text((1430, 190), 'THE EIGHT THIEVES', font=CIN, fill=CREAM, anchor='mm'); d.text((1430, 800), 'point at the robbed pyramid of Sobekemsaf', font=INT, fill=RED, anchor='mm')
    d.text((W / 2, 900), 'YEAR 16 · THIRD MONTH OF THE FLOOD SEASON · DAY 19', font=INTs, fill=DIM, anchor='mm')
    save(im, 'split')

def peet():
    im = G.bg(); d = ImageDraw.Draw(im)
    d.text((W / 2, 420), 'T. Eric Peet', font=CINL, fill=CREAM, anchor='mm')
    d.text((W / 2, 530), 'The Great Tomb-Robberies of the Twentieth Egyptian Dynasty', font=INT, fill=GOLD, anchor='mm')
    d.text((W / 2, 575), 'Oxford, 1930', font=INTs, fill=DIM, anchor='mm')
    save(im, 'peet')

if __name__ == '__main__':
    title(); mayors(); paser_fade(); years(); split(); peet()
    ledger('ledger1', 1, 1); ledger('ledger2', 3, 2); ledger('ledger3', 3, 3); ledger('ledger4', 4, 4); ledger('ledger5', 10, 10, total=True)
    tally('tally10', 10, {4}, '10 ROYAL TOMBS · 9 INTACT · 1 VIOLATED')
    tally('tally4', 4, {2, 3}, "4 SINGERS' TOMBS · 2 BROKEN INTO")
    tally('tally_red', 10, set(), 'ALL TEN: ROBBED, MOVED OR REBURIED', all_red=True)
    for k in range(1, 9): roster(k)
    print('gfx done')

def leopold():
    im = G.bg(); d = ImageDraw.Draw(im)
    G.spaced(d, (W / 2, 330), 'THE OWNER OF THE STATUETTE', INTs, GOLD, 6, 'm')
    d.text((W / 2, 450), 'Leopold II', font=CINL, fill=CREAM, anchor='mm')
    d.text((W / 2, 550), 'King of the Belgians, 1865–1909', font=INT, fill=GOLD, anchor='mm')
    d.text((W / 2, 610), 'as crown prince, he travelled in Egypt in 1854–55', font=INTs, fill=DIM, anchor='mm')
    save(im, 'leopold')
if __name__ == '__main__': leopold()
