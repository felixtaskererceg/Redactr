"""Read the character set actually embedded in each OCR model and report macron coverage."""
import sys, struct, pathlib, onnxruntime as ort
models, tess = map(pathlib.Path, sys.argv[1:3])
MAC = "āēīōūĀĒĪŌŪ"
OTHER = {"left/okina ʻ": "ʻ", "right quote ’": "’", "é": "é", "ñ": "ñ", "tick ✓": "✓", "checkbox ☐": "☐", "§": "§", "€": "€", "½": "½"}
def report(name, chars):
    have = "".join(c for c in MAC if c in chars); miss = "".join(c for c in MAC if c not in chars)
    print(f"{name:40s} n={len(chars):6d} macrons {len(have)}/10  missing=[{miss}]  " + " ".join(f"{k}:{'Y' if v in chars else '-'}" for k, v in OTHER.items()))
for p in sorted(models.glob("*rec*.onnx")):
    s = ort.InferenceSession(str(p), providers=["CPUExecutionProvider"])
    meta = s.get_modelmeta().custom_metadata_map
    key = "character" if "character" in meta else ("dict" if "dict" in meta else None)
    if key is None: print(p.name, "no embedded dict; metadata keys:", list(meta)); continue
    report(p.stem, set(meta[key].split("\n")))
bundled = pathlib.Path(ort.__file__).parents[1] / "rapidocr/models/PP-OCRv6_rec_small.onnx"
if bundled.exists():
    import hashlib
    same = hashlib.sha256(bundled.read_bytes()).hexdigest() == hashlib.sha256((models/"multi_PP-OCRv6_rec_small.onnx").read_bytes()).hexdigest()
    print("wheel-bundled v6 small rec identical to downloaded one:", same)
for p in sorted(tess.glob("*.traineddata")):
    b = p.read_bytes(); n = struct.unpack_from("<i", b, 0)[0]; off = struct.unpack_from(f"<{n}q", b, 4)
    if len(off) <= 21 or off[21] < 0: print(f"{p.stem:40s} no LSTM unicharset (legacy/OSD)"); continue
    end = min([o for o in off if o > off[21]] + [len(b)])
    lines = b[off[21]:end].decode("utf-8", "replace").splitlines()
    report("tesseract:" + p.stem, {l.split(" ")[0] for l in lines[1:] if l})
