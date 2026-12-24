"""SPIKE ONLY: run the frozen worker program inside the same sandbox as before."""
import json, os, socket, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sandbox_launch as L
exe, canary, pdf, models, mode = sys.argv[1:6]
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(5)
env = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "NUMBER_OF_PROCESSORS") if k in os.environ}
env |= {"ORT_DISABLE_TELEMETRY": "1", "PATH": os.path.join(env["SystemRoot"], "System32"), "PYTHONUTF8": "1"}
head = json.dumps(dict(site="C:/nonexistent", canary=canary, port=srv.getsockname()[1], models=models)).encode() + b"\n"
code, killed, dt, out = L.launch([exe], mode, head + open(pdf, "rb").read(), env)
print(json.dumps(dict(mode=mode, exit=hex(code), killed=killed, secs=round(dt, 1))), flush=True); sys.stdout.reconfigure(encoding="utf-8"); print(out.decode("utf-8", "replace"))
