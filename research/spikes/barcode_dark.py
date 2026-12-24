"""SPIKE ONLY: do barcodes, photographs and light-on-dark text pass without a warning, and what would notice them?

usage: barcode_dark.py <work folder> <models> [<corpus> <ocr_dump.py output>]      Everything on the page is invented.
With the last two, it also counts false flags on the ordinary test pages.
"""
import os, pathlib, sys
os.environ.setdefault("ORT_DISABLE_TELEMETRY", "1"); sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.stdout.reconfigure(encoding="utf-8")
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from make_corpus import degrade      # importing it only creates the work folder
work, models = pathlib.Path(sys.argv[1]), sys.argv[2]; W, H = 2480, 3508; rng = np.random.default_rng(5)
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im); items = {}
for i in range(6): d.text((200, 180 + i * 70), f"Ordinary line {i} of an invented statement made by nobody in particular.", font=F(44), fill=0)
for n, (bg, fg) in enumerate(((0, 255), (110, 255), (200, 255), (60, 170), (225, 170))):
    y = 760 + n * 150; d.rectangle((200, y, 1500, y + 110), fill=bg); d.text((230, y + 28), "Testname Inventedson 14 Nowhere Road", font=F(48, True), fill=fg); items[f"text {fg} on {bg}"] = (230, y + 28, 1150, y + 82)
def put(name, a, x, y): im.paste(Image.fromarray(a), (x, y)); items[name] = (x, y, x + a.shape[1], y + a.shape[0])
q = cv2.QRCodeEncoder.create().encode("Testname Inventedson 1900-01-01 ref 000000"); put("QR code, 25 mm", cv2.resize(q, (295, 295), interpolation=cv2.INTER_NEAREST), 200, 1650); put("QR code, 12 mm", cv2.resize(q, (142, 142), interpolation=cv2.INTER_NEAREST), 640, 1700)
A = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]; inv = lambda s: "".join("10"[int(c)] for c in s); par = "LLGGLG"; code = "2012345678900"
s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(code[:12])); code = code[:12] + str(-s % 10); par = ["LLLLLL", "LLGLGG", "LLGGLG"][int(code[0])]
bits = "101" + "".join(A[int(c)] if p == "L" else inv(A[int(c)])[::-1] for c, p in zip(code[1:7], par)) + "01010" + "".join(inv(A[int(c)]) for c in code[7:]) + "101"
bar = lambda bits, m, h: np.repeat(np.repeat(np.array([[0 if c == "1" else 255 for c in bits]], np.uint8), m, 1), h, 0); put("shop barcode (EAN)", bar(bits, 4, 190), 1000, 1650)
C39 = {"0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "4": "nnnwwnnnw", "8": "wnnwnnwnn", "*": "nwnnwnwnn"}; bits = "0".join("".join(("1" if i % 2 == 0 else "0") * (3 if e == "w" else 1) for i, e in enumerate(C39[c])) for c in "*2204811*"); put("label barcode (Code 39)", bar(bits, 5, 130), 200, 2050)
put("dense 2D code", cv2.resize(((rng.random((24, 90)) > .5) * 255).astype(np.uint8), (720, 240), interpolation=cv2.INTER_NEAREST), 1150, 2000)
yy, xx = np.mgrid[:520, :760]; ph = 120 + 60 * np.sin(xx / 90) + 40 * np.cos(yy / 70); ph[((xx - 380) / 120) ** 2 + ((yy - 240) / 160) ** 2 < 1] = 190; put("photograph", np.clip(cv2.GaussianBlur(ph.astype(np.float32), (0, 0), 3) + rng.normal(0, 6, ph.shape), 0, 255).astype(np.uint8), 200, 2350)
base = np.array(im)
def blobs(g):      # the check published in ink_spike.py, unchanged
    s = g.shape[0] / 2339; bg = cv2.resize(cv2.medianBlur(cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), 31), g.shape[::-1])
    n = cv2.GaussianBlur(np.clip(g.astype(np.float32) / np.maximum(bg, 1) * 255, 0, 255), (0, 0), 1.1 * s); t, _ = cv2.threshold(n.astype(np.uint8), 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU); ink = (n < min(t, 215)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8); w, h, a = st[:, 2], st[:, 3], st[:, 4]; keep = (a >= 10 * s * s) & (h <= 75 * s) & (h >= 3 * s) & ~((w > 260 * s) & (h < 10 * s)) & ~((h > 60 * s) & (w < 5 * s)); keep[0] = False
    ink = keep[lab].astype(np.uint8); m = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((max(1, int(5 * s)), max(1, int(19 * s))), np.uint8)); k, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    return [(x, y, w, h) for x, y, w, h, a in st[1:] if h >= 11 * s and w >= 18 * s and h <= 90 * s and ink[y:y + h, x:x + w].mean() >= .1]
def big(g):        # any solid mark or picture taller than text: strong local contrast, joined up, with no upper size limit
    s = g.shape[0] / 2339; b = cv2.GaussianBlur(g, (0, 0), 1.5 * s).astype(np.float32); lo = cv2.erode(b, np.ones((int(13 * s),) * 2)); hi = cv2.dilate(b, np.ones((int(13 * s),) * 2)); paper = np.percentile(b, 90)
    m = (((hi - lo) > 45) | (b < paper - 40)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((int(9 * s),) * 2, np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((int(41 * s),) * 2, np.uint8))
    return [tuple(r[:4]) for r in cv2.connectedComponentsWithStats(m, connectivity=8)[2][1:] if r[4] > 60 * 60 * s * s]
def local(g, k=2.2):  # text-sized marks that differ from their own surroundings, lighter or darker, so a grey band does not hide them
    s = g.shape[0] / 2339; b = cv2.GaussianBlur(g, (0, 0), 1.4 * s).astype(np.float32); n = int(41 * s) | 1; dif = b - cv2.blur(b, (n, n)); out = []
    grain = 1.48 * np.median(np.abs(dif - np.median(dif))); lim = max(7, k * grain)
    for ink in ((dif < -lim), (dif > lim)):
        c, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8); w, h, a = st[:, 2], st[:, 3], st[:, 4]; keep = (a >= 14 * s * s) & (h >= 6 * s) & (h <= 75 * s) & (w <= 120 * s); keep[0] = False
        t = keep[lab].astype(np.uint8); m = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((max(1, int(3 * s)), max(1, int(19 * s))), np.uint8))
        out += [(x, y, w, h) for x, y, w, h, a in cv2.connectedComponentsWithStats(m, connectivity=8)[2][1:] if 11 * s <= h <= 90 * s and w >= 45 * s and .12 <= t[y:y + h, x:x + w].mean() <= .8]
    return out
from rapidocr import RapidOCR
ocr = RapidOCR(params={"Det.model_path": f"{models}/multi_PP-OCRv6_det_tiny.onnx", "Rec.model_path": f"{models}/multi_PP-OCRv6_rec_small.onnx", "Global.log_level": "error", "Global.text_score": 0.0})
def share(rects, box, shape): m = np.zeros(shape, np.uint8); [cv2.rectangle(m, (int(x), int(y)), (int(x + w), int(y + h)), 1, -1) for x, y, w, h in rects]; x0, y0, x1, y1 = box; return m[y0:y1, x0:x1].mean()
def ref(quads): return [cv2.boundingRect(np.int32(q)) for q in quads]
for v in ("clean300", "scan300", "poor200", "photocopy"):
    g, M = degrade(base, v, np.random.default_rng(8)); r = ocr(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)); O = [] if r.boxes is None else list(zip(r.txts, ref(r.boxes))); qr = cv2.QRCodeDetector().detectMulti(g); bc = cv2.barcode.BarcodeDetector().detectMulti(g)
    N, I, B, X = blobs(g), blobs(255 - g), big(g), local(g); Q = ref(qr[1]) if qr[0] else []; K = ref(bc[1]) if bc[0] else []
    print(f"\n{v}\n  {'item':<26}{'text read there':<42}{'ink check':>10}{'inverted':>10}{'local':>7}{'big mark':>10}{'QR finder':>11}{'bar finder':>11}")
    for name, (x0, y0, x1, y1) in items.items():
        p = np.float32([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]]) @ np.float32(M).T; x, y, w, h = cv2.boundingRect(np.int32(p)); box = (x, y, x + w, y + h); cx = lambda b: x - 9 < b[0] + b[2] / 2 < x + w + 9 and y - 9 < b[1] + b[3] / 2 < y + h + 9
        t = " ".join(t for t, b in O if cx(b))[:38] or "NOTHING"; f = lambda R: "yes" if share(R, box, g.shape) > .3 else "-"
        print(f"  {name:<26}{t:<42}{f(N):>10}{f(I):>10}{f(X):>7}{f(B):>10}{f(Q):>11}{f(K):>11}")
if len(sys.argv) > 4:      # false flags: marks reported where no text is missing, on the ordinary pages of make_corpus.py
    import json
    cache = json.loads(pathlib.Path(sys.argv[4]).read_text(encoding="utf-8")); print("\nflags on ordinary pages that no reader's box covers")
    for key, res in cache.items():
        g = cv2.imdecode(np.fromfile(f"{sys.argv[3]}/{key}.png", np.uint8), 0); s = g.shape[0] / 2339; C = np.zeros(g.shape, np.uint8); [cv2.fillPoly(C, [np.int32(r[1])], 1) for r in res]; C = cv2.dilate(C, np.ones((int(9 * s),) * 2, np.uint8))
        un = lambda R: sum(C[y:y + h, x:x + w].mean() < .5 for x, y, w, h in R); print(f"  {key:<14} published check {un(blobs(g)):>3}   local {un(local(g)):>3}   big mark {un(big(g)):>3}")
