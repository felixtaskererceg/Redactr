"""SPIKE ONLY: inside the sandbox, how much of the user's desktop and registry can be reached?

Prints counts and yes/no only. It never prints, returns or stores any name, title, path or content it could see.
"""
import ctypes, ctypes.wintypes as wt
u, g, k = (ctypes.WinDLL(n, use_last_error=True) for n in ("user32", "gdi32", "kernel32")); P = ctypes.c_void_p
for f in (u.GetDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap, g.SelectObject, u.GetProcessWindowStation, u.OpenWindowStationW, u.OpenDesktopW, u.GetClipboardData): f.restype = P
def show(name, fn):
    try: print(f"  {name:<34} {fn()}")
    except BaseException as e: print(f"  {name:<34} blocked ({type(e).__name__} {getattr(e, 'winerror', '')})")
def reg(root, path):
    def go():
        import winreg
        h = winreg.OpenKey(getattr(winreg, root), path); s, v, _ = winreg.QueryInfoKey(h); return f"READABLE: {v} values, {s} subkeys"
    return go
B = r"Software\Microsoft\Windows\CurrentVersion\Explorer"
show("registry: recently opened files", reg("HKEY_CURRENT_USER", B + r"\RecentDocs")); show("registry: file dialog history", reg("HKEY_CURRENT_USER", B + r"\ComDlg32\OpenSavePidlMRU"))
show("registry: user's Software key", reg("HKEY_CURRENT_USER", "Software")); show("registry: list of user profiles", reg("HKEY_LOCAL_MACHINE", r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList"))
def windows():
    n = [0, 0]; b = ctypes.create_unicode_buffer(256)
    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def cb(h, _): n[0] += 1; n[1] += u.GetWindowTextW(h, b, 256) > 0; return True
    ok = u.EnumWindows(cb, 0); return f"listed {n[0]} windows, {n[1]} with a readable title" if n[0] else f"nothing listed (call returned {ok})"
def clip():
    if not u.OpenClipboard(None): return f"cannot open (error {ctypes.get_last_error()})"
    n = u.CountClipboardFormats(); got = any(u.GetClipboardData(f) for f in (13, 1, 2, 8)); u.CloseClipboard(); return f"opened; {n} formats counted; contents returned: {got}"
def screen():
    d = P(u.GetDC(None)); m = P(g.CreateCompatibleDC(d)); b = P(g.CreateCompatibleBitmap(d, 400, 300)); g.SelectObject(m, b); best = 0; ok = 0
    for x, y in ((0, 0), (600, 400), (1200, 700)):
        ok |= g.BitBlt(m, 0, 0, 400, 300, d, x, y, 0x00CC0020); buf = (ctypes.c_uint32 * 120000)(); hdr = (ctypes.c_uint32 * 10)(40, 400, 300, 1 | 32 << 16)
        best = max(best, len(set(buf)) if g.GetDIBits(m, b, 0, 300, buf, hdr, 0) else 0)
    return f"copy returned {ok}; most distinct colours in one patch: {best}"
def station():
    b = ctypes.create_unicode_buffer(128); n = wt.DWORD(); u.GetUserObjectInformationW(P(u.GetProcessWindowStation()), 2, b, 256, ctypes.byref(n)); return "the user's own (WinSta0)" if b.value == "WinSta0" else "a separate one" if b.value else "none"
def rejoin():
    h = u.OpenWindowStationW("WinSta0", False, 0x02000000)
    if not h: raise ctypes.WinError(ctypes.get_last_error())
    ok = u.SetProcessWindowStation(P(h)); d = u.OpenDesktopW("Default", 0, False, 0x02000000)
    if not d: return f"station opened ({ok}) but the desktop was refused (error {ctypes.get_last_error()})"
    return f"REJOINED the user's desktop ({u.SetThreadDesktop(P(d))}): {screen()}"
show("window station in use", station); show("window titles", windows); show("clipboard", clip); show("picture of the screen", screen); show("return to the user's desktop", rejoin)
