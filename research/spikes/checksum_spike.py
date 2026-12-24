"""SPIKE ONLY: independent implementation of the NZ check-digit rules, tested on officially published sample numbers."""
import random, re
def ird(s):
    d = re.sub(r"\D", "", s); n = int(d or 0)
    if len(d) not in (8, 9) or not 10_000_000 <= n <= 200_000_000: return False
    b = [int(c) for c in d[:-1].rjust(8, "0")]
    for w in ((3, 2, 7, 6, 5, 4, 3, 2), (7, 4, 3, 2, 5, 2, 7, 6)):
        r = sum(x * y for x, y in zip(b, w)) % 11; c = 0 if r == 0 else 11 - r
        if c < 10: return c == int(d[-1])
    return False
ALG = {"A": ("6379", (0, 0, 10, 5, 8, 4, 2, 1), (0, 0, 0, 0), 11), "B": ("0000", (0, 0, 10, 5, 8, 4, 2, 1), (0, 0, 0, 0), 11),
       "D": ("0000", (0, 7, 6, 5, 4, 3, 2, 1), (0, 0, 0, 0), 11), "E": ("0000", (0, 0, 0, 0, 5, 4, 3, 2), (0, 0, 0, 1), 11),
       "F": ("0000", (0, 1, 7, 3, 1, 7, 3, 1), (0, 0, 0, 0), 10), "G": ("0000", (0, 1, 3, 7, 1, 3, 7, 1), (0, 3, 7, 1), 10)}
def fold(n): return sum(map(int, str(sum(map(int, str(n))))))
def bank(s, alg=None):
    p = re.split(r"[-\s]+", s.strip()); bk, br, ba, sx = int(p[0]), p[1].rjust(4, "0"), p[2].rjust(8, "0"), p[3].rjust(4, "0")
    if alg is None: alg = "D" if bk == 8 else "F" if bk == 25 else "X" if bk == 31 else ("A" if int(ba) < 990000 else "B")
    if alg == "X": return True, 0, alg
    wb, wa, ws, m = ALG[alg]
    prods = [int(a) * int(b) for a, b in zip(br, wb)] + [int(a) * b for a, b in zip(ba, wa)] + [int(a) * b for a, b in zip(sx, ws)]
    t = sum(map(fold, prods)) if alg in "EG" else sum(prods)
    return t % m == 0, t, alg
L = {c: i + 1 for i, c in enumerate("ABCDEFGHJKLMNPQRSTUVWXYZ")}
def nhi(s):
    s = s.upper()
    if not re.fullmatch(r"[A-HJ-NP-Z]{3}\d\d(\d\d|[A-HJ-NP-Z]{2})", s): return False
    t = sum((L[c] if c in L else int(c)) * w for c, w in zip(s, (7, 6, 5, 4, 3, 2)))
    if s[-1].isdigit(): r = t % 11; return r != 0 and (11 - r) % 10 == int(s[-1])
    return L[s[-1]] == 23 - t % 23
def gln(s): d = [int(c) for c in s]; return len(d) == 13 and sum(x * (3 if i % 2 else 1) for i, x in enumerate(d)) % 10 == 0
ok = True
def t(name, got, want):
    global ok; ok &= got == want; print(f"  {'ok  ' if got == want else 'FAIL'} {name}: {got}")
print("IRD (Inland Revenue samples)"); [t(n, ird(n), w) for n, w in (("49-091-850", True), ("35901981", True), ("49098576", True), ("136410132", True), ("136410133", False), ("9125568", False))]
print("Bank (Inland Revenue samples)"); t("01-902-0068389-00", bank("01-902-0068389-00"), (True, 176, "A")); t("08-6523-1954512-001", bank("08-6523-1954512-001"), (True, 121, "D")); t("26-2600-0320871-032 (alg G)", bank("26-2600-0320871-032", "G"), (True, 30, "G"))
print("NHI (published test numbers, Health NZ example)"); [t(n, nhi(n), w) for n, w in (("ZZZ0016", True), ("ZZZ0024", True), ("ZZZ0017", False), ("ZBN77VL", True), ("ACA31FM", True), ("ACA31FQ", False), ("ZZI0016", False))]
print("GS1/NZBN"); t("9429123456784 (made up)", gln("9429123456784"), True)
R = random.Random(1); N = 200_000
print(f"random pass rate: IRD {sum(ird(str(R.randint(10_000_000, 200_000_000))) for _ in range(N)) / N:.1%}; old NHI {sum(nhi(''.join(R.choices('ABCDEFGHJKLMNPQRSTUVWXYZ', k=3)) + f'{R.randrange(10000):04d}') for _ in range(N)) / N:.1%}")
# how often does ONE misread digit still pass, and how often does a genuine number fail after one misread digit?
gen = [n for n in (str(R.randint(10_000_000, 200_000_000)) for _ in range(300_000)) if ird(n)]; bad = 0
for n in gen: i = R.randrange(len(n)); c = R.choice([x for x in "0123456789" if x != n[i]]); bad += not ird(n[:i] + c + n[i + 1:])
print(f"genuine IRD numbers that FAIL the check after one misread digit: {bad / len(gen):.1%} of {len(gen)}")
print("ALL OK" if ok else "SOME FAILED")
