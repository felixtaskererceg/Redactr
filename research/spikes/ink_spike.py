"""SPIKE ONLY: can text that no OCR engine reported be found from the pixels alone?
Method: normalise background -> binarise -> drop specks and ruled lines -> merge strokes into word-like blobs -> subtract areas already covered by OCR boxes."""
import json, pathlib, sys, cv2, numpy as np
corpus = pathlib.Path(sys.argv[1]); cache = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")); label = sys.argv[3]
gt = json.loads((corpus/"gt.json").read_text(encoding="utf-8")); rng = np.random.default_rng(3)
def blobs(g):
    s = g.shape[0] / 2339  # scale relative to A4 at 200 dpi
    bg = cv2.medianBlur(cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), 31); bg = cv2.resize(bg, g.shape[::-1])
    n = cv2.GaussianBlur(np.clip(g.astype(np.float32) / np.maximum(bg, 1) * 255, 0, 255), (0, 0), 1.1 * s)
    t, _ = cv2.threshold(n.astype(np.uint8), 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU); t = min(t, 215)
    ink = (n < t).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    w, h, a = st[:, 2], st[:, 3], st[:, 4]
    keep = (a >= 10*s*s) & (h <= 75*s) & (h >= 3*s) & ~((w > 260*s) & (h < 10*s)) & ~((h > 60*s) & (w < 5*s)); keep[0] = False
    ink = keep[lab].astype(np.uint8)
    m = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((max(1, int(5*s)), max(1, int(19*s))), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); out = []
    for i in range(1, k):
        x, y, w, h, a = st[i]
        if h < 11*s or w < 18*s or h > 90*s: continue
        dens = ink[y:y+h, x:x+w].mean()
        if dens < .10: continue
        out.append((x, y, w, h))
    return out
def cover(shape, quads, grow):
    m = np.zeros(shape, np.uint8)
    for q in quads: cv2.fillPoly(m, [np.int32(q)], 1)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def px(box, M, k=300/72):
    x0, y0, x1, y1 = [v*k for v in box]; return np.float32([[x0,y0,1],[x1,y0,1],[x1,y1,1],[x0,y1,1]]) @ np.float32(M).T
print(f"OCR source: {label}\n{'page':<14}{'ocr lines':>10}{'unread blobs':>14}   GT entity words without OCR box -> of those, flagged by ink check")
drop_ok = drop_n = 0
for key, res in cache.items():
    i, v = int(key.split("_")[0]), key.split("_")[1]
    g = cv2.imdecode(np.fromfile(str(corpus/f"{key}.png"), np.uint8), 0); B = blobs(g); s = g.shape[0]/2339
    q = [r[1] for r in res]; C = cover(g.shape, q, max(3, int(9*s)))
    un = [b for b in B if C[b[1]:b[1]+b[3], b[0]:b[0]+b[2]].mean() < .5]
    U = np.zeros(g.shape, np.uint8)
    for x, y, w, h in un: U[y:y+h, x:x+w] = 1
    miss = fl = 0
    for w in gt[i]["words"]:
        if not w["e"]: continue
        m = np.zeros(g.shape, np.uint8); cv2.fillPoly(m, [np.int32(px(w["box"], gt[i]["affine"][v]))], 1); m = m == 1
        if C[m].mean() < .5: miss += 1; fl += U[m].mean() > .3
    # controlled test: hide one OCR line at a time and see whether the ink check notices
    for j in range(len(q)):
        C2 = cover(g.shape, q[:j]+q[j+1:], max(3, int(9*s))); a = np.zeros(g.shape, np.uint8); cv2.fillPoly(a, [np.int32(q[j])], 1)
        hit = any(C2[y:y+h, x:x+w].mean() < .5 and a[y:y+h, x:x+w].mean() > .4 for x, y, w, h in B); drop_n += 1; drop_ok += hit
    print(f"{key:<14}{len(q):>10}{len(un):>14}   {miss} -> {fl}")
print(f"controlled: hid one OCR line at a time; ink check noticed {drop_ok}/{drop_n} = {100*drop_ok/drop_n:.1f}%")
