"""Agreement between two annotators who filled the validation sheet.  python dataset_tools/agreement.py a.csv b.csv"""
import csv
import sys
from collections import Counter

COLS = ["natural_1to5 (would a real person write this?)", "same_meaning_as_English (Y/N)"]


def load(p):
    return {(r["turn_id"], r["scenario_id"], r["variant"]): r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[k] * cy[k] for k in set(cx) | set(cy)) / n ** 2
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, po


A, B = load(sys.argv[1]), load(sys.argv[2])
keys = [k for k in A if k in B]
for c in COLS:
    pairs = [(A[k][c].strip().upper(), B[k][c].strip().upper()) for k in keys if A[k][c].strip() and B[k][c].strip()]
    if len(pairs) < 2:
        print(c, ": not enough filled rows")
        continue
    k, po = kappa([p[0] for p in pairs], [p[1] for p in pairs])
    print(f"{c}\n  rows={len(pairs)}  raw agreement={po:.2f}  Cohen's kappa={k:.2f}")
