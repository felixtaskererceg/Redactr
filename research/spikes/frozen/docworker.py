import cv2, numpy, onnxruntime, pypdfium2, rapidocr, shapely, pyclipper  # noqa
"""SPIKE ONLY: runs inside the confined worker and reports what it can and cannot do."""
import json
import os
import sys

raw = sys.stdin.buffer.read()
nl = raw.index(b"\n")
cfg, pdf = json.loads(raw[:nl]), raw[nl + 1:]
sys.path.insert(0, cfg["site"])
R = {}


def attempt(name, fn):
    try:
        R[name] = f"ALLOWED {fn()}"
    except BaseException as e:  # noqa: BLE001 - a probe wants every failure
        R[name] = f"blocked ({type(e).__name__}: {str(e)[:70]})"


def tcp(host, port):
    import socket
    s = socket.create_connection((host, port), 4)
    s.close()
    return ""


def write(path):
    with open(path, "w") as f:
        f.write("x")
    os.remove(path)
    return ""


def spawn():
    import subprocess
    return subprocess.run([os.path.join(os.environ["SystemRoot"], "System32", "whoami.exe")], capture_output=True, timeout=10).returncode


def clip():
    import ctypes
    if not ctypes.windll.user32.OpenClipboard(None):
        raise OSError("OpenClipboard refused")
    ctypes.windll.user32.CloseClipboard()
    return ""


def dns():
    import socket
    socket.getaddrinfo("example.com", 443)
    return ""


def mem():
    b = bytearray(3 << 30)
    return len(b)


def render():
    import pypdfium2 as pdfium
    d = pdfium.PdfDocument(pdf)
    im = d[0].render(scale=200 / 72, grayscale=True).to_numpy()
    return f"pages={len(d)} raster={im.shape}"


def ocr():
    import time
    import numpy as np
    import pypdfium2 as pdfium
    import onnxruntime as ort
    from rapidocr import RapidOCR
    m = cfg["models"]
    t = time.perf_counter()
    o = RapidOCR(params={"Det.model_path": m + "/multi_PP-OCRv6_det_small.onnx", "Rec.model_path": m + "/multi_PP-OCRv6_rec_small.onnx", "Global.log_level": "error"})
    im = pdfium.PdfDocument(pdf)[0].render(scale=200 / 72).to_numpy()
    r = o(np.ascontiguousarray(im))
    return f"ort={ort.__version__} lines={len(r.txts)} first={r.txts[1]!r} t={time.perf_counter() - t:.1f}s"


def token():
    import ctypes
    import ctypes.wintypes as wt
    k, ad = ctypes.WinDLL("kernel32"), ctypes.WinDLL("advapi32")
    k.GetCurrentProcess.restype = wt.HANDLE
    ad.OpenProcessToken.argtypes = [wt.HANDLE, wt.DWORD, ctypes.POINTER(wt.HANDLE)]
    ad.GetTokenInformation.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD)]
    h, v, n = wt.HANDLE(), wt.DWORD(), wt.DWORD()
    ad.OpenProcessToken(k.GetCurrentProcess(), 8, ctypes.byref(h))
    ad.GetTokenInformation(h, 29, ctypes.byref(v), 4, ctypes.byref(n))
    return f"isAppContainer={v.value} python={sys.version.split()[0]}"


def udp():
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("1.1.1.1", 53))
    s.send(b"x")
    return ""


def tmpd():
    import tempfile
    d = tempfile.mkdtemp()
    write(os.path.join(d, "x"))
    return ""


attempt("token", token)
attempt("net: UDP send", udp)
attempt("net: UNC path", lambda: os.listdir(r"\\127.0.0.1\C$"))
attempt("fs: open NUL device", lambda: open("NUL", "rb").close() or "")
attempt("fs: python tempfile.mkdtemp", tmpd)
attempt("net: internet TCP by IP", lambda: tcp("1.1.1.1", 443))
attempt("net: DNS lookup", dns)
attempt("net: loopback TCP", lambda: tcp("127.0.0.1", cfg["port"]))
attempt("fs: read another case file", lambda: open(cfg["canary"]).read()[:20])
attempt("fs: list user profile", lambda: f"{len(os.listdir(os.environ['USERPROFILE']))} entries")
attempt("fs: write to TEMP", lambda: write(os.path.join(os.environ["TEMP"], "spike_probe.tmp")))
attempt("fs: write next to canary", lambda: write(cfg["canary"] + ".tmp"))
attempt("proc: start a program", spawn)
attempt("ui: open clipboard", clip)
attempt("mem: allocate 3 GB", mem)
attempt("job: render PDF from pipe", render)
attempt("job: OCR in worker", ocr)
w = max(map(len, R))
print("\n".join(f"  {k:<{w}}  {v}" for k, v in R.items()), flush=True)
