"""Timed on-screen annotations (Momento-style) rendered as transparent PNG clips, overlaid by ffmpeg."""
import os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 30
FB = '/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'; FS = '/home/user/Emilio/production/assets/fonts/Inter-SemiBold.otf'
GOLD, WHITE = (255, 198, 58, 255), (255, 255, 255, 255)
ANN = [  # start, end, anchor (x,y as fraction), big text, small text, align
 (0.8, 6.3, (0.07, 0.10), 'CARTAGENA, SPAIN', 'ROMAN AMPHITHEATRE · JUNE 2026', 'l', 64),
 (33.5, 35.7, (0.07, 0.10), 'NEW CARTHAGE', "HANNIBAL'S CAPITAL IN SPAIN", 'l', 84),
 (35.9, 41.2, (0.93, 0.08), '209 BC', 'ROME STORMS THE CITY', 'r', 150),
 (54.4, 60.0, (0.93, 0.08), '206 BC', 'MUTINEERS BEHEADED', 'r', 150),
]
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
os.makedirs('ann', exist_ok=True); clips = []
for i, (t0, t1, (ax, ay), big, small, al, size) in enumerate(ANN):
    d = f'ann/{i}'; os.makedirs(d, exist_ok=True); n = int((t1 - t0) * FPS)
    fb, fs = ImageFont.truetype(FB, size), ImageFont.truetype(FS, int(size * 0.32))
    for f in range(n):
        t = f / FPS; a = min(ease(t / 0.35), ease((t1 - t0 - t) / 0.3)); dy = (1 - ease(t / 0.35)) * 30
        im = Image.new('RGBA', (W, H)); dr = ImageDraw.Draw(im)
        bw = dr.textlength(big, font=fb); sw = dr.textlength(small, font=fs)
        x = ax * W if al == 'l' else ax * W - max(bw, sw); y = ay * H + dy
        col = GOLD if big[0].isdigit() else WHITE
        dr.text((x, y), big, font=fb, fill=col[:3] + (int(255 * a),), stroke_width=4, stroke_fill=(0, 0, 0, int(200 * a)))
        bar_y = y + size * 1.08
        dr.rectangle([x, bar_y, x + 90 * a, bar_y + 6], fill=GOLD[:3] + (int(255 * a),)) if al == 'l' else dr.rectangle([x + max(bw, sw) - 90 * a, bar_y, x + max(bw, sw), bar_y + 6], fill=GOLD[:3] + (int(255 * a),))
        dr.text((x if al == 'l' else x + max(bw, sw) - sw, bar_y + 18), small, font=fs, fill=(255, 255, 255, int(235 * a)), stroke_width=2, stroke_fill=(0, 0, 0, int(160 * a)))
        im.save(f'{d}/{f:04d}.png')
    out = f'ann/{i}.mov'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{d}/%04d.png', '-c:v', 'qtrle', '-pix_fmt', 'argb', out], check=True)
    clips.append((t0, out))
json.dump(clips, open('ann/clips.json', 'w')); print(clips)
