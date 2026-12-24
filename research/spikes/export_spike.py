"""SPIKE ONLY: rebuilt-raster export - size, exact verification, and residue near tight redaction boxes."""
import hashlib
import io
import os
import pathlib
import sys
import time
import zlib

import cv2
import numpy as np
import pikepdf
import psutil
import pypdfium2 as pdfium
from PIL import Image
from pikepdf import Array, Dictionary, Name, Stream

corpus = pathlib.Path(sys.argv[1])
part = sys.argv[2]
digital = (corpus / "digital.pdf").read_bytes()


def png_predict(a):
    """PNG 'up' predictor + deflate, as allowed by PDF FlateDecode /Predictor 15."""
    a = a.reshape(a.shape[0], -1)
    up = np.vstack([a[:1], a[1:] - a[:-1]]).astype(np.uint8)
    tag = np.full((a.shape[0], 1), 2, np.uint8)
    return zlib.compress(np.hstack([tag, up]).tobytes(), 6)


def encode(img, codec):
    h, w = img.shape[:2]
    gray = img.ndim == 2
    d = dict(Type=Name.XObject, Subtype=Name.Image, Width=w, Height=h, BitsPerComponent=8, ColorSpace=Name.DeviceGray if gray else Name.DeviceRGB)
    if codec == "flate":
        n = 1 if gray else 3
        return png_predict(img), {**d, "Filter": Name.FlateDecode, "DecodeParms": Dictionary(Predictor=15, Colors=n, Columns=w, BitsPerComponent=8)}
    if codec == "flate4":  # 16 grey levels
        q = (img >> 4).astype(np.uint8)
        if w % 2:
            q = np.pad(q, ((0, 0), (0, 1)))
        packed = (q[:, 0::2] << 4) | q[:, 1::2]
        up = np.vstack([packed[:1], packed[1:] - packed[:-1]]).astype(np.uint8)
        data = zlib.compress(np.hstack([np.full((h, 1), 2, np.uint8), up]).tobytes(), 6)
        return data, {**d, "BitsPerComponent": 4, "Filter": Name.FlateDecode, "DecodeParms": Dictionary(Predictor=15, Colors=1, Columns=w, BitsPerComponent=4)}
    if codec.startswith("jpeg"):
        q = int(codec[4:])
        return cv2.imencode(".jpg", img if gray else img[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes(), {**d, "Filter": Name.DCTDecode}
    if codec == "g4":
        b = io.BytesIO()
        Image.fromarray(np.where(img < 140, 0, 255).astype(np.uint8)).convert("1", dither=0).save(b, "TIFF", compression="group4", tiffinfo={278: h})
        with Image.open(io.BytesIO(b.getvalue())) as t:
            off, cnt = t.tag_v2[273], t.tag_v2[279]
            photometric = t.tag_v2[262]
        data = b"".join(b.getvalue()[o:o + c] for o, c in zip(off, cnt))
        if len(off) != 1:
            raise RuntimeError("multi-strip")
        return data, {**d, "BitsPerComponent": 1, "Filter": Name.CCITTFaxDecode, "DecodeParms": Dictionary(K=-1, Columns=w, Rows=h, BlackIs1=photometric == 0)}
    raise ValueError(codec)


def build(pages, codec):
    """pages: list of (image, width_pt, height_pt). Entirely new document; nothing copied from a source."""
    pdf = pikepdf.new()
    for img, wp, hp in pages:
        data, d = encode(img, codec)
        im = Stream(pdf, data)
        for k, v in d.items():
            im[f"/{k}"] = v
        pdf.pages.append(pikepdf.Page(pdf.make_indirect(Dictionary(
            Type=Name.Page, MediaBox=Array([0, 0, round(wp, 2), round(hp, 2)]),
            Resources=Dictionary(XObject=Dictionary(Im0=pdf.make_indirect(im))),
            Contents=pdf.make_indirect(Stream(pdf, f"q {wp:.2f} 0 0 {hp:.2f} 0 0 cm /Im0 Do Q".encode()))))))
    b = io.BytesIO()
    pdf.save(b, deterministic_id=True, compress_streams=False, object_stream_mode=pikepdf.ObjectStreamMode.disable)
    return b.getvalue()


ALLOWED = {"Catalog": {"/Type", "/Pages"}, "Pages": {"/Type", "/Kids", "/Count"}, "Page": {"/Type", "/Parent", "/MediaBox", "/Resources", "/Contents"},
           "Image": {"/Type", "/Subtype", "/Width", "/Height", "/BitsPerComponent", "/ColorSpace", "/Filter", "/DecodeParms", "/Length"}, "Contents": {"/Length"}}


def audit(data):
    """Allow-list audit: every object in the file must be a known kind with only known keys."""
    problems, kinds = [], {}
    with pikepdf.open(io.BytesIO(data)) as p:
        if set(p.trailer.keys()) - {"/Root", "/Size", "/ID"}:
            problems.append(f"trailer {set(p.trailer.keys())}")
        for o in p.objects:
            if o is None:
                continue
            t = str(o.get("/Type", "")).lstrip("/") if isinstance(o, (pikepdf.Dictionary, pikepdf.Stream)) else type(o).__name__
            if t == "XObject":
                t = str(o.get("/Subtype")).lstrip("/")
            if isinstance(o, pikepdf.Stream) and not t:
                t = "Contents"
            kinds[t] = kinds.get(t, 0) + 1
            if t not in ALLOWED:
                problems.append(f"unexpected {t}")
            elif set(o.keys()) - ALLOWED[t]:
                problems.append(f"{t} extra keys {set(o.keys()) - ALLOWED[t]}")
    if data.count(b"%%EOF") != 1:
        problems.append("more than one revision")
    return kinds, problems


if part == "size":
    print("A4 output size per page (KB). text = clean rendered page; scan = noisy degraded page")
    doc = pdfium.PdfDocument(digital)
    pagesets = {}
    for dpi in (150, 200, 300):
        pagesets[f"text {dpi}dpi"] = [p.render(scale=dpi / 72, grayscale=True).to_numpy().squeeze() for p in doc]
    s300 = [cv2.imdecode(np.fromfile(str(corpus / f"{i}_scan300.png"), np.uint8), 0) for i in range(3)]
    for dpi in (150, 200, 300):
        f = dpi / 300
        pagesets[f"scan {dpi}dpi"] = [cv2.resize(x, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < 1 else x for x in s300]
    codecs = ["flate", "flate4", "jpeg60", "jpeg80", "g4"]
    print(f"{'':<14}" + "".join(f"{c:>9}" for c in codecs))
    for n, ims in pagesets.items():
        print(f"{n:<14}" + "".join(f"{np.mean([len(encode(x, c)[0]) for x in ims]) / 1024:>9.0f}" for c in codecs))

if part == "verify":
    doc = pdfium.PdfDocument(digital)
    H = doc[0].get_height()
    k = 200 / 72
    pages, masks = [], []
    t = time.perf_counter()
    for p in doc:
        p_img = p.render(scale=k, grayscale=True).to_numpy().squeeze().copy()
        p_img[300:340, 200:600] = 0
        pages.append((p_img, *p.get_size()))
    t_r = time.perf_counter() - t
    for codec in ("flate", "jpeg80"):
        t = time.perf_counter()
        data = build(pages, codec)
        t_b = time.perf_counter() - t
        t = time.perf_counter()
        kinds, problems = audit(data)
        exact = []
        with pikepdf.open(io.BytesIO(data)) as q:
            for i, pg in enumerate(q.pages):
                im = np.array(pikepdf.PdfImage(pg.Resources.XObject.Im0).as_pil_image().convert("L"))
                exact.append(hashlib.sha256(im.tobytes()).digest() == hashlib.sha256(pages[i][0].tobytes()).digest())
        out = pdfium.PdfDocument(data)
        reg = [int(out[i].render(scale=k, grayscale=True).to_numpy().squeeze()[302:338, 202:598].max()) for i in range(len(out))]
        txt = sum(out[i].get_textpage().count_chars() for i in range(len(out)))
        print(f"{codec:<8} {len(data) / 1024 / len(pages):6.0f} KB/page  build={t_b:.2f}s verify={time.perf_counter() - t:.2f}s  pixel-identical to redacted raster={all(exact)}  "
              f"brightest pixel inside box (second renderer)={max(reg)}  text chars={txt}  objects={kinds}  problems={problems or 'none'}")
    print(f"render time {t_r / len(pages) * 1000:.0f} ms/page at 200 dpi")
    # The audit must also CATCH tampering, otherwise it proves nothing.
    good = build(pages[:2], "flate")
    bad = {}
    with pikepdf.open(io.BytesIO(good)) as q:
        q.docinfo["/Author"] = "leak"
        b = io.BytesIO(); q.save(b, compress_streams=False); bad["metadata added"] = b.getvalue()
    with pikepdf.open(io.BytesIO(good)) as q:
        q.attachments["x.txt"] = b"leak"
        b = io.BytesIO(); q.save(b, compress_streams=False); bad["attachment added"] = b.getvalue()
    with pikepdf.open(io.BytesIO(good)) as q:
        q.make_indirect(Dictionary(Secret=pikepdf.String("orphan")))
        q.Root.PieceInfo = Dictionary(A=1)
        b = io.BytesIO(); q.save(b, compress_streams=False); bad["private data key added"] = b.getvalue()
    bad["incremental update appended"] = good + b"\n9 0 obj\n(old revision)\nendobj\nstartxref\n0\n%%EOF"
    for n, d in bad.items():
        try:
            pr = audit(d)[1]
        except Exception as e:  # noqa: BLE001
            pr = [type(e).__name__]
        print(f"   audit catches '{n}': {'YES' if pr else 'NO  <-- GAP'}  {pr}")

if part == "residue":
    print("Residue of a removed name outside its box, when the SOURCE page is a JPEG scan (300 dpi).")
    print("Compares two pages identical except for the name; any difference left outside the box is recoverable signal.")
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 48)

    def page(name):
        im = Image.new("L", (1400, 300), 238)
        d = ImageDraw.Draw(im)
        d.text((60, 120), "Statement of", font=f, fill=30)
        d.text((360, 120), name, font=f, fill=30)
        d.text((60, 200), "was taken at the station on 14 March.", font=f, fill=30)
        return np.array(im), d.textbbox((360, 120), name, font=f)
    A, ba = page("Margaret Ellison")
    B, bb = page("William Hartigan")
    box = (min(ba[0], bb[0]), min(ba[1], bb[1]), max(ba[2], bb[2]), max(ba[3], bb[3]))
    print(f"{'':<26}" + "".join(f"pad {p:>2}px        " for p in (0, 2, 4, 8, 16)))
    for q, col in ((30, 0), (50, 0), (75, 0), (50, 1)):
        def comp(x):
            y = cv2.cvtColor(x, cv2.COLOR_GRAY2BGR) if col else x
            e = cv2.imencode(".jpg", y, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x220000 | 0x1111 if col else 0x111111])[1]
            return cv2.imdecode(e, 0).astype(int)
        a, b = comp(A), comp(B)
        row = f"source JPEG q{q} {'colour' if col else 'grey  '}     "
        for pad in (0, 2, 4, 8, 16):
            m = np.ones_like(a, bool)
            m[max(0, box[1] - pad):box[3] + pad, max(0, box[0] - pad):box[2] + pad] = False
            d = np.abs(a - b) * m
            row += f"{int((d > 0).sum()):>5} px max {int(d.max()):>3} "
        print(row)

if part == "speed":
    pr = psutil.Process()
    doc = pdfium.PdfDocument(digital)
    rss0 = pr.memory_info().rss / 1e6
    for dpi in (100, 200, 300):
        n = 60
        t = time.perf_counter()
        for i in range(n):
            p = doc[i % 6]
            bm = p.render(scale=dpi / 72, grayscale=True)
            a = bm.to_numpy()
            a.sum()
            bm.close()
            p.close()
        dt = time.perf_counter() - t
        print(f"render {dpi} dpi: {dt / n * 1000:5.1f} ms/page = {n / dt * 60:6.0f} pages/min (one core)  rss {pr.memory_info().rss / 1e6:.0f} MB (start {rss0:.0f})")
    big = pikepdf.new()
    src = pikepdf.open(io.BytesIO(digital))
    for _ in range(500):
        big.pages.extend(src.pages)
    b = io.BytesIO()
    big.save(b)
    t = time.perf_counter()
    d = pdfium.PdfDocument(b.getvalue())
    n = len(d)
    t1 = time.perf_counter() - t
    t = time.perf_counter()
    for i in range(0, n, 10):
        p = d[i]
        tp = p.get_textpage()
        tp.get_text_range()
        tp.close()
        p.close()
    print(f"open {n}-page file: {t1:.2f}s; text of {n // 10} pages: {time.perf_counter() - t:.2f}s; rss {pr.memory_info().rss / 1e6:.0f} MB; file {len(b.getvalue()) / 1e6:.1f} MB")
