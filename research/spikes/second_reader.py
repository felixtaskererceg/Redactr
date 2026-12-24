"""SPIKE ONLY: how often do the first reader and an independent second reader miss the same mention?

usage: second_reader.py <first.json> <second.json> [more second readers]   (files written by ocr_eval.py)
"""
import collections, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8"); L = lambda f: json.loads(pathlib.Path(f).read_text(encoding="utf-8"))["variants"]
a = L(sys.argv[1]); miss = lambda v: collections.Counter((m["page"], m["want"]) for m in v["misses"] if not m["fuzzy"])
for f in sys.argv[2:]:
    b = L(f); print(pathlib.Path(f).stem)
    for k in a:
        if k in b: x, y = miss(a[k]), miss(b[k]); print(f"  {k:<11} mentions {a[k]['ment']}: first misses {sum(x.values())}, second misses {sum(y.values())}, both miss {sum((x & y).values())}")
