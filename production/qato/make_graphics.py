"""Builds the still graphics for the Furra e Arte Qato ad: upscaled hero, end card layers, caption."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/Emilio/production/qato"
FONTS = "/home/user/Emilio/production/assets/fonts"
W, H = 1920, 1080
NAVY = (45, 60, 83)
GOLD = (150, 105, 45)

cinzel = lambda s: ImageFont.truetype(f"{FONTS}/Cinzel.ttf", s)
corm = lambda s: ImageFont.truetype(f"{FONTS}/CormorantGaramond.ttf", s)
cormi = lambda s: ImageFont.truetype(f"{FONTS}/CormorantGaramond-Italic.ttf", s)

# 1. Hero upscaled to 2x the frame so slow zooms stay sharp.
hero = Image.open(f"{ROOT}/clips/hero.png").convert("RGB")
big = hero.resize((3840, 2149), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
big.save(f"{ROOT}/work/hero_4k.png")

# 2. End-card background: warm cream with soft golden bokeh.
rng = np.random.default_rng(7)
bg = Image.new("RGB", (W, H), (246, 238, 224))
g = np.asarray(bg).astype(float)
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
g *= (1 - 0.35 * np.clip(r, 0, 1))[..., None]
g[..., 2] *= 0.96
bg = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(bok)
for _ in range(70):
    x = rng.uniform(0, W)
    y = rng.uniform(0, H)
    if 380 < x < 1540 and 150 < y < 930:  # keep the centre clean for the logo
        continue
    rad = rng.uniform(14, 60)
    a = int(rng.uniform(40, 110))
    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(222, 170, 80, a))
bok = bok.filter(ImageFilter.GaussianBlur(10))
bg = Image.alpha_composite(bg.convert("RGBA"), bok).convert("RGB")
bg.save(f"{ROOT}/work/card_bg.png")

def centered(text, font, y, fill, spacing=0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(layer)
    if spacing:
        widths = [dd.textlength(c, font=font) for c in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = (W - total) / 2
        for c, w in zip(text, widths):
            dd.text((x, y), c, font=font, fill=fill)
            x += w + spacing
    else:
        w = dd.textlength(text, font=font)
        dd.text(((W - w) / 2, y), text, font=font, fill=fill)
    return layer

# 3. Original logo, scaled uniformly (aspect preserved, no redesign).
logo = Image.open(f"{ROOT}/work/logo_alpha.png")
lw = 640
logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
L.paste(logo, ((W - lw) // 2, 120), logo)
L.save(f"{ROOT}/work/l_logo.png")
ly = 120 + logo.height

centered("FURRA E ARTE QATO", cinzel(58), ly + 40, NAVY + (255,), spacing=10).save(f"{ROOT}/work/l_name.png")
centered("Traditë dhe shije e përgatitur me dashuri.", cormi(52), ly + 128, GOLD + (255,)).save(f"{ROOT}/work/l_slogan.png")
cta = centered("Porositni bakllavanë tuaj për Krishtlindje dhe Vitin e Ri", corm(46), ly + 250, NAVY + (255,))
ImageDraw.Draw(cta).line([(W / 2 - 160, ly + 228), (W / 2 + 160, ly + 228)], fill=GOLD + (200,), width=2)
cta.save(f"{ROOT}/work/l_cta.png")
centered("Gëzuar Festat!", cormi(56), ly + 330, GOLD + (255,)).save(f"{ROOT}/work/l_wish.png")

# 4. Lower-third caption over the hand-rolling shot.
cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shade = Image.new("L", (W, H), 0)
ImageDraw.Draw(shade).rectangle([0, H - 230, W, H], fill=150)
shade = shade.filter(ImageFilter.GaussianBlur(60))
cap.putalpha(shade)
txt = centered("Petët i hapim vetë, një nga një", cormi(60), H - 165, (250, 236, 210, 255))
Image.alpha_composite(cap, txt).save(f"{ROOT}/work/l_caption.png")
print("ok", ly)
