"""SPIKE ONLY: how far do traces of a covered name reach when a scan has been saved, moved or resized more than once?

Same method as halo_spike.py: same-width names in a fixed-width font with identical surroundings, so any difference
outside the name's own ink is a trace. Each cell counts name pairs (of 60) that still differ beyond that many pixels.
Ring treatments change only the pixels within RING of the box, and leave the box size alone. The paper colour is taken
from beyond the ring, so that it cannot depend on the covered name. 'most' is the largest number of differing pixels.
"""
import itertools, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
NAMES = ["Marama", "Hoani?", "Wiremu", "Sandra", "Philip", "Tamati"]; PADS = (0, 2, 8, 16, 18, 24, 32, 40); RING = 48; OFF = [(0, 0), (3, 5), (6, 2), (1, 7)]
def page(name, ink, paper, noise, ox, oy, dpi=200):
    px = round(11 * dpi / 72); f = ImageFont.truetype("C:/Windows/Fonts/cour.ttf", px); im = Image.new("RGB", (900, 300), "white"); d = ImageDraw.Draw(im); lh = round(px * 1.15); w = f.getlength("x")
    for r, t in enumerate(("the statement of the witness was", "xx said that " + " " * len(name) + " was there", "and then the car was driven away")): d.text((20 + ox, 60 + oy + r * lh), t, font=f, fill=ink)
    d.text((20 + ox + w * len("xx said that "), 60 + oy + lh), name, font=f, fill=ink); a = np.array(im).astype(np.float32) * paper / 255
    return np.clip(a + noise, 0, 255).astype(np.uint8)
def jpeg(q): return lambda a: cv2.imdecode(cv2.imencode(".jpg", a[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420])[1], 1)[..., ::-1]
def scale(k): return lambda a: cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
def turn(a): h, w = a.shape[:2]; return cv2.warpAffine(a, cv2.getRotationMatrix2D((w / 2, h / 2), .7, 1), (w, h), flags=cv2.INTER_LINEAR, borderValue=(255,) * 3)
shift = lambda a: a[5:, 3:]
J = {"saved once": [("j", 75)], "twice, same position": [("j", 75), ("j", 60)], "twice, moved between": [("j", 75), shift, ("j", 60)], "three times, moved": [("j", 75), shift, ("j", 60), shift, ("j", 75)],
     "twice, enlarged by half": [("j", 75), scale(1.5), ("j", 75)], "twice, shrunk by a third": [("j", 75), scale(2 / 3), ("j", 75)], "twice, turned slightly": [("j", 75), turn, ("j", 75)]}
def run(steps, a, lossless=False):
    for s in steps: a = (a if lossless else jpeg(s[1])(a)) if isinstance(s, tuple) else s(a)
    return a
grey = lambda a: cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_RGB2GRAY); g16 = lambda g: (np.round(g / 17) * 17).astype(np.uint8)
def dist(shape, b): y, x = np.mgrid[:shape[0], :shape[1]]; return np.maximum(np.maximum(b[0] - x, x - b[2] + 1), np.maximum(b[1] - y, y - b[3] + 1)).clip(0)
def paper_of(g, D): r = g[(D > RING) & (D <= 2 * RING)]; return int(np.bincount(r[r > np.median(r) - 30], minlength=256).argmax())
def light(g, D): p = paper_of(g, D); o = g.copy(); o[(D <= RING) & (g >= p - 60)] = p; return o            # light pixels near the box become plain paper
def two(g, D): p = paper_of(g, D); o = g.copy(); m = D <= RING; o[m] = np.where(g[m] >= p * .6, p, 0); return o  # near the box, only paper or ink
T = {"colour": lambda a, D: a, "grey": lambda a, D: grey(a), "16 greys": lambda a, D: g16(grey(a)), "light pixels flattened": lambda a, D: g16(light(grey(a), D)), "ring in black and white": lambda a, D: g16(two(grey(a), D))}
pairs = list(itertools.combinations(range(len(NAMES)), 2)); print(f"{'ink, paper, history':<46}{'shown as':<26}" + "".join(f"{'+' + str(p):>5}" for p in PADS) + "   furthest  strongest    most")
sel = sys.argv[1].split(",") if len(sys.argv) > 1 else ["black", "blue"]
for iname, ink in (("black", (0, 0, 0)), ("blue", (20, 40, 170))):
    if iname not in sel: continue
    for pname, paper, sd in (("white", 255, 0), ("grainy grey", 236, 4)):
        for h, steps in J.items():
            cnt = {t: np.zeros(len(PADS), int) for t in T}; far = dict.fromkeys(T, 0); top = dict.fromkeys(T, 0); most = dict.fromkeys(T, 0)
            for ox, oy in OFF:
                noise = np.random.default_rng(ox * 9 + oy).normal(0, sd, (300, 900, 1)).astype(np.float32) if sd else 0
                src = [page(n, ink, paper, noise, ox, oy) for n in NAMES]; blank = run(steps, page(" " * 6, ink, paper, noise, ox, oy), True).astype(int)
                m = np.any([np.abs(run(steps, s, True).astype(int) - blank).max(2) > 0 for s in src], 0); ys, xs = np.where(m); b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
                out = [run(steps, s) for s in src]; D = dist(m.shape, b)
                for t, fn in T.items():
                    v = [fn(o, D).astype(int) for o in out]; v = [x if x.ndim == 3 else x[..., None] for x in v]
                    for i, j in pairs:
                        df = np.abs(v[i] - v[j]).max(2); r = D[df > 0].max(initial=0); cnt[t] += [r > p for p in PADS]; far[t] = max(far[t], r); top[t] = max(top[t], df[D > 0].max()); most[t] = max(most[t], int((df[D > 0] > 0).sum()))
            for t in T: print(f"{iname + ', ' + pname + ', ' + h:<46}{t:<26}" + "".join(f"{c:>5}" for c in cnt[t]) + f"{far[t]:>11}{top[t]:>11}{most[t]:>8}")
