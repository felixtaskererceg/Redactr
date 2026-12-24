"""SPIKE ONLY: one throwaway container identity per worker, with the program folder readable by the built-in LPAC group."""
import ctypes, ctypes.wintypes as wt, json, os, secrets, socket, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.stdout.reconfigure(encoding="utf-8")
import sandbox_launch as L
u = L.uenv
u.CreateAppContainerProfile.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(ctypes.c_void_p)]; u.DeleteAppContainerProfile.argtypes = [wt.LPCWSTR]
def mk(n): sp = ctypes.c_void_p(); return u.CreateAppContainerProfile(n, n, "temporary feasibility probe", None, 0, ctypes.byref(sp)) & 0xffffffff
if sys.argv[1] == "--time":
    c, d = [], []
    for _ in range(12):
        n = "spike.tmp." + secrets.token_hex(6); t = time.perf_counter(); hr = mk(n); c.append(time.perf_counter() - t); t = time.perf_counter(); hr2 = u.DeleteAppContainerProfile(n) & 0xffffffff; d.append(time.perf_counter() - t); assert hr == hr2 == 0, (hex(hr), hex(hr2))
    print(f"create identity: median {sorted(c)[6]*1000:.0f} ms (max {max(c)*1000:.0f}); delete: median {sorted(d)[6]*1000:.0f} ms (max {max(d)*1000:.0f}); 12 created and 12 deleted")
    raise SystemExit
exe, canary, pdf, models = sys.argv[1:5]
L.NAME = "spike.tmp." + secrets.token_hex(6); assert mk(L.NAME) == 0
try:
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(5)
    env = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "NUMBER_OF_PROCESSORS") if k in os.environ}
    env |= {"ORT_DISABLE_TELEMETRY": "1", "PATH": os.path.join(env["SystemRoot"], "System32")}
    head = json.dumps(dict(site="C:/nonexistent", canary=canary, port=srv.getsockname()[1], models=models)).encode() + b"\n"
    code, killed, dt, out = L.launch([exe], "lpac+reg+hard", head + open(pdf, "rb").read(), env)
    t = out.decode("utf-8", "replace"); print(L.NAME, "exit", hex(code), f"{dt:.1f}s"); print("\n".join(x[:120] for x in t.splitlines() if any(k in x for k in ("token", "internet", "UDP", "another case", "render", "OCR"))))
finally: print("identity deleted:", hex(u.DeleteAppContainerProfile(L.NAME) & 0xffffffff))
