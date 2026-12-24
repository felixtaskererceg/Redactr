"""SPIKE ONLY: launch a probe worker under increasing confinement and compare what it can reach.

Defensive test on our own processes. Uses a derived AppContainer SID (no profile is registered on the machine).
usage: sandbox_launch.py <base_python.exe> <site_packages> <probe.py> <canary_file> <pdf> <models_dir> <mode>
"""
import ctypes
import ctypes.wintypes as wt
import json
import msvcrt
import os
import socket
import subprocess
import sys
import threading
import time

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
adv = ctypes.WinDLL("advapi32", use_last_error=True)
uenv = ctypes.WinDLL("userenv", use_last_error=True)
NAME = "spike.docworker.probe"


class SECCAP(ctypes.Structure):
    _fields_ = [("sid", ctypes.c_void_p), ("caps", ctypes.c_void_p), ("n", wt.DWORD), ("res", wt.DWORD)]


class SI(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("r", wt.LPWSTR), ("desk", wt.LPWSTR), ("title", wt.LPWSTR), ("x", wt.DWORD), ("y", wt.DWORD),
                ("xs", wt.DWORD), ("ys", wt.DWORD), ("xc", wt.DWORD), ("yc", wt.DWORD), ("fa", wt.DWORD), ("flags", wt.DWORD),
                ("show", wt.WORD), ("cb2", wt.WORD), ("r2", ctypes.c_void_p), ("i", wt.HANDLE), ("o", wt.HANDLE), ("e", wt.HANDLE)]


class SIEX(ctypes.Structure):
    _fields_ = [("si", SI), ("attrs", ctypes.c_void_p)]


class PI(ctypes.Structure):
    _fields_ = [("p", wt.HANDLE), ("t", wt.HANDLE), ("pid", wt.DWORD), ("tid", wt.DWORD)]


class SA(ctypes.Structure):
    _fields_ = [("n", wt.DWORD), ("sd", ctypes.c_void_p), ("inh", wt.BOOL)]


class BASIC(ctypes.Structure):
    _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", wt.DWORD), ("mn", ctypes.c_size_t), ("mx", ctypes.c_size_t),
                ("active", wt.DWORD), ("aff", ctypes.c_size_t), ("prio", wt.DWORD), ("sch", wt.DWORD)]


class EXT(ctypes.Structure):
    _fields_ = [("basic", BASIC), ("io", ctypes.c_uint64 * 6), ("procmem", ctypes.c_size_t), ("jobmem", ctypes.c_size_t),
                ("pp", ctypes.c_size_t), ("pj", ctypes.c_size_t)]


def chk(ok, what):
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error(), what)
    return ok


k32.CreateProcessW.argtypes = [wt.LPCWSTR, wt.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wt.BOOL, wt.DWORD, ctypes.c_void_p, wt.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p]
adv.CreateProcessAsUserW.argtypes = [wt.HANDLE] + k32.CreateProcessW.argtypes
k32.InitializeProcThreadAttributeList.argtypes = [ctypes.c_void_p, wt.DWORD, wt.DWORD, ctypes.POINTER(ctypes.c_size_t)]
k32.UpdateProcThreadAttribute.argtypes = [ctypes.c_void_p, wt.DWORD, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_void_p]
k32.CreateJobObjectW.restype = wt.HANDLE
k32.SetInformationJobObject.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
k32.AssignProcessToJobObject.argtypes = [wt.HANDLE, wt.HANDLE]
k32.ResumeThread.argtypes = [wt.HANDLE]
k32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
k32.TerminateProcess.argtypes = [wt.HANDLE, wt.UINT]
k32.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.CreatePipe.argtypes = [ctypes.POINTER(wt.HANDLE), ctypes.POINTER(wt.HANDLE), ctypes.c_void_p, wt.DWORD]
k32.SetHandleInformation.argtypes = [wt.HANDLE, wt.DWORD, wt.DWORD]
uenv.DeriveAppContainerSidFromAppContainerName.argtypes = [wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)]
adv.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wt.LPWSTR)]


def app_sid():
    p = ctypes.c_void_p()
    hr = uenv.DeriveAppContainerSidFromAppContainerName(NAME, ctypes.byref(p))
    if hr:
        raise OSError(f"Derive SID hr={hr:#x}")
    s = wt.LPWSTR()
    chk(adv.ConvertSidToStringSidW(p, ctypes.byref(s)), "sid2str")
    return p, s.value


def pipe(child_reads):
    r, w, sa = wt.HANDLE(), wt.HANDLE(), SA(ctypes.sizeof(SA), None, True)
    chk(k32.CreatePipe(ctypes.byref(r), ctypes.byref(w), ctypes.byref(sa), 1 << 20), "pipe")
    mine = w if child_reads else r
    k32.SetHandleInformation(mine, 1, 0)
    return (r, w)


def launch(cmd, mode, stdin_bytes, env, timeout=60, mem_mb=2048, extra=(), desk=None, token=None):  # extra: handles the worker may inherit; desk, token: see strict_worker.py
    keep = []
    ir, iw = pipe(True)
    orr, ow = pipe(False)
    attrs = []
    hl = (wt.HANDLE * (2 + len(extra)))(ir, ow, *extra)
    keep.append(hl)
    attrs.append((0x00020002, ctypes.cast(hl, ctypes.c_void_p), ctypes.sizeof(hl)))
    if mode.startswith(("appcontainer", "lpac")):
        sid, _ = app_sid()
        sc = SECCAP(sid, None, 0, 0)  # zero capabilities: no internetClient, no privateNetwork
        if "+reg" in mode:  # LPAC cannot start without registryRead; still no network capability
            class SAA(ctypes.Structure):
                _fields_ = [("sid", ctypes.c_void_p), ("attr", wt.DWORD)]
            kb = ctypes.WinDLL("kernelbase", use_last_error=True)
            names = ["registryRead", "lpacCom"] if "+com" in mode else ["registryRead"]
            arr = (SAA * len(names))()
            for i, nm in enumerate(names):
                g, gn, c, cn = ctypes.c_void_p(), wt.DWORD(), ctypes.c_void_p(), wt.DWORD()
                chk(kb.DeriveCapabilitySidsFromName(ctypes.c_wchar_p(nm), ctypes.byref(g), ctypes.byref(gn), ctypes.byref(c), ctypes.byref(cn)), "capsid")
                arr[i] = SAA(ctypes.cast(c, ctypes.POINTER(ctypes.c_void_p))[0], 4)
            keep.append(arr)
            sc = SECCAP(sid, ctypes.cast(arr, ctypes.c_void_p), len(names), 0)
        keep.append(sc)
        attrs.append((0x00020009, ctypes.cast(ctypes.byref(sc), ctypes.c_void_p), ctypes.sizeof(sc)))
        cp = wt.DWORD(1)  # PROCESS_CREATION_CHILD_PROCESS_RESTRICTED
        keep.append(cp)
        attrs.append((0x0002000E, ctypes.cast(ctypes.byref(cp), ctypes.c_void_p), ctypes.sizeof(cp)))
    if mode.startswith("lpac"):
        ap = wt.DWORD(1)  # opt out of ALL APPLICATION PACKAGES
        keep.append(ap)
        attrs.append((0x0002000F, ctypes.cast(ctypes.byref(ap), ctypes.c_void_p), ctypes.sizeof(ap)))
    mit = 0
    if "+hard" in mode:  # strict handles, heap terminate, no extension points, no remote or low-label images, prefer System32
        mit |= (1 << 24) | (1 << 12) | (1 << 16) | (1 << 20) | (1 << 32) | (1 << 52) | (1 << 56) | (1 << 60)
    if "+win32k" in mode:
        mit |= 1 << 28
    if "+acg" in mode:
        mit |= 1 << 36
    if mit:
        mv = ctypes.c_uint64(mit)
        keep.append(mv)
        attrs.append((0x00020007, ctypes.cast(ctypes.byref(mv), ctypes.c_void_p), 8))
    n = ctypes.c_size_t()
    k32.InitializeProcThreadAttributeList(None, len(attrs), 0, ctypes.byref(n))
    buf = (ctypes.c_byte * n.value)()
    chk(k32.InitializeProcThreadAttributeList(buf, len(attrs), 0, ctypes.byref(n)), "initattr")
    for a, v, sz in attrs:
        chk(k32.UpdateProcThreadAttribute(buf, 0, a, v, sz, None, None), f"attr {a:#x}")
    si = SIEX()
    si.si.cb = ctypes.sizeof(SIEX)
    si.si.flags = 0x100
    si.si.desk = desk
    si.si.i, si.si.o, si.si.e = ir, ow, ow
    si.attrs = ctypes.cast(buf, ctypes.c_void_p)
    pi = PI()
    envb = ctypes.create_unicode_buffer("".join(f"{k}={v}\0" for k, v in env.items()) + "\0")
    flags = 0x00080000 | 0x00000400 | 0x4 | 0x8  # EXTENDED | UNICODE_ENV | SUSPENDED | DETACHED (no conhost child)
    t0 = time.perf_counter()
    args = (None, ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd)), None, None, True, flags, envb, os.environ["SystemRoot"], ctypes.byref(si), ctypes.byref(pi))
    chk(adv.CreateProcessAsUserW(token, *args) if token else k32.CreateProcessW(*args), "CreateProcess")
    job = None
    if mode != "plain":
        job = k32.CreateJobObjectW(None, None)
        x = EXT()
        x.basic.flags = 0x2000 | 0x8 | 0x100 | 0x400  # KILL_ON_CLOSE | ACTIVE_PROCESS | PROCESS_MEMORY | DIE_ON_UNHANDLED
        x.basic.active = 1
        x.procmem = mem_mb << 20
        chk(k32.SetInformationJobObject(job, 9, ctypes.byref(x), ctypes.sizeof(x)), "jobinfo")
        ui = wt.DWORD(0xFF)  # all UI restrictions: clipboard, handles, desktop, etc.
        chk(k32.SetInformationJobObject(job, 4, ctypes.byref(ui), 4), "jobui")
        chk(k32.AssignProcessToJobObject(job, pi.p), "assign")
    k32.ResumeThread(pi.t)
    k32.CloseHandle(ir)
    k32.CloseHandle(ow)
    fo, fi = os.fdopen(msvcrt.open_osfhandle(orr.value, 0), "rb"), os.fdopen(msvcrt.open_osfhandle(iw.value, 0), "wb")
    out = []
    th = threading.Thread(target=lambda: out.append(fo.read()))
    th.start()

    def feed():
        try:
            fi.write(stdin_bytes)
            fi.close()
        except OSError:
            pass
    threading.Thread(target=feed, daemon=True).start()
    rc = k32.WaitForSingleObject(pi.p, int(timeout * 1000))
    killed = rc == 0x102
    if killed:
        k32.TerminateProcess(pi.p, 99)
        k32.WaitForSingleObject(pi.p, 5000)
    code = wt.DWORD()
    k32.GetExitCodeProcess(pi.p, ctypes.byref(code))
    th.join(5)
    for h in (pi.p, pi.t) + ((job,) if job else ()):
        k32.CloseHandle(h)
    return code.value, killed, time.perf_counter() - t0, (out[0] if out else b"")


if __name__ == "__main__":
    if sys.argv[1] in ("--register", "--unregister"):
        uenv.CreateAppContainerProfile.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(ctypes.c_void_p)]
        uenv.DeleteAppContainerProfile.argtypes = [wt.LPCWSTR]
        if sys.argv[1] == "--register":
            sp = ctypes.c_void_p()
            hr = uenv.CreateAppContainerProfile(NAME, NAME, "temporary feasibility probe", None, 0, ctypes.byref(sp))
        else:
            hr = uenv.DeleteAppContainerProfile(NAME)
        print(sys.argv[1], f"hr={hr & 0xffffffff:#x}")
        raise SystemExit(0 if hr == 0 else 1)
    if sys.argv[1] == "--sid":
        print(app_sid()[1])
        raise SystemExit
    py, site, probe, canary, pdf, models, mode = sys.argv[1:8]
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    port = srv.getsockname()[1]
    env = {k: os.environ[k] for k in ("SystemRoot", "PATH", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "NUMBER_OF_PROCESSORS") if k in os.environ}
    env["ORT_DISABLE_TELEMETRY"] = "1"
    env["PATH"] = os.path.join(env["SystemRoot"], "System32")
    env["PYTHONUTF8"] = "1"
    head = json.dumps(dict(site=site, canary=canary, port=port, models=models)).encode() + b"\n"
    code, killed, dt, out = launch([py, "-I", "-S", "-X", "utf8", probe], mode, head + open(pdf, "rb").read(), env)
    print(json.dumps(dict(mode=mode, exit=code, killed=killed, secs=round(dt, 1))), flush=True)
    sys.stdout.reconfigure(encoding="utf-8")
    print(out.decode("utf-8", "replace"))
