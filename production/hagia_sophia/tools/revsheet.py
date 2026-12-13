"""python3 tools/revsheet.py out.jpg name1 name2 ... -> labelled 3-column review sheet of build/gen/<name>.png"""
import cv2, numpy as np, sys, os
out, names = sys.argv[1], sys.argv[2:]; tiles = []
for n in names:
    im = cv2.imread(f'build/gen/{n}.png'); im = cv2.resize(im, (640, 360)); cv2.putText(im, n, (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2); tiles.append(im)
while len(tiles) % 3: tiles.append(np.zeros((360, 640, 3), np.uint8))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]))
