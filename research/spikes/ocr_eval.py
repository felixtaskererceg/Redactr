"""SPIKE ONLY: score OCR engines on the synthetic corpus.

usage: ocr_eval.py <corpus> <models> <tessdata> <out.json> <engine> <threads> [variants,comma] [pages,comma]
Primary measure is protected-mention recall, located by geometry, not page-level accuracy.
"""
import json
import os
import pathlib
import re
import sys
import time
import unicodedata

import cv2
import numpy as np
import psutil
from rapidfuzz import fuzz

corpus, models, tess, out, engine = map(str, sys.argv[1:6])
threads = int(sys.argv[6])
variants = (sys.argv[7] if len(sys.argv) > 7 else "clean300,scan300,poor200,photocopy,rot90").split(",")
corpus, models = pathlib.Path(corpus), pathlib.Path(models)
gt = json.loads((corpus / "gt.json").read_text(encoding="utf-8"))
pages = [int(x) for x in sys.argv[8].split(",")] if len(sys.argv) > 8 else range(len(gt))
MAC = set("āēīōūĀĒĪŌŪ")


def strip(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    return re.sub(r"[^a-z0-9]+", "", s)


def make_rapid(det, rec, max_side=2000, limit=None, keys=None):
    from rapidocr import RapidOCR
    p = {"Det.model_path": str(models / det), "Rec.model_path": str(models / rec),
         "EngineConfig.onnxruntime.intra_op_num_threads": threads, "EngineConfig.onnxruntime.inter_op_num_threads": 1,
         "Global.log_level": "error", "Global.max_side_len": max_side, "Global.text_score": 0.0}
    if keys:
        p["Rec.rec_keys_path"] = keys
    if limit:
        p.update({"Det.limit_side_len": limit[0], "Det.limit_type": limit[1]})
    o = RapidOCR(params=p)

    def run(img):
        r = o(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR))
        if r.boxes is None:
            return []
        return [(t, np.float32(b), float(s)) for t, b, s in zip(r.txts, r.boxes, r.scores)]
    return run


def make_tess(lang, psm="AUTO"):
    import os
    os.environ["OMP_THREAD_LIMIT"] = str(threads)
    import tesserocr
    from PIL import Image
    api = tesserocr.PyTessBaseAPI(path=tess, lang=lang, psm=getattr(tesserocr.PSM, psm))

    def run(img):
        api.SetImage(Image.fromarray(img))
        api.SetSourceResolution(300 if img.shape[0] > 2800 else 200)
        api.Recognize()
        res, it = [], api.GetIterator()
        lvl = tesserocr.RIL.WORD
        if it is None:
            return []
        for w in tesserocr.iterate_level(it, lvl):
            try:
                t, b = w.GetUTF8Text(lvl), w.BoundingBox(lvl)
            except RuntimeError:
                continue
            if t and b and t.strip():
                x0, y0, x1, y1 = b
                res.append((t, np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), w.Confidence(lvl) / 100))
        return res
    return run


def make_win():
    import asyncio
    from winrt.windows.globalization import Language
    from winrt.windows.graphics.imaging import BitmapAlphaMode, BitmapPixelFormat, SoftwareBitmap
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter
    eng = OcrEngine.try_create_from_language(Language("en-GB"))

    async def rec(img):
        bgra = cv2.cvtColor(img, cv2.COLOR_GRAY2BGRA)
        w = DataWriter()
        w.write_bytes(bgra.tobytes())
        bmp = SoftwareBitmap.create_copy_with_alpha_from_buffer(
            w.detach_buffer(), BitmapPixelFormat.BGRA8, img.shape[1], img.shape[0], BitmapAlphaMode.IGNORE)
        return await eng.recognize_async(bmp)

    def run(img):
        r = asyncio.run(rec(img))
        res = []
        for ln in r.lines:
            for w in ln.words:
                b = w.bounding_rect
                res.append((w.text, np.float32([[b.x, b.y], [b.x + b.width, b.y], [b.x + b.width, b.y + b.height], [b.x, b.y + b.height]]), None))
        return res
    return run


ENG = {
    "v6_tiny": lambda: make_rapid("multi_PP-OCRv6_det_tiny.onnx", "multi_PP-OCRv6_rec_tiny.onnx"),
    "v6_small": lambda: make_rapid("multi_PP-OCRv6_det_small.onnx", "multi_PP-OCRv6_rec_small.onnx"),
    "v6_medium": lambda: make_rapid("multi_PP-OCRv6_det_medium.onnx", "multi_PP-OCRv6_rec_medium.onnx"),
    "v6_smalldet_medrec": lambda: make_rapid("multi_PP-OCRv6_det_small.onnx", "multi_PP-OCRv6_rec_medium.onnx"),
    "v5_latin": lambda: make_rapid("ch_PP-OCRv5_det_mobile.onnx", "latin_PP-OCRv5_rec_mobile.onnx"),
    "v5_en": lambda: make_rapid("ch_PP-OCRv5_det_mobile.onnx", "en_PP-OCRv5_rec_mobile.onnx"),
    "v5_server": lambda: make_rapid("ch_PP-OCRv5_det_server.onnx", "ch_PP-OCRv5_rec_server.onnx"),
    "tess_eng": lambda: make_tess("eng_best"),
    "tess_eng_mri": lambda: make_tess("eng_best+mri_best"),
    "tess_fast": lambda: make_tess("eng_fast+mri_fast"),
    "tess_latin": lambda: make_tess("Latin_best"),
    "windows": make_win,
}


# Folder holding Baidu's current PP-OCRv5 Latin model as inference.onnx and its character list as keys.txt
LATIN = pathlib.Path(os.environ.get("LATIN_DIR", "latin"))
LAT, KEYS = str(LATIN / "inference.onnx"), str(LATIN / "keys.txt")

def norm(img):
    """Flatten uneven background, then stretch contrast. Same recipe for every engine; chosen before looking at scores."""
    bg = cv2.medianBlur(cv2.dilate(img, np.ones((15, 15), np.uint8)), 31)
    return cv2.normalize(255 - cv2.absdiff(img, bg), None, 0, 255, cv2.NORM_MINMAX)

def pre(mk):
    def make():
        f = mk()
        return lambda img: f(norm(img))
    return make

ENG["latin_off_v5det"] = lambda: make_rapid("ch_PP-OCRv5_det_mobile.onnx", LAT, keys=KEYS)
ENG["latin_off_v6tinydet"] = lambda: make_rapid("multi_PP-OCRv6_det_tiny.onnx", LAT, keys=KEYS)
ENG["tinydet_smallrec"] = lambda: make_rapid("multi_PP-OCRv6_det_tiny.onnx", "multi_PP-OCRv6_rec_small.onnx")
ENG["tess_eng_mri_norm"] = pre(ENG["tess_eng_mri"])
ENG["v6_small_norm"] = pre(ENG["v6_small"])
ENG["tinydet_smallrec_norm"] = pre(ENG["tinydet_smallrec"])


def mentions(words):
    """Group consecutive entity words with the same id; a line break splits into separate boxes but one mention."""
    res, cur = [], None
    for w in words:
        if w["e"] and cur and cur["e"] == w["e"] and not cur["closed"]:
            cur["words"].append(w)
        elif w["e"]:
            cur = {"e": w["e"], "words": [w], "closed": False}
            res.append(cur)
        elif cur:
            cur["closed"] = True
    return res


def to_px(box, M, k=300 / 72):
    x0, y0, x1, y1 = [v * k for v in box]
    pts = np.float32([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]])
    return (pts @ np.float32(M).T)


t0 = time.perf_counter()
run = ENG[engine]()
load_s = time.perf_counter() - t0
rows, agg = [], {}
proc = psutil.Process()
peak = 0
for v in variants:
    A = agg.setdefault(v, dict(pages=0, sec=0.0, words=0, words_ok=0, ment=0, exact=0, fuzzy=0, undetected=0, partial=0, mac=0, mac_ok=0, misses=[]))
    for i in pages:
        img = cv2.imdecode(np.fromfile(str(corpus / f"{i}_{v}.png"), np.uint8), 0)
        t = time.perf_counter()
        res = run(img)
        A["sec"] += time.perf_counter() - t
        A["pages"] += 1
        peak = max(peak, proc.memory_info().peak_wset if hasattr(proc.memory_info(), "peak_wset") else proc.memory_info().rss)
        H, W = img.shape
        idx = np.zeros((H // 2 + 1, W // 2 + 1), np.int32)
        for n, (_, q, _) in enumerate(res, 1):
            cv2.fillPoly(idx, [np.int32(q / 2)], n)
        bag = {}
        for t_, _, _ in res:
            for tok in t_.split():
                bag[strip(tok)] = bag.get(strip(tok), 0) + 1
        alltxt = "".join(strip(t_) for t_, _, _ in res)
        full, cur = [], ""
        for w in gt[i]["words"]:
            cur += w["t"]
            if w.get("space_after"):
                full.append(cur)
                cur = ""
        for tok in full:
            s = strip(tok)
            if not s:
                continue
            A["words"] += 1
            if bag.get(s, 0) > 0:
                bag[s] -= 1
                A["words_ok"] += 1
            elif len(s) >= 5 and s in alltxt:
                A["words_ok"] += 1
        M = gt[i]["affine"][v]
        for m in mentions(gt[i]["words"]):
            want = "".join(strip(w["t"]) for w in m["words"])
            hit, area, cov = [], 0, 0
            for w in m["words"]:
                q = to_px(w["box"], M) / 2
                mask = np.zeros_like(idx, np.uint8)
                cv2.fillPoly(mask, [np.int32(q)], 1)
                ids = idx[mask == 1]
                area += ids.size
                cov += int((ids > 0).sum())
                for n in np.unique(ids):
                    if n > 0 and (n - 1) not in hit and (ids == n).sum() > 0.08 * max(1, ids.size):
                        hit.append(int(n - 1))
            got_raw = " ".join(res[n][0] for n in hit)  # hits were collected in ground-truth word order
            got = strip(got_raw)
            A["ment"] += 1
            c = cov / max(1, area)
            ex = want in got
            fz = ex or (fuzz.partial_ratio(want, got) >= 84 if len(want) >= 4 and len(got) >= len(want) * 0.7 else False)
            A["exact"] += ex
            A["fuzzy"] += fz
            A["undetected"] += c < 0.5
            A["partial"] += c < 0.90
            raw = "".join(w["t"] for w in m["words"])
            ml = [ch for ch in raw if ch in MAC]
            A["mac"] += len(ml)
            pool = list(unicodedata.normalize("NFC", got_raw))
            for ch in ml:
                if ch in pool:
                    pool.remove(ch)
                    A["mac_ok"] += 1
            if not ex:
                confs = [res[n][2] for n in hit if res[n][2] is not None]
                A["misses"].append(dict(page=i, want=" ".join(w["t"] for w in m["words"]), got=got_raw[:90], cov=round(c, 2), fuzzy=bool(fz), conf=round(min(confs), 3) if confs else None))
pathlib.Path(out).write_text(json.dumps(dict(engine=engine, threads=threads, load_s=load_s, peak_mb=peak / 1e6, variants=agg), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{engine} done load={load_s:.1f}s peak={peak / 1e6:.0f}MB")
