"""SPIKE ONLY: can the sandboxed reader handle very large PDFs through a read-only handle, without loading them into memory?

usage: handle_large.py <python.exe readable by the sandbox> <site-packages> <work folder> large|over4gb
Run `sandbox_launch.py --register` first and `--unregister` afterwards.
Builds synthetic files, runs the reader under LPAC with less memory than the file needs, then deletes the files.
"""
import ctypes, ctypes.wintypes as wt, json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.stdout.reconfigure(encoding="utf-8")
import cv2, numpy as np, sandbox_launch as L
py, site, work = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); work.mkdir(parents=True, exist_ok=True)
W, H = 2480, 3508

def page_jpeg(i, rng):
    im = np.clip(rng.normal(225, 16, (H // 2, W // 2)), 0, 255).astype(np.uint8); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_NEAREST)
    y = (i % 20) * 150 + 60; im[y - 6:y + 26, 80:420] = 0
    return cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 70])[1].tobytes()

def build(path, pages, hole=0):
    """Stream a plain image-only PDF to disk. `hole` leaves an unused gap (a sparse file), to push later pages past 4 GB."""
    rng = np.random.default_rng(1); jp = [page_jpeg(i, rng) for i in range(20)]; off = {}
    with open(path, "wb") as f:
        if hole:
            k = ctypes.WinDLL("kernel32"); import msvcrt; n = wt.DWORD()
            k.DeviceIoControl(wt.HANDLE(msvcrt.get_osfhandle(f.fileno())), 0x900C4, None, 0, None, 0, ctypes.byref(n), None)
        f.write(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
        def obj(num, head, data=None):
            off[num] = f.tell(); f.write(b"%d 0 obj\n" % num + head)
            if data is not None: f.write(b"\nstream\n" + data + b"\nendstream")
            f.write(b"\nendobj\n")
        kids = b" ".join(b"%d 0 R" % (3 + 3 * i) for i in range(pages))
        obj(1, b"<</Type/Catalog/Pages 2 0 R>>"); obj(2, b"<</Type/Pages/Count %d/Kids[%s]>>" % (pages, kids))
        for i in range(pages):
            if hole and i == pages // 2: f.seek(hole, 1)
            a = 3 + 3 * i; j = jp[i % 20]; c = b"q 595.2 0 0 841.92 0 0 cm /I Do Q"
            obj(a, b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595.2 841.92]/Resources<</XObject<</I %d 0 R>>>>/Contents %d 0 R>>" % (a + 1, a + 2))
            obj(a + 1, b"<</Type/XObject/Subtype/Image/Width %d/Height %d/BitsPerComponent 8/ColorSpace/DeviceGray/Filter/DCTDecode/Length %d>>" % (W, H, len(j)), j)
            obj(a + 2, b"<</Length %d>>" % len(c), c)
        x = f.tell(); n = max(off) + 1; f.write(b"xref\n0 %d\n0000000000 65535 f \n" % n + b"".join(b"%010d 00000 n \n" % off[i] for i in range(1, n)))
        f.write(b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (n, x))
    return path.stat().st_size

k32 = L.k32; k32.CreateFileW.restype = wt.HANDLE; k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.HANDLE]
env = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "NUMBER_OF_PROCESSORS") if k in os.environ} | {"PYTHONUTF8": "1"}
env["PATH"] = os.path.join(env["SystemRoot"], "System32")
CASES = {"large": (650, 0, 600), "over4gb": (40, 4_400_000_000, 600)}  # pages, unused gap, memory limit in MB
probe = (pathlib.Path(__file__).parent / "worker/probe_handle.py").read_text(encoding="utf-8")  # passed as text: the sandbox cannot read this folder
for name in sys.argv[4:]:
    pages, hole, mem = CASES[name]
    p = work / f"{name}.pdf"; t = time.perf_counter(); size = build(p, pages, hole); print(f"{name}: built {size / 1e9:.2f} GB in {time.perf_counter() - t:.0f} s; memory limit for the reader {mem} MB")
    sa = L.SA(ctypes.sizeof(L.SA), None, True); h = k32.CreateFileW(str(p), 0x80000000, 1, ctypes.byref(sa), 3, 0, None)      # read only, others may read but not write
    try: open(p, "r+b").close(); print("  original could be changed while open     YES")
    except PermissionError: print("  original could be changed while open     no")
    head = json.dumps(dict(site=site, handle=h, path=str(p), pages=[0, 1, pages // 2, -2, -1])).encode() + b"\n"
    code, killed, dt, out = L.launch([py, "-I", "-S", "-X", "utf8", "-c", probe], "lpac+reg+hard", head, env, timeout=90, mem_mb=mem, extra=(h,))
    print(out.decode("utf-8", "replace").rstrip()); print(f"  reader finished: exit {code:#x}, killed {killed}, {dt:.1f} s\n"); k32.CloseHandle(h); p.unlink()
