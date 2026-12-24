"""List everything a set of packages pulls in, from installed metadata."""
import importlib.metadata as m, re, sys
from packaging.requirements import Requirement
def key(n): return re.sub(r"[-_.]+", "-", n).lower()
D = {key(d.metadata["Name"]): d for d in m.distributions()}
def lic(d):
    x = d.metadata.get("License-Expression") or "; ".join(c.split("::")[-1].strip() for c in d.metadata.get_all("Classifier") or [] if c.startswith("License")) or (d.metadata.get("License") or "UNSTATED").splitlines()[0]; return x[:60]
def walk(n, seen):
    k = key(n)
    if k in seen or k not in D: return seen
    seen[k] = D[k]
    for r in D[k].requires or []:
        q = Requirement(r)
        if q.marker is None or q.marker.evaluate({"extra": ""}): walk(q.name, seen)
    return seen
groups = [g.split(",") for g in sys.argv[1:]]; allp = {}
for g in groups:
    s = {}; [walk(n, s) for n in g]; new = [k for k in s if k not in allp]; allp.update(s)
    print(f"\n## {', '.join(g)}  -> {len(s)} packages, {len(new)} not already listed"); [print(f"  {D[k].metadata['Name']:<26}{D[k].version:<14}{lic(D[k])}") for k in sorted(new)]
print("\nTOTAL", len(allp))
