"""SPIKE ONLY: which ordinary Python errors repeat the data that caused them, and so could put a name in a log?"""
import json, re, sqlite3, sys, traceback
import pydantic
sys.stdout.reconfigure(encoding="utf-8"); NAME = "Inventedname"
class Open(pydantic.BaseModel): page: int; words: dict[str, int] = {}
class Hidden(Open): model_config = pydantic.ConfigDict(hide_input_in_errors=True)
db = sqlite3.connect(":memory:"); db.execute("create virtual table t using fts5(x)")
def fts(): db.execute("select * from t where t match ?", (f'{NAME} "',)).fetchall()
def key(): {}[NAME]
CASES = {"schema check, default": lambda: Open(page=NAME), "schema check, input hidden": lambda: Hidden(page=NAME), "input hidden, name used as a key": lambda: Hidden(page=1, words={NAME: "x"}),
    "input hidden, damaged JSON": lambda: Hidden.model_validate_json('{"page": "' + NAME), "json.loads on damaged JSON": lambda: json.loads('{"page": "' + NAME), "turning text into a number": lambda: int(NAME),
    "looking up a missing key": key, "opening a missing file": lambda: open(f"C:/nowhere/{NAME}.pdf"), "encoding text": lambda: (NAME + "ā").encode("ascii"), "search inside SQLite": fts, "bad pattern": lambda: re.compile(NAME + "(")}
print(f"{'case':<36}{'message':>9}{'traceback':>11}{'errors()':>10}{'attributes':>12}   type")
for n, fn in CASES.items():
    try: fn()
    except Exception as e:
        a = " ".join(str(getattr(e, k, "")) for k in ("doc", "object", "filename", "pattern", "args")); er = NAME in str(e.errors()) if hasattr(e, "errors") else None
        print(f"{n:<36}{'NAME' if NAME in str(e) else 'clean':>9}{'NAME' if NAME in ''.join(traceback.format_exception_only(e)) else 'clean':>11}{'-' if er is None else 'NAME' if er else 'clean':>10}{'NAME' if NAME in a else 'clean':>12}   {type(e).__name__}")
