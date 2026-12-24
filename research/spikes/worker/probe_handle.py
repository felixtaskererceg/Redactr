"""SPIKE ONLY: inside the sandbox, read a PDF only through an inherited read-only handle, and report time and memory."""
import ctypes, json, msvcrt, os, sys, time
cfg = json.loads(sys.stdin.buffer.readline()); sys.path.insert(0, cfg["site"])
import pypdfium2 as pdfium

class PMC(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in ("peak_ws", "ws", "a", "b", "c", "d", "commit", "peak_commit")]
def peak():
    k = ctypes.WinDLL("kernel32"); m = PMC(); m.cb = ctypes.sizeof(m)
    k.GetCurrentProcess.restype = ctypes.c_void_p; k.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
    return m.peak_ws / 1e6 if k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(m), ctypes.sizeof(m)) else -1
def attempt(name, fn):
    try: print(f"  {name:<38} {fn()}")
    except BaseException as e: print(f"  {name:<38} refused ({type(e).__name__}: {str(e)[:90]})")

fd = msvcrt.open_osfhandle(cfg["handle"], os.O_RDONLY | os.O_BINARY); f = os.fdopen(fd, "rb", buffering=0)
size = f.seek(0, 2); f.seek(0)
attempt("open the same file by its path", lambda: open(cfg["path"], "rb").read(8))
attempt("write through the handle", lambda: os.write(fd, b"x"))
def work():
    t = time.perf_counter(); d = pdfium.PdfDocument(f); n = len(d); opened = time.perf_counter() - t; marks = []
    for i in [x if x >= 0 else n + x for x in cfg["pages"]]:
        t = time.perf_counter(); im = d[i].render(scale=300 / 72, grayscale=True).to_numpy().squeeze(); y = int((i % 20) * 150 + 60)
        ok = im[y:y + 20, 100:400].max() < 60 and im[y + 60:y + 80, 100:400].mean() > 150      # each page carries its own black bar at a known place
        marks.append(f"p{i + 1} {'right page' if ok else 'WRONG CONTENT'} {1000 * (time.perf_counter() - t):.0f} ms")
    return f"{size / 1e9:.2f} GB, {n} pages, opened in {opened * 1000:.0f} ms; " + ", ".join(marks)
attempt("read and draw through the handle", work)
print(f"  peak memory in use                     {peak():.0f} MB")
