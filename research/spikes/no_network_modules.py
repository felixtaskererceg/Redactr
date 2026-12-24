"""Which planned packages still work when Python's networking modules are absent?

Each package gets its own process, in which importing _socket, _ssl or a web client fails.
A small piece of real work is done, not only an import. Run with no arguments to test them all in parallel.
"""
import concurrent.futures, importlib.abc, subprocess, sys

WORK = {
    "pydantic": "import pydantic\nclass M(pydantic.BaseModel):\n  page:int; box:tuple[int,int,int,int]\nM.model_validate_json('{\"page\":1,\"box\":[1,2,3,4]}')",
    "cryptography": "import os\nfrom cryptography.hazmat.primitives.ciphers.aead import AESGCM\nk=AESGCM.generate_key(256); n=os.urandom(12); assert AESGCM(k).decrypt(n, AESGCM(k).encrypt(n,b'x',b'a'), b'a')==b'x'",
    "apsw": "import apsw\nc=apsw.Connection(':memory:'); c.execute('create table t(a)'); c.execute('insert into t values(1)'); assert list(c.execute('select a from t'))==[(1,)]",
    "rapidfuzz": "from rapidfuzz.distance import OSA\nassert OSA.distance('hemi','hemmi')==1",
    "ahocorasick": "import ahocorasick\na=ahocorasick.Automaton(); a.add_word('aroha',1); a.make_automaton(); assert list(a.iter('xaroha'))",
    "re2": "import re2\nassert re2.search('a+','caat')",
    "numpy": "import numpy as n\nassert (n.ones((4,4))@n.ones((4,4))).sum()==64",
    "PIL": "import io\nfrom PIL import Image\nb=io.BytesIO(); Image.new('L',(16,16),255).save(b,'JPEG'); Image.open(b).load()",
    "cv2": "import cv2,numpy as n\nassert cv2.resize(n.zeros((8,8),n.uint8),(4,4)).shape==(4,4)",
    "onnxruntime": "import os\nos.environ['ORT_DISABLE_TELEMETRY']='1'\nimport onnxruntime as o\nassert o.get_available_providers()",
    "pypdfium2": "import pypdfium2 as p\nd=p.PdfDocument.new(); d.new_page(50,50); assert d[0].render(scale=1).to_numpy().shape[0]==50",
    "pikepdf": "import io,pikepdf\nd=pikepdf.new(); d.add_blank_page(); b=io.BytesIO(); d.save(b); b.seek(0); assert len(pikepdf.open(b).pages)==1",
    "pyclipper": "import pyclipper\npyclipper.PyclipperOffset().AddPath([(0,0),(9,0),(9,9),(0,9)],pyclipper.JT_ROUND,pyclipper.ET_CLOSEDPOLYGON)",
    "PySide6.QtWidgets": "import os\nos.environ['QT_QPA_PLATFORM']='offscreen'\nfrom PySide6.QtWidgets import QApplication,QLabel\na=QApplication([]); QLabel('x').show()",
    "rapidocr": "import rapidocr\nrapidocr.RapidOCR",
}
BLOCKED = {"_socket", "_ssl", "socket", "ssl", "requests", "urllib3", "httpx", "http.client"}

class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name in BLOCKED: raise ModuleNotFoundError(f"network module left out of the build: {name}", name=name)

def child(name):
    sys.meta_path.insert(0, Block())
    for m in BLOCKED: sys.modules.pop(m, None)
    exec(WORK[name], {})
    print("works" if not (BLOCKED & set(sys.modules)) else f"works but loaded {BLOCKED & set(sys.modules)}")

def one(name):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", __file__, name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    return name, (r.stdout.strip() or "FAILS: " + (r.stderr.strip().splitlines() or ["?"])[-1])

if len(sys.argv) > 1: child(sys.argv[1])
else:
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for n, res in ex.map(one, WORK): print(f"  {n:20s} {res}")
