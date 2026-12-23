"""Quick diagnostics for the Go/No-Go decision. Reads results/all_scores.csv (made by make_report.py) - works for any project.
python diagnose.py --system mem0 --llm gemini:gemini-3.5-flash-lite --data v1 --pillar memory_admission
python diagnose.py --csv ..\\TransMemBench\\results\\all_scores.csv --system mem0 --llm gemini:gemini-3.5-flash-lite
A) paired gap English vs each other variant (same scenarios), 95% bootstrap CI over scenarios
B) where do failures come from? extraction miss (fact never stored) vs retrieval miss (stored, not retrieved)"""
import argparse

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--csv", default="results/all_scores.csv")
ap.add_argument("--system", required=True)
ap.add_argument("--llm", default=None)
ap.add_argument("--pillar", default=None)
ap.add_argument("--retriever", default=None, help="embedder filter, e.g. minilm_multi")
ap.add_argument("--data", default=None, help="v1 or v2 (only needed if the csv has both)")
a = ap.parse_args()

df = pd.read_csv(a.csv)
df = df[(df["system"] == a.system) | (df.get("system_base", df["system"]) == a.system)]
if a.llm:
    df = df[df["llm"] == a.llm]
if a.retriever:
    df = df[df["retriever"] == a.retriever]
if a.data and "data" in df:
    df = df[df["data"] == a.data]
if a.pillar:
    df = df[df["pillar"] == a.pillar]
if df.empty:
    raise SystemExit("No rows for these filters.")
for c in ("STORE_OK", "RETR_HIT", "RETR_OK", "ANS_OK", "LEAK"):
    df[c] = pd.to_numeric(df[c].map({True: 1.0, False: 0.0, "True": 1.0, "False": 0.0}), errors="coerce") if df[c].dtype == object else df[c].astype(float)


def boot(delta, clusters, n=3000, seed=11):
    d = delta.dropna()
    if d.empty:
        return None
    g = clusters.reindex(d.index)
    agg = d.groupby(g).agg(["sum", "count"])
    s, c = agg["sum"].to_numpy(), agg["count"].to_numpy()
    idx = np.random.default_rng(seed).integers(0, len(s), (n, len(s)))
    b = s[idx].sum(1) / c[idx].sum(1)
    return 100 * d.mean(), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5), len(d)


print(f"\nsystem={a.system} llm={a.llm or 'all'} pillar={a.pillar or 'all'} instances={len(df)}")
print("\nA) PAIRED GAP: other variant minus English (percentage points, 95% CI). If the CI excludes 0 the gap is unlikely to be noise.")
rows = []
for metric in ("ANS_OK", "RETR_HIT", "STORE_OK"):
    p = df.pivot_table(index="scenario_id", columns="variant", values=metric, aggfunc="mean")
    if "english" not in p:
        continue
    for v in ("hindi", "hinglish", "code_mixed"):
        if v in p:
            r = boot(p[v] - p["english"], pd.Series(p.index, index=p.index))
            if r:
                rows.append({"metric": metric, "variant": v, "n_scenarios": r[3], "gap_pp": f"{r[0]:+.1f}", "95% CI": f"[{r[1]:+.1f}, {r[2]:+.1f}]",
                             "unlikely noise?": "YES" if (r[1] > 0 or r[2] < 0) else "no"})
print(pd.DataFrame(rows).to_string(index=False))

print("\nB) FAILURE SPLIT per variant (only meaningful for memory systems that store facts):")
if "store_recall" in df:
    g = df.groupby("variant")
    out = pd.DataFrame({
        "n": g.size(),
        "fact stored %": (100 * g["store_recall"].apply(lambda s: (s == 1).mean())).round(1),
        "retrieved % (when stored)": (100 * g.apply(lambda x: x.loc[x["store_recall"] == 1, "RETR_HIT"].mean())).round(1),
        "empty_adds %": (100 * g["empty_adds"].sum() / g["adds"].sum().replace(0, np.nan)).round(1) if "adds" in df else np.nan,
    })
    print(out.to_string())
    print("Reading: low 'fact stored' = extraction problem; high stored but low retrieved = retrieval/cross-script problem.")
