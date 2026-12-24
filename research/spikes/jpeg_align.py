"""SPIKE ONLY: if redaction boxes are snapped outward to the JPEG block grid, is the decoded box exactly black?"""
import sys, pathlib, cv2, numpy as np
corpus = pathlib.Path(sys.argv[1]); rng = np.random.default_rng(7)
imgs = [cv2.imdecode(np.fromfile(str(corpus/f"{i}_{v}.png"), np.uint8), 0) for i in range(3) for v in ("scan300","poor200","photocopy")]
SAMPLING = {"4:2:0": cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420, "4:4:4": cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444}
def trial(snap, q, colour):
    worst = bad = n = 0
    for im in imgs:
        a = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR) if colour else im.copy()
        if colour: a = np.clip(a.astype(int) + np.array([12, 0, -14]), 0, 255).astype(np.uint8)
        H, W = im.shape; boxes = []
        for _ in range(25):
            x, y = int(rng.integers(0, W-400)), int(rng.integers(0, H-80)); w, h = int(rng.integers(60, 380)), int(rng.integers(20, 60))
            x0, y0, x1, y1 = x, y, x+w, y+h
            if snap: x0, y0, x1, y1 = x0//snap*snap, y0//snap*snap, min(W, -(-x1//snap)*snap), min(H, -(-y1//snap)*snap)
            a[y0:y1, x0:x1] = 0; boxes.append((x0, y0, x1, y1))
        d = cv2.imdecode(cv2.imencode(".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, q] + ([cv2.IMWRITE_JPEG_SAMPLING_FACTOR, SAMPLING[colour]] if colour else []))[1], cv2.IMREAD_COLOR if colour else 0)
        for x0, y0, x1, y1 in boxes:
            m = int(d[y0:y1, x0:x1].max()); worst = max(worst, m); bad += m > 0; n += 1
    return f"boxes not exactly black {bad:3d}/{n}, brightest pixel {worst:3d}"
for colour in (None, "4:2:0", "4:4:4"):
    for snap in (0, 8, 16):
        for q in (60, 80): print(f"{'colour ' + colour if colour else 'grey':<13} snap={snap:<3} q={q}: {trial(snap, q, colour)}")
