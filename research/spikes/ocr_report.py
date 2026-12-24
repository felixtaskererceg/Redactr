import json, sys, pathlib
R = pathlib.Path(sys.argv[1]); D = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in R.glob("*.json")}
order = ["v6_tiny","v6_small","v6_smalldet_medrec","v6_medium","v5_en","v5_latin","v5_server","tess_eng","tess_fast","tess_eng_mri","tess_latin","windows"]
V = ["clean300","scan300","poor200","photocopy","rot90"]
def tab(title, f):
    print(title); print(f"{'':<20}" + "".join(f"{v:>12}" for v in V))
    for e in order:
        if e in D: print(f"{e:<20}" + "".join(f"{f(D[e]['variants'][v]) if v in D[e]['variants'] else '-':>12}" for v in V))
    print()
tab("Protected mentions readable, ignoring macrons/case/punctuation (exact)", lambda a: f"{100*a['exact']/a['ment']:.1f}%")
tab("Protected mentions found with tolerant matching (fuzzy >= 84)", lambda a: f"{100*a['fuzzy']/a['ment']:.1f}%")
tab("Mentions with NO text box over them (silent detection misses)", lambda a: f"{a['undetected']}/{a['ment']}")
tab("Macron letters reproduced correctly", lambda a: f"{100*a['mac_ok']/max(1,a['mac']):.0f}%")
tab("All words recall", lambda a: f"{100*a['words_ok']/a['words']:.1f}%")
