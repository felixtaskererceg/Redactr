"""SPIKE ONLY: disk space and time to keep the exact reviewed page picture, compressed without loss and encrypted."""
import concurrent.futures as cf, os, pathlib, sys, time, zlib
import cv2, numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
corpus = pathlib.Path(sys.argv[1]); K = AESGCM(AESGCM.generate_key(256))
def grey16(a): return (np.round(a / 17.0).astype(np.uint8) * 17)
def png(a, lvl): return cv2.imencode(".png", a, [cv2.IMWRITE_PNG_COMPRESSION, lvl])[1].tobytes()
def pack4(a):
    b = (a // 17).astype(np.uint8); b = b if b.shape[1] % 2 == 0 else np.pad(b, ((0, 0), (0, 1))); return ((b[:, ::2] << 4) | b[:, 1::2])
def webp(a): return cv2.imencode(".webp", cv2.cvtColor(a, cv2.COLOR_GRAY2BGR), [cv2.IMWRITE_WEBP_QUALITY, 101])[1].tobytes()
METHODS = {"PNG, 256 greys": lambda a: png(a, 3), "16 greys, packed + zlib": lambda a: zlib.compress(pack4(grey16(a)).tobytes(), 6), "WebP lossless, 256 greys": webp}
def one(job):
    v, i, m = job; a = cv2.imdecode(np.fromfile(str(corpus / f"{i}_{v}.png"), np.uint8), 0); t = time.perf_counter(); b = METHODS[m](a); n = os.urandom(12); c = K.encrypt(n, b, b"page"); s = time.perf_counter() - t
    t = time.perf_counter(); K.decrypt(n, c, b"page"); return v, m, len(c), s, a.shape
if __name__ == "__main__":
    jobs = [(v, i, m) for v in ("clean300", "scan300", "poor200", "photocopy") for i in range(3) for m in METHODS]
    with cf.ThreadPoolExecutor(3) as ex: res = list(ex.map(one, jobs))
    print(f"{'page':<11}{'size in pixels':<16}" + "".join(f"{m:>28}" for m in METHODS))
    for v in ("clean300", "scan300", "poor200", "photocopy"):
        row = [r for r in res if r[0] == v]; cells = []
        for m in METHODS:
            x = [r for r in row if r[1] == m]; kb = np.mean([r[2] for r in x]) / 1024; cells.append(f"{kb:7.0f} KB {np.mean([r[3] for r in x]) * 1000:5.0f} ms {kb * 20000 / 1048576:4.0f} GB")
        print(f"{v:<11}{str(row[0][4]):<16}" + "".join(f"{c:>28}" for c in cells))
    print("last figure in each cell: 20,000 such pages")
