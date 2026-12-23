"""Language x noise analysis: is the gap caused by the LANGUAGE (Hinglish/Hindi) or by MESSY WRITING?
Needs the same system run on the three noise levels of the same scenarios:
  data/transmembench_v2_n0.jsonl (clean), transmembench_v2_n1.jsonl (mild), transmembench_v2.jsonl (full noise)
python noise_effect.py --system mem0 --llm gemini:gemini-3.5-flash-lite --retriever minilm_multi
Reads results/all_scores.csv (run make_report.py first). Output: score by level x variant, paired language gap at each noise level
with 95% CI, and the difference-in-differences (does noise make the language gap bigger?)."""
import argparse
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
LEVEL = {"v2_n0": 0, "v2_n1": 1, "v2": 2, "v2_n2": 2}
ap = argparse.ArgumentParser()
ap.add_argument("--csv", default="results/all_scores.csv")
ap.add_argument("--system", required=True, help="e.g. mem0, full_context, or mem0[minilm_multi]")
ap.add_argument("--llm", default=None)
ap.add_argument("--retriever", default=None)
ap.add_argument("--metrics", default="ANS_OK,RETR_HIT,STORE_OK")
a = ap.parse_args()

df = pd.read_csv(a.csv)
base = df["system_base"] if "system_base" in df else df["system"]
df = df[(df["system"] == a.system) | (base == a.system)]
if a.llm:
    df = df[df["llm"] == a.llm]
if a.retriever:
    df = df[df["retriever"] == a.retriever]
df = df[df["data"].isin(LEVEL)].copy()
df["level"] = df["data"].map(LEVEL)
if df["level"].nunique() < 2:
    raise SystemExit(f"Found noise levels {sorted(df['level'].unique())}; run the same system on at least two of n0 / n1 / v2.")


def num(s):
    return pd.to_numeric(s.map({True: 1.0, False: 0.0, "True": 1.0, "False": 0.0}), errors="coerce") if s.dtype == object else s.astype(float)


def ci(x, n=4000, seed=9):
    x = x.dropna()
    if x.empty:
        return None
    idx = np.random.default_rng(seed).integers(0, len(x), (n, len(x)))
    b = x.to_numpy()[idx].mean(1)
    return 100 * x.mean(), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5), len(x)


def f(t):
    return "-" if t is None else f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}] (n={t[3]})"


print(f"system={a.system} llm={a.llm or 'all'} retriever={a.retriever or 'all'}  noise levels present: {[int(x) for x in sorted(df['level'].unique())]}")
for metric in [m for m in a.metrics.split(",") if m in df]:
    df[metric] = num(df[metric])
    print(f"\n===== {metric} =====")
    t = df.pivot_table(index="level", columns="variant", values=metric, aggfunc="mean") * 100
    print("score (%) by noise level x variant:\n", t.round(1).to_string())
    p = df.pivot_table(index="scenario_id", columns=["level", "variant"], values=metric, aggfunc="mean")
    rows = []
    for lv in sorted(df["level"].unique()):
        for v in ("hindi", "hinglish", "code_mixed"):
            if (lv, v) in p and (lv, "english") in p:
                rows.append({"noise level": lv, "variant": v, "gap vs English (pp)": f(ci(p[(lv, v)] - p[(lv, "english")]))})
    print("\npaired language gap at each noise level:\n", pd.DataFrame(rows).to_string(index=False))
    lvs = sorted(df["level"].unique())
    lo_l, hi_l = lvs[0], lvs[-1]
    rows = []
    for v in ("hindi", "hinglish", "code_mixed"):
        if all(k in p for k in [(lo_l, v), (lo_l, "english"), (hi_l, v), (hi_l, "english")]):
            did = (p[(hi_l, v)] - p[(hi_l, "english")]) - (p[(lo_l, v)] - p[(lo_l, "english")])
            rows.append({"variant": v, f"gap(level {hi_l}) - gap(level {lo_l}) (pp)": f(ci(did))})
    print("\ndoes noise widen the language gap? (difference-in-differences; CI excluding 0 = yes)\n", pd.DataFrame(rows).to_string(index=False))
