"""SPIKE ONLY: page text (clean and OCR) with a map from character ranges to ground-truth words."""
import json, pathlib, sys, cv2, numpy as np
corpus, cache = map(pathlib.Path, sys.argv[1:3]); gt = json.loads((corpus/"gt.json").read_text(encoding="utf-8")); out = {}
for i, pg in enumerate(gt):
    s, mp, y = "", [], None
    for n, w in enumerate(pg["words"]):
        if y is not None and abs(w["y"]-y) > 2: s = s.rstrip(" ") + "\n"
        y = w["y"]; mp.append([len(s), len(s)+len(w["t"]), n]); s += w["t"] + (" " if w.get("space_after") else "")
    out[f"clean/{i}"] = dict(text=s, map=mp)
for v in ("scan300", "poor200", "photocopy"):
    D = json.loads((cache/f"w_{v}.json").read_text(encoding="utf-8"))
    for i, pg in enumerate(gt):
        M = np.float32(pg["affine"][v]); C = []
        for n, w in enumerate(pg["words"]):
            x0, y0, x1, y1 = [a*300/72 for a in w["box"]]; q = np.float32([[x0,y0,1],[x1,y0,1],[x1,y1,1],[x0,y1,1]]) @ M.T; C.append(q)
        s, mp = "", []
        for ln in D[f"{i}_{v}"]:
            it = iter(ln["c"])
            for ch in ln["t"]:
                b = None if ch.isspace() else next(it, (None, None))[1]
                if b is not None:
                    c = tuple(map(float, np.float32(b).mean(0)))
                    for n, q in enumerate(C):
                        if q[:, 0].min()-2 <= c[0] <= q[:, 0].max()+2 and q[:, 1].min()-4 <= c[1] <= q[:, 1].max()+4 and cv2.pointPolygonTest(q, c, False) >= 0: mp.append([len(s), len(s)+1, n]); break
                s += ch
            s += "\n"
        out[f"{v}/{i}"] = dict(text=s, map=mp)
json.dump(dict(pages=out, words=[[[w["t"], w["e"]] for w in p["words"]] for p in gt]), open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False); print("prepared", len(out))
