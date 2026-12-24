"""SPIKE ONLY: can the reader's sandbox be tightened so that it cannot see the user's registry, screen or clipboard, and still work?

Adds two Windows features to the LPAC sandbox: a separate desktop that nobody sees, and a restricted token in which
the user's own identity can only refuse access, never grant it.
usage: strict_worker.py <python.exe> <site-packages> <pdf> <models> [desktop] [work]
Both folders need read permission for the sandbox identity and for the built-in Users group.
"""
import ctypes, ctypes.wintypes as wt, json, os, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.stdout.reconfigure(encoding="utf-8")
import sandbox_launch as L
u, a, k, P = ctypes.WinDLL("user32", use_last_error=True), L.adv, L.k32, ctypes.c_void_p
class SAA(ctypes.Structure): _fields_ = [("sid", P), ("attr", wt.DWORD)]
a.OpenProcessToken.argtypes = [wt.HANDLE, wt.DWORD, P]; k.GetCurrentProcess.restype = wt.HANDLE; a.GetTokenInformation.argtypes = [wt.HANDLE, ctypes.c_int, P, wt.DWORD, P]; k.LocalFree.argtypes = [P]
a.CreateRestrictedToken.argtypes = [wt.HANDLE, wt.DWORD, wt.DWORD, P, wt.DWORD, P, wt.DWORD, P, P]; a.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [wt.LPCWSTR, wt.DWORD, P, P]
u.CreateWindowStationW.restype = u.CreateDesktopW.restype = u.GetProcessWindowStation.restype = P; u.CreateWindowStationW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, P]; u.SetProcessWindowStation.argtypes = [P]
u.CreateDesktopW.argtypes = [wt.LPCWSTR, P, P, wt.DWORD, wt.DWORD, P]; u.GetUserObjectInformationW.argtypes = [P, ctypes.c_int, P, wt.DWORD, P]
def text(sid): s = wt.LPWSTR(); L.chk(a.ConvertSidToStringSidW(sid, ctypes.byref(s)), "sid"); return s.value
def info(tok, cls): n = wt.DWORD(); a.GetTokenInformation(tok, cls, None, 0, ctypes.byref(n)); b = ctypes.create_string_buffer(n.value); L.chk(a.GetTokenInformation(tok, cls, b, n, ctypes.byref(n)), "token"); return b
me = wt.HANDLE(); L.chk(a.OpenProcessToken(k.GetCurrentProcess(), 0xF01FF, ctypes.byref(me)), "open token"); ub = info(me, 1); user = SAA.from_buffer(ub)
gb = info(me, 2); n = wt.DWORD.from_buffer(gb).value; groups = [SAA.from_buffer(gb, 8 + 16 * i) for i in range(n)]; logon = next(x for x in groups if x.attr & 0xC0000000 == 0xC0000000)
def sddl(text_): sd = P(); L.chk(a.ConvertStringSecurityDescriptorToSecurityDescriptorW(text_, 1, ctypes.byref(sd), None), "sddl"); return sd
def deny_user(session_too=False):
    """A copy of our own token in which the user's identity can only be used to refuse access. Objects it creates stay open to this logon session."""
    d = (SAA * 2)(SAA(user.sid, 0), SAA(logon.sid, 0)); t = wt.HANDLE(); L.chk(a.CreateRestrictedToken(me, 1, 2 if session_too else 1, d, 0, None, 0, None, ctypes.byref(t)), "restrict")
    pr, acl, df = wt.BOOL(), P(), wt.BOOL(); a.GetSecurityDescriptorDacl.argtypes = [P, P, P, P]; a.SetTokenInformation.argtypes = [wt.HANDLE, ctypes.c_int, P, wt.DWORD]
    sd = sddl(f"D:(A;;GA;;;SY)(A;;GA;;;{text(logon.sid)})(A;;GA;;;{L.app_sid()[1]})"); L.chk(a.GetSecurityDescriptorDacl(sd, ctypes.byref(pr), ctypes.byref(acl), ctypes.byref(df)), "dacl"); L.chk(a.SetTokenInformation(t, 6, ctypes.byref(acl), 1024), "default dacl"); return t
def hidden_desktop():
    """A window station and desktop of our own, which only this user and the sandbox identity may open."""
    sd = sddl(f"D:(A;;GA;;;{text(user.sid)})(A;;GA;;;{text(logon.sid)})(A;;GA;;;{L.app_sid()[1]})S:(ML;;NW;;;LW)"); sa = L.SA(ctypes.sizeof(L.SA), sd, False)
    old = u.GetProcessWindowStation(); ws = L.chk(u.CreateWindowStationW(None, 0, 0x37F, ctypes.byref(sa)), "station"); L.chk(u.SetProcessWindowStation(ws), "switch")
    try: L.chk(u.CreateDesktopW("worker", None, None, 0, 0x1FF, ctypes.byref(sa)), "desktop")
    finally: u.SetProcessWindowStation(old)
    b = ctypes.create_unicode_buffer(256); m = wt.DWORD(); L.chk(u.GetUserObjectInformationW(ws, 2, b, 512, ctypes.byref(m)), "name"); return b.value + "\\worker"
py, site, pdf, models = sys.argv[1:5]; what = sys.argv[5:] or ["desktop", "work"]; W = pathlib.Path(__file__).parent / "worker"
env = {x: os.environ[x] for x in ("SystemRoot", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "NUMBER_OF_PROCESSORS") if x in os.environ} | {"PYTHONUTF8": "1", "ORT_DISABLE_TELEMETRY": "1"}; env["PATH"] = os.path.join(env["SystemRoot"], "System32")
desk, tok = hidden_desktop(), deny_user(); M = "lpac+reg+hard"
RUNS = {"LPAC as first tested": {}, "plus separate desktop": dict(desk=desk), "plus restricted token": dict(token=tok), "plus both": dict(desk=desk, token=tok), "both, logon session refused too": dict(desk=desk, token=deny_user(True))}
def go(code, stdin, **kw): c, killed, dt, out = L.launch([py, "-I", "-S", "-X", "utf8", "-c", code], kw.pop("mode", M), stdin, env, timeout=60, **kw); return f"exit {c:#x}, {dt:.1f} s\n{out.decode('utf-8', 'replace').rstrip()[-3500:]}"
if "desktop" in what:
    code = (W / "probe_desktop.py").read_text(encoding="utf-8")
    with ThreadPoolExecutor(5) as ex:
        for name, r in [(n, ex.submit(go, code, b"", **kw)) for n, kw in RUNS.items()] + [("both, without registryRead", ex.submit(go, code, b"", desk=desk, token=tok, mode="lpac+hard"))]: print(f"{name}: {r.result()}\n")
if "work" in what:      # the same attempts as FEASIBILITY.md section 7, including drawing a PDF and running OCR
    canary = pathlib.Path(models).parent / "canary.txt"; canary.write_text("belongs to another case"); head = json.dumps(dict(site=site, canary=str(canary), port=9, models=models)).encode() + b"\n"
    print("both, doing the reader's real work:", go((W / "probe.py").read_text(encoding="utf-8"), head + open(pdf, "rb").read(), desk=desk, token=tok)); canary.unlink()
