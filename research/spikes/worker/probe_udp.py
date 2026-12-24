"""SPIKE ONLY: does UDP actually leave the sandbox? One DNS question for example.com; an answer proves it did."""
import json, socket, struct, sys
raw = sys.stdin.buffer.read()
q = struct.pack(">HHHHHH", 0x1234, 0x0100, 1, 0, 0, 0) + b"\x07example\x03com\x00" + struct.pack(">HH", 1, 1)
def go(name, connected):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(3)
        if connected: s.connect(("1.1.1.1", 53)); s.send(q)
        else: s.sendto(q, ("1.1.1.1", 53))
        sent = "send returned OK"
        try: d, a = s.recvfrom(512); print(f"  {name:<22} {sent}; ANSWER RECEIVED ({len(d)} bytes) -> network reachable")
        except OSError as e: print(f"  {name:<22} {sent}; no answer ({type(e).__name__}) -> packet did not make it out and back")
    except OSError as e: print(f"  {name:<22} blocked at send ({e.__class__.__name__} {getattr(e,'winerror','')})")
for _ in range(2): go("UDP connected socket", True); go("UDP unconnected", False)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", 0)); print("  bind UDP port          allowed")
except OSError as e: print("  bind UDP port          blocked", getattr(e, "winerror", ""))
