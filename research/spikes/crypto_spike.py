"""SPIKE ONLY: encrypted storage options, per-case keys, DPAPI, tamper detection. Synthetic data only."""
import os, pathlib, sys, time, sqlite3
work = pathlib.Path(sys.argv[1]); work.mkdir(parents=True, exist_ok=True)
CANARY = "CANARY-Margaret-Ellison"
def scan(p):
    b = b"".join(f.read_bytes() for f in work.glob(p.name + "*"))
    return CANARY.encode() in b or CANARY.encode("utf-16-le") in b
def fill(con):
    con.execute("create table ident(id integer primary key, name text, pseudonym text)")
    con.executemany("insert into ident(name,pseudonym) values(?,?)", [(f"{CANARY}-{i}", f"Person {i}") for i in range(20000)]); con.commit()

for f in work.glob("*"): f.unlink()
# A. plain sqlite (control)
p = work/"plain.db"; c = sqlite3.connect(p); t=time.perf_counter(); fill(c); print(f"plain sqlite          {time.perf_counter()-t:.2f}s names readable on disk: {scan(p)}"); c.close()
# B. SQLCipher
import sqlcipher3
key = os.urandom(32).hex(); p = work/"cipher.db"; c = sqlcipher3.connect(str(p)); c.execute(f"pragma key = \"x'{key}'\"")
t=time.perf_counter(); fill(c); dt=time.perf_counter()-t
print(f"SQLCipher {c.execute('pragma cipher_version').fetchone()[0]:<11} {dt:.2f}s names readable on disk: {scan(p)}; provider {c.execute('pragma cipher_provider').fetchone()[0]} {c.execute('pragma cipher_provider_version').fetchone()[0]}"); c.close()
c = sqlcipher3.connect(str(p)); c.execute(f"pragma key = \"x'{os.urandom(32).hex()}'\"")
try: c.execute("select count(*) from ident").fetchone(); print("   wrong key ACCEPTED")
except Exception as e: print("   wrong key rejected:", type(e).__name__)
c.close()
b = bytearray(p.read_bytes()); b[len(b)//2] ^= 1; (work/"cipher_t.db").write_bytes(b); c = sqlcipher3.connect(str(work/"cipher_t.db")); c.execute(f"pragma key = \"x'{key}'\"")
try: c.execute("select sum(length(name)) from ident").fetchone(); print("   one flipped bit NOT detected")
except Exception as e: print("   one flipped bit detected:", type(e).__name__, str(e)[:50])
c.close()
# C. SQLite3 Multiple Ciphers via apsw
import apsw
p = work/"mc.db"; c = apsw.Connection(str(p)); c.pragma("cipher","chacha20"); c.pragma("hexkey", key); t=time.perf_counter()
with c:
    c.execute("create table ident(id integer primary key, name text, pseudonym text)"); c.executemany("insert into ident(name,pseudonym) values(?,?)", [(f"{CANARY}-{i}", f"Person {i}") for i in range(20000)])
print(f"SQLite3MC {apsw.mc_version if hasattr(apsw,'mc_version') else ''} chacha20   {time.perf_counter()-t:.2f}s names readable on disk: {scan(p)}"); c.close()
b = bytearray(p.read_bytes()); b[len(b)//2] ^= 1; (work/"mc_t.db").write_bytes(b)
try:
    c = apsw.Connection(str(work/"mc_t.db")); c.pragma("cipher","chacha20"); c.pragma("hexkey", key); c.execute("select sum(length(name)) from ident").fetchall(); print("   one flipped bit NOT detected")
except Exception as e: print("   one flipped bit detected:", type(e).__name__)
# D. AES-GCM blob throughput (page images) + DPAPI wrap of a per-case key
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
k = AESGCM.generate_key(256); a = AESGCM(k); blob = os.urandom(2_000_000); t=time.perf_counter()
for i in range(100): a.encrypt(os.urandom(12), blob, b"case|page")
print(f"AES-256-GCM: {200/(time.perf_counter()-t):.0f} MB/s for 2 MB page blobs")
import win32crypt
ent = b"case-entropy"; w = win32crypt.CryptProtectData(k, None, ent, None, None, 0x1)
u = win32crypt.CryptUnprotectData(w, ent, None, None, 0x1)[1]; print(f"DPAPI current-user wrap ok={u==k} wrapped={len(w)} bytes")
try: win32crypt.CryptUnprotectData(w, b"other", None, None, 0x1); print("   wrong entropy ACCEPTED")
except Exception as e: print("   wrong entropy rejected")
