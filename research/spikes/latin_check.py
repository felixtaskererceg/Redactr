"""Compare the character list inside RapidOCR's converted Latin v5 model with Baidu's official inference.yml."""
import sys, pathlib, unicodedata, yaml, onnxruntime as ort
yml, onnx = sys.argv[1:3]
MAC = "āēīōūĀĒĪŌŪ"
off = yaml.safe_load(pathlib.Path(yml).read_text(encoding="utf-8"))["PostProcess"]["character_dict"]
off = [str(c) for c in off]
s = ort.InferenceSession(onnx, providers=["CPUExecutionProvider"])
meta = s.get_modelmeta().custom_metadata_map
print("metadata keys:", list(meta))
key = "character" if "character" in meta else "dict"
raw = meta[key]; emb = raw.split("\n")
print("official n=%d  embedded split-n=%d  embedded splitlines=%d  model output classes=%s" % (len(off), len(emb), len(raw.splitlines()), s.get_outputs()[0].shape))
for name, L in (("official", off), ("embedded", emb)):
    print(name, {c: (L.index(c) if c in L else None) for c in MAC})
a, b = set(off), set(emb)
print("in official only:", len(a - b), "".join(sorted(a - b))[:120]); print("in embedded only:", len(b - a), repr("".join(sorted(b - a))[:120]))
diff = [i for i in range(min(len(off), len(emb))) if off[i] != emb[i]]
print("first index where the lists differ:", diff[:10], [(off[i], emb[i]) for i in diff[:10]])
nfc = lambda L: sum(unicodedata.normalize("NFC", c) != c for c in L)
print("entries not in NFC form: official", nfc(off), "embedded", nfc(emb))
print("decomposed macron present (combining U+0304): official", any("\u0304" in c for c in off), "embedded", any("\u0304" in c for c in emb))
