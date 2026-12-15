"""python3 tools/clipstrip.py out.jpg clip1 clip2 ... -> 5 frames per clip (rows) from build/motion/<clip>.mp4"""
import cv2, numpy as np, sys
out, names = sys.argv[1], sys.argv[2:]; rows = []
for n in names:
    cap = cv2.VideoCapture(f'build/motion/{n}.mp4'); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fr = []
    for k in range(5):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((N - 1) * k / 4)); ok, im = cap.read()
        im = cv2.resize(im, (384, 216)) if ok else np.zeros((216, 384, 3), np.uint8)
        if k == 0: cv2.putText(im, n, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        fr.append(im)
    rows.append(np.hstack(fr))
cv2.imwrite(out, np.vstack(rows))
