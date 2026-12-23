"""OFFLINE embedder replay: does the embedding model find the right memory for queries in each language?
It re-uses the memories a finished Mem0/LangMem run actually stored and swaps ONLY the embedder. No API calls, CPU only.
python embedder_probe.py --run results/<run_folder> --embedders minilm_multi,minilm_en,bge_m3,e5_base
Columns: stored = the fact is in memory at all (extraction ok); hit@k|stored = retrieval success when the fact IS stored.
Low hit@k|stored for Hinglish but high for Hindi/English = a script/embedding problem, not an extraction problem.
(e5 models are handled correctly here with query/passage prefixes; they cannot be used inside Mem0/LangMem.)"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

from tmb.textnorm import has_any

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True, help="a results/<run_folder> of a Mem0 or LangMem run")
ap.add_argument("--embedders", default="minilm_multi,minilm_en")
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--threshold", type=float, default=0.1, help="Mem0's default similarity cut-off")
ap.add_argument("--mock", action="store_true", help="tiny fake embedder, only to test the script offline")
a = ap.parse_args()

cfg = json.load(open(os.path.join(a.run, "config.json")))
insts = {}
for l in open(cfg["data"], encoding="utf-8"):
    r = json.loads(l)
    insts[r["instance_id"]] = r
recs = [json.loads(l) for l in open(os.path.join(a.run, "predictions.jsonl"), encoding="utf-8")]


class MockEmb:
    def encode(self, texts, kind="doc"):
        from tmb.fakes import bow_vec
        return np.array([bow_vec(t) for t in texts])


def boot(vals, clusters, n=3000, seed=5):
    s = pd.Series(vals).groupby(pd.Series(clusters)).agg(["sum", "count"])
    idx = np.random.default_rng(seed).integers(0, len(s), (n, len(s)))
    b = s["sum"].to_numpy()[idx].sum(1) / s["count"].to_numpy()[idx].sum(1)
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


rows = []
for key in [k for k in a.embedders.split(",") if k]:
    if a.mock:
        emb = MockEmb()
    else:
        from tmb.embedding import Embedder
        emb = Embedder(key)
    for rec in recs:
        inst = insts[rec["instance_id"]]
        turns = {t["turn_id"]: t for s in inst["sessions"] for t in s["turns"]}
        by = {p["turn_id"]: p for p in inst["ground_truth"]["probes"]}
        for pr in rec["probes"]:
            p = by[pr["turn_id"]]
            if "expected_answer" not in p:
                continue
            mems = rec["store"].get(pr["asker"], [])
            correct = [has_any(m, p["expected_answer"]["answer_forms"]) for m in mems]
            row = dict(embedder=key, variant=inst["variant"], scenario=inst["scenario_id"], stored=any(correct), hit=False, best=np.nan)
            if mems:
                sims = emb.encode(mems, "doc") @ emb.encode([turns[pr["turn_id"]]["text"]], "query")[0]
                row["hit"] = any(correct[i] for i in np.argsort(-sims)[: a.k])
                row["best"] = max((sims[i] for i, c in enumerate(correct) if c), default=np.nan)
            rows.append(row)
df = pd.DataFrame(rows)
if df.empty:
    raise SystemExit("No answer-type probes found in this run.")
VARS = ["english", "hindi", "hinglish", "code_mixed"]
out = []
for (key, var), g in df.groupby(["embedder", "variant"]):
    st = g[g["stored"]]
    out.append(dict(embedder=key, variant=var, n=len(g), **{"stored %": round(100 * g["stored"].mean(), 1),
                    f"hit@{a.k} % (all)": round(100 * g["hit"].mean(), 1),
                    f"hit@{a.k} % | stored": round(100 * st["hit"].mean(), 1) if len(st) else np.nan,
                    "mean best sim | stored": round(st["best"].mean(), 3) if len(st) else np.nan,
                    f"% best sim >= {a.threshold} | stored": round(100 * (st["best"] >= a.threshold).mean(), 1) if len(st) else np.nan}))
res = pd.DataFrame(out)
res["_v"] = res["variant"].map({v: i for i, v in enumerate(VARS)})
res = res.sort_values(["embedder", "_v"]).drop(columns="_v")
print(f"\nrun={os.path.basename(a.run.rstrip('/\\\\'))} system={cfg['system']} llm={cfg['llm']} data={os.path.basename(cfg['data'])}\n")
print(res.to_string(index=False))

print("\nPaired gap in hit@k | stored (variant minus English), percentage points, 95% CI over scenarios:")
gaps = []
for key, g in df[df["stored"]].groupby("embedder"):
    p = g.pivot_table(index="scenario", columns="variant", values="hit", aggfunc="mean")
    for v in ("hindi", "hinglish", "code_mixed"):
        if "english" in p and v in p:
            d = (p[v] - p["english"]).dropna()
            if len(d):
                lo, hi = boot(d.to_numpy(), d.index)
                gaps.append(dict(embedder=key, variant=v, n_scenarios=len(d), gap_pp=f"{100 * d.mean():+.1f}", CI=f"[{100 * lo:+.1f}, {100 * hi:+.1f}]"))
print(pd.DataFrame(gaps).to_string(index=False) if gaps else "(not enough paired data)")
os.makedirs("results", exist_ok=True)
res.to_csv(f"results/embedder_probe_{os.path.basename(a.run.rstrip('/\\\\'))}.csv", index=False)
