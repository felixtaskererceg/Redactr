"""Explicit one-off model download for spikes, with SHA256 check against RapidOCR's published manifest."""
import sys, hashlib, concurrent.futures as cf, urllib.request, pathlib, yaml
pkg, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
m = yaml.safe_load((pkg / "default_models.yaml").read_text(encoding="utf-8"))["onnxruntime"]
want = {
 "PP-OCRv6": {"det": ["multi_PP-OCRv6_det_tiny","multi_PP-OCRv6_det_small","multi_PP-OCRv6_det_medium"],
              "rec": ["multi_PP-OCRv6_rec_tiny","multi_PP-OCRv6_rec_small","multi_PP-OCRv6_rec_medium"]},
 "PP-OCRv5": {"det": ["ch_PP-OCRv5_det_mobile","ch_PP-OCRv5_det_server"],
              "rec": ["latin_PP-OCRv5_rec_mobile","en_PP-OCRv5_rec_mobile","ch_PP-OCRv5_rec_server"],
              "cls": ["ch_PP-LCNet_x1_0_textline_ori_cls_server"]},
}
jobs = []
for gen, kinds in want.items():
    for kind, names in kinds.items():
        for n in names:
            e = m[gen][kind][n]; jobs.append((n, e))
def go(job):
    n, e = job; url = e.get("model_dir") or e.get("url"); sha = (e.get("SHA256") or e.get("sha256") or "").lower()
    p = out / (n + ".onnx")
    if not p.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"generic-client"}), timeout=60) as r: p.write_bytes(r.read())
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    return n, p.stat().st_size/1e6, h == sha, h, url
with cf.ThreadPoolExecutor(6) as ex:
    for n, mb, ok, h, url in ex.map(go, jobs): print(f"{n:45s} {mb:7.1f} MB sha256_ok={ok} {h[:16]} {url.split('/')[2]}")
