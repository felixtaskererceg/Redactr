"""SPIKE ONLY: how far outside a redaction box can two different same-width names still be told apart, after JPEG?

Same-width names in a fixed-width font, identical surroundings, so any difference outside the box is a JPEG trace.
A cell counts the name pairs that still differ anywhere outside the box. 0 means nothing measurable is left.
"""
import itertools, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
NAMES = ["Marama", "Hoani?", "Wiremu", "Sandra", "Philip", "Tamati"]
F = "C:/Windows/Fonts/cour.ttf"
def page(name, ink, dpi, ox, oy):
    px = round(11 * dpi / 72); f = ImageFont.truetype(F, px); im = Image.new("RGB", (900, 260), "white"); d = ImageDraw.Draw(im)
    lh = round(px * 1.15); w = f.getlength("x")
    for r, t in enumerate(("the statement of the witness was", "xx said that " + " " * len(name) + " was there", "and then the car was driven away")): d.text((20 + ox, 40 + oy + r * lh), t, font=f, fill=ink)
    x = 20 + ox + w * len("xx said that "); d.text((x, 40 + oy + lh), name, font=f, fill=ink)
    return np.array(im)
def ink_box(names, ink, dpi, ox, oy):
    a = [page(n, ink, dpi, ox, oy) for n in names]; blank = page(" " * len(names[0]), ink, dpi, ox, oy)
    m = np.any([np.any(p != blank, axis=2) for p in a], axis=0); ys, xs = np.where(m); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
pairs = list(itertools.combinations(NAMES, 2)); off = [(0, 0), (3, 5), (6, 2), (1, 7)]
print(f"{len(pairs) * len(off)} comparisons per cell; columns are extra margin in source pixels, or whole 8/16-px blocks")
print(f"{'source':<34}{'viewed as':<12}" + "".join(f"{h:>7}" for h in ("0", "16", "blk8", "blk8+2", "blk16", "blk16+1", "blk16+2")))
for ink_name, ink in (("black", (0, 0, 0)), ("blue", (20, 40, 170)), ("red stamp", (200, 20, 40))):
    for q, samp, sname in ((75, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420, "4:2:0"), (75, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444, "4:4:4")):
        cnt = {k: np.zeros(7, int) for k in ("colour", "grey")}; mx = {k: np.zeros(7, int) for k in cnt}
        for ox, oy in off:
            x0, y0, x1, y1 = ink_box(NAMES, ink, 200, ox, oy); dec = {}
            for n in NAMES:
                j = cv2.imencode(".jpg", page(n, ink, 200, ox, oy)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, samp])[1]
                c = cv2.imdecode(j, cv2.IMREAD_COLOR); dec[n] = {"colour": c.astype(int), "grey": cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(int)[..., None]}
            boxes = [(x0 - m, y0 - m, x1 + m, y1 + m) for m in (0, 16)] + [(x0 // b * b - e, y0 // b * b - e, -(-x1 // b) * b + e, -(-y1 // b) * b + e) for b, e in ((8, 0), (8, 2), (16, 0), (16, 1), (16, 2))]
            for a, b in pairs:
                for k in cnt:
                    df = np.abs(dec[a][k] - dec[b][k]).max(axis=2)
                    for i, (l, t, r, bt) in enumerate(boxes):
                        o = df.copy(); o[t:bt, l:r] = 0; cnt[k][i] += o.max() > 0; mx[k][i] = max(mx[k][i], o.max())
        for k in cnt: print(f"{ink_name + ', JPEG q%d %s' % (q, sname):<34}{k:<12}" + "".join(f"{c:>7}" for c in cnt[k]) + "   largest difference " + " ".join(map(str, mx[k])))
