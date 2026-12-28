"""Contact sheet of museum images for one topic: python3 tools/msheet.py topic out.jpg [start]"""
import json, sys, os, cv2, numpy as np
db = json.load(open('build/images/museum.json')); recs = db[sys.argv[1]]; st = int(sys.argv[3]) if len(sys.argv) > 3 else 0
recs = recs[st:st + 30]; tiles = []
for i, r in enumerate(recs):
    im = cv2.imread(os.path.join('build/images', r['file']))
    if im is None: continue
    h, w = im.shape[:2]; s = min(300 / w, 220 / h); im = cv2.resize(im, (int(w * s), int(h * s)))
    t = np.full((260, 300, 3), 30, np.uint8); t[:im.shape[0], :im.shape[1]] = im
    cv2.putText(t, f"{st + i} {r['id']}", (4, 236), 0, 0.42, (0, 255, 255), 1); cv2.putText(t, (r['title'] or '')[:42], (4, 252), 0, 0.36, (255, 255, 255), 1); tiles.append(t)
while len(tiles) % 6: tiles.append(np.zeros((260, 300, 3), np.uint8))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(tiles[k:k + 6]) for k in range(0, len(tiles), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 80])
