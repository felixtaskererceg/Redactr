"""SPIKE ONLY: known-person matching on real OCR output, scored by how much of the name's INK is covered."""
import json, pathlib, re, sys, unicodedata, collections, cv2, numpy as np
from rapidfuzz.distance import OSA
corpus, cache = map(pathlib.Path, sys.argv[1:3])
gt = json.loads((corpus/"gt.json").read_text(encoding="utf-8"))
REG = {"p1": (["Hēmi","Tāwhiri"], "Paraone-Whitlock", []), "p2": (["Rebecca"], "Sandilands", ["Bec"]), "p3": (["Tāne"], "Māhuika-Rolleston", []),
 "p4": (["Ngaire","Marama"], "Kererū", []), "p5": (["Āpirana","John"], "Te Whāiti", ["AJ","Appy"]), "p6": (["Margaret"], "O'Shaughnessy", []),
 "p7": (["Faleolo"], "Tuimavave", []), "p8": (["Xiu","Ying"], "Zhang", []), "p9": (["Arjun"], "Krishnamurthy", []), "p10": (["Siobhán"], "Fitzgibbon-Lee", []),
 "p11": (["Whetūmārama"], "Māhuika", []), "p12": (["Anselm"], "Vaughan-Pōtiki", []), "p13": (["Sione"], "Taufa'asau", []), "p14": (["Kiri"], "Blackburn-Hāpai", []), "p15": (["Maia"], "Māhuika", [])}
def norm(s): return "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if c.isalnum())
def stream(lines, mode):
    """page -> list of tokens; token = (normalised text, [(line, quad-corner boxes)])"""
    toks = []
    for ln in lines:
        q = np.float32(ln["q"]); t = ln["t"]; boxes = []
        if mode == "ctc":
            it = iter(ln["c"]); boxes = [None if ch.isspace() else (next(it, (None, None))[1]) for ch in t]
        if mode == "prop" or not any(b is not None for b in boxes):
            n = max(1, len(t)); boxes = [np.float32([q[0]+(q[1]-q[0])*i/n, q[0]+(q[1]-q[0])*(i+1)/n, q[3]+(q[2]-q[3])*(i+1)/n, q[3]+(q[2]-q[3])*i/n]) for i in range(n)]
        for m in re.finditer(r"[^\s,;:()\[\]\"/]+", t):
            # hyphens and apostrophes stay inside a token; possessives handled by prefix matching
            s = norm(m.group())
            if s: toks.append((s, [np.float32(b) for b in boxes[m.start():m.end()] if b is not None]))
    return toks
def variants(p):
    g, s, al = REG[p]; parts = [x for x in re.split(r"[\s]", s)]; sur = [norm(x) for x in parts]; V = []
    V.append(("surname", sur))
    for x in g: V.append(("given", [norm(x)]))
    for a in al: V.append(("alias", [norm(a)]))
    return V
def match(toks, p, level):
    hits = set(); T = [t for t, _ in toks]
    if level == "exact full name":
        full = [norm(x) for x in REG[p][0]] + [norm(x) for x in REG[p][1].split()]; short = [full[0]] + full[len(REG[p][0]):]
        for seq in (full, short):
            for i in range(len(T)-len(seq)+1):
                if T[i:i+len(seq)] == seq: hits.update(range(i, i+len(seq)))
        return hits
    for kind, seq in variants(p):
        for i in range(len(T)-len(seq)+1):
            if T[i:i+len(seq)] == seq: hits.update(range(i, i+len(seq)))
        if level == "names + fuzzy":
            want = "".join(seq); L = len(want)
            if L < 5: continue
            allow = 1 if L < 8 else 2 if L < 12 else 3
            for i in range(len(T)):
                for w in (1, 2, 3):
                    if i+w > len(T): break
                    got = "".join(T[i:i+w])
                    if abs(len(got)-L) <= allow and OSA.distance(want, got, score_cutoff=allow) <= allow: hits.update(range(i, i+w))
    return hits
kinds = ["scan300","poor200","photocopy"]; S = .5
data = {v: json.loads((cache/f"w_{v}.json").read_text(encoding="utf-8")) for v in kinds}
ink = {}; wb = {}
for v in kinds:
    for i in range(6):
        c = cv2.imdecode(np.fromfile(str(corpus/f"{i}_clean300.png"), np.uint8), 0); h, w = cv2.imdecode(np.fromfile(str(corpus/f"{i}_{v}.png"), np.uint8), 0).shape; M = np.float32(gt[i]["affine"][v])
        ink[v, i] = cv2.warpAffine(c, M*S, (int(w*S), int(h*S)), flags=cv2.INTER_AREA, borderValue=255) < 150
        for n, x in enumerate(gt[i]["words"]):
            x0, y0, x1, y1 = [a*300/72 for a in x["box"]]; q = np.float32([[x0,y0,1],[x1,y0,1],[x1,y1,1],[x0,y1,1]]) @ M.T * S
            m = np.zeros(ink[v, i].shape, np.uint8); cv2.fillPoly(m, [np.int32(q)], 1); ys, xs = np.where((m == 1) & ink[v, i]); wb[v, i, n] = (ys, xs)
print(f"{'matching':<18}{'boxes':<6}{'pad':>4} | " + " | ".join(f"{v:^27}" for v in kinds) + " | false hits"); print(" "*30 + "| " + " | ".join(f"{'full':>8}{'partial':>9}{'missed':>9} " for _ in kinds) + " | words, all pages")
detail = []
for level in ("exact full name", "names", "names + fuzzy"):
    for mode, pads in (("prop", (0, 6)), ("ctc", (0, 3, 6))):
        for pad in pads:
            if level != "names + fuzzy" and not (mode == "ctc" and pad == 6): continue
            row = []; fp = 0; fpo = 0
            for v in kinds:
                full = part = miss = 0
                for i in range(6):
                    toks = stream(data[v][f"{i}_{v}"], mode); s = ink[v, i].shape[0]/1170
                    for p in REG:
                        H = match(toks, p, level); m = np.zeros(ink[v, i].shape, np.uint8)
                        for j in H:
                            B = toks[j][1]
                            if not B: continue
                            a = np.concatenate(B)*S; r = cv2.convexHull(np.int32(np.round(a))); cv2.fillPoly(m, [r], 1)
                        if pad and H: k = int(round(pad*s)) | 1; m = cv2.dilate(m, np.ones((2*k//2+1, 2*k+1), np.uint8))
                        for n, x in enumerate(gt[i]["words"]):
                            if x["e"] != p and not H: continue
                            ys, xs = wb[v, i, n]
                            if not len(ys): continue
                            c = m[ys, xs].mean()
                            if x["e"] == p:
                                if x["t"].strip(".,") in ("Mr","Mrs","Ms","Dr","Sergeant","T","N","R","M","J","M."): continue
                                if c >= .995: full += 1
                                elif c > .05: part += 1
                                else: miss += 1
                                if level == "names + fuzzy" and mode == "ctc" and pad == 6 and c < .995: detail.append((v, i, p, x["t"], round(float(c), 3)))
                            elif c > .5: fp += 1; fpo += bool(x["e"])
                t = full+part+miss; row.append(f"{100*full/t:7.1f}%{100*part/t:8.1f}%{100*miss/t:8.1f}% ")
            print(f"{level:<18}{mode:<6}{pad:>4} | " + " | ".join(row) + f" | {fp} ({fpo} are other people's names)")
print("\nNot fully covered at best setting:"); [print("  ", d) for d in detail[:40]]
