"""SPIKE ONLY: person-name word recall by name origin, on clean text and on OCR text."""
import json, sys, time, collections, warnings; warnings.filterwarnings("ignore")
inp, eng = sys.argv[1:3]; D = json.load(open(inp, encoding="utf-8"))
GRP = {**{p: "Māori" for p in ("p1","p3","p4","p5","p11","p14","p15")}, **{p: "Pacific" for p in ("p7","p13")}, **{p: "Asian" for p in ("p8","p9")}, **{p: "Anglo/Irish" for p in ("p2","p6","p10","p12")}}
SKIP = {"Mr","Mrs","Ms","Dr","Sergeant","T","N","R","M","J","M.","RS","AJ"}
if eng.startswith("spacy"):
    import spacy; nlp = spacy.load(eng.split(":")[1]); strict = {"PERSON"}; loose = {"PERSON","ORG","GPE","LOC","FAC","NORP","PRODUCT","WORK_OF_ART"}
    def run(t): return [(e.start_char, e.end_char, e.label_) for e in nlp(t).ents]
else:
    import torch; torch.set_num_threads(2)
    torch.jit.script = lambda f=None, *x, **k: f  # spike shim: newest torch removed this
    from gliner import GLiNER
    m = GLiNER.from_pretrained(eng.split(":", 1)[1], load_onnx_model=True, onnx_model_file="onnx/model_quint8.onnx", local_files_only=True); strict = {"name"}; loose = {"name","location address","username"}
    def run(t): return [(e["start"], e["end"], e["label"]) for e in m.predict_entities(t, ["name","location address","username"], threshold=float(sys.argv[3]))]
def mark(pred, mp): return {n for a, b, n in mp for s, e, _ in pred if a < e and b > s}
tot = collections.Counter(); ok = collections.Counter(); okl = collections.Counter(); fp = collections.Counter(); sec = 0; chars = 0; miss = collections.Counter()
for k, pg in D["pages"].items():
    v, i = k.split("/"); W = D["words"][int(i)]; t = time.perf_counter(); r = run(pg["text"]); sec += time.perf_counter()-t; chars += len(pg["text"])
    a = mark([x for x in r if x[2] in strict], pg["map"]); b = mark([x for x in r if x[2] in loose], pg["map"])
    for n, (w, e) in enumerate(W):
        if e in GRP and w not in SKIP:
            for g in (GRP[e], "ALL"): tot[v, g] += 1; ok[v, g] += n in a; okl[v, g] += n in b
            if v == "clean" and n not in b: miss[w] += 1
        elif not e and n in a: fp[v] += 1
G = ["ALL","Māori","Pacific","Asian","Anglo/Irish"]; print(f"\n{eng.split('/')[-1]}   {sec/len(D['pages'])*1000:.0f} ms/page (CPU shared)   format: labelled as person % (labelled as anything %)")
print(f"{'':<11}" + "".join(f"{g:>16}" for g in G) + "   non-name words flagged/page")
for v in ("clean","scan300","poor200","photocopy"): print(f"{v:<11}" + "".join(f"{100*ok[v,g]/tot[v,g]:>8.0f} ({100*okl[v,g]/tot[v,g]:>3.0f}) " for g in G) + f"{fp[v]/6:>10.1f}")
print("  names missed even on perfect text:", dict(miss.most_common(12)))
