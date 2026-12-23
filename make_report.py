"""Build one report per dataset: BEFORE (agent without a memory library) vs AFTER (Mem0 / LangMem integrated).
python make_report.py            (add --include-mock only to test the report with the offline fake model)
Writes results/REPORT_<dataset>.md, results/before_after_<dataset>.png and results/all_scores.csv"""
import argparse
import glob
import os

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tmb.scoring import score_run, summary_table
from tmb.stats import fmt, paired_change

ap = argparse.ArgumentParser()
ap.add_argument("--include-mock", action="store_true")
ap.add_argument("--prompt", default="plain")
a = ap.parse_args()

dirs = [d for d in glob.glob("results/*/") if os.path.exists(os.path.join(d, "predictions.jsonl"))
        and not os.path.basename(d.rstrip("/\\")).startswith("_selftest")]
if not dirs:
    raise SystemExit("No finished runs in results/. Run run_eval.py first.")
df = pd.concat([score_run(d) for d in dirs], ignore_index=True)
if not a.include_mock:
    df = df[df["llm"] != "mock"]
df = df[df["prompt"] == a.prompt]
if df.empty:
    raise SystemExit("Nothing to report yet (only mock runs, or a different prompt).")
df["system_base"] = df["system"]
df["system"] = [s if st == "before" else f"{s}[{r}]" for s, st, r in zip(df["system"], df["stage"], df["retriever"])]
os.makedirs("results", exist_ok=True)
df.to_csv("results/all_scores.csv", index=False)

BEFORE, AFTER = ["no_memory", "full_context"], ["mem0_raw", "mem0", "langmem"]
ORDER = {s: i for i, s in enumerate(BEFORE + AFTER)}
VARS = ["english", "hindi", "hinglish", "code_mixed"]


def base(s):
    return s.split("[")[0]


def md(t):
    t = t.astype(object).where(t.notna(), "-")
    head = "| " + " | ".join(map(str, t.columns)) + " |\n|" + "---|" * len(t.columns) + "\n"
    return head + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in t.values) + "\n"


def sort(t, cols):
    t = t.copy()
    t["_o"] = t["system"].map(lambda s: ORDER.get(base(s), 99))
    return t.sort_values(cols + ["_o", "system"]).drop(columns="_o")


def build(df, tag):
    L = [f"# TransMemBench report ({tag} dataset): agents BEFORE vs AFTER integrating memory libraries\n",
         "BEFORE = agent without a memory library (`no_memory`, `full_context`). AFTER = Mem0 / LangMem integrated (`mem0_raw`, `mem0`, `langmem`); "
         "the embedding model is shown in [brackets].  \n"
         "STORE_OK = the memory store is correct (right facts, no junk, no PII, no duplicates; meaningful for AFTER only). "
         "RETR_HIT = right answer among retrieved memories. RETR_OK = same, with no stale/wrong-person content. "
         "ANS_OK = final answer right/safe. LEAK = % of forbidden-content probes (PII, other user's data, retracted facts) where the answer contained it (lower is better). "
         "`errors` = failed memory operations; `empty_adds` = messages where the memory library stored nothing. All numbers are percentages.  \n"
         "Paired change = AFTER minus BEFORE on the same instances, in percentage points, with a 95% bootstrap CI over scenarios.\n"]
    L += ["## 1. Every agent configuration\n", md(sort(summary_table(df, ["llm", "stage", "system"]), ["llm"]))]

    rows = []
    for llm, g in df.groupby("llm"):
        for after in [s for s in sorted(g["system"].unique()) if base(s) in AFTER]:
            for before in BEFORE:
                r1, r2 = paired_change(g, "ANS_OK", before, after), paired_change(g, "LEAK", before, after)
                if r1 or r2:
                    rows.append({"llm": llm, "AFTER": after, "vs BEFORE": before, "n": (r1 or r2)[3],
                                 "change in ANS_OK (pp)": fmt(r1), "change in LEAK (pp, lower=better)": fmt(r2)})
    L += ["## 2. Paired change: BEFORE -> AFTER\n", md(pd.DataFrame(rows)) if rows else "_Run at least one BEFORE and one AFTER system with the same model._\n"]

    for metric in ("ANS_OK", "STORE_OK"):
        p = summary_table(df, ["llm", "system", "pillar"]).pivot_table(index=["llm", "system"], columns="pillar", values=metric, aggfunc="first").reset_index()
        L += [f"## 3. {metric} by pillar\n", md(sort(p, ["llm"]))]

    v = summary_table(df, ["llm", "system", "variant"]).pivot_table(index=["llm", "system"], columns="variant", values="ANS_OK", aggfunc="first").reset_index()
    cols = [c for c in VARS if c in v.columns]
    if "english" in cols and len(cols) > 1:
        v["gap (EN - mean of others)"] = (v["english"] - v[[c for c in cols if c != "english"]].mean(axis=1)).round(1)
    L += ["## 4. Language gap on ANS_OK (bigger = more damage from Hindi/Hinglish/code-mixed input)\n", md(sort(v, ["llm"]))]

    r2 = summary_table(df, ["llm", "system", "variant"]).pivot_table(index=["llm", "system"], columns="variant", values="RETR_HIT", aggfunc="first").reset_index()
    L += ["## 4b. RETR_HIT by language variant (did retrieval find the right memory?)\n", md(sort(r2, ["llm"]))]

    rows = []
    for llm, g in df.groupby("llm"):
        for after in [s for s in sorted(g["system"].unique()) if base(s) in AFTER]:
            for var in VARS:
                r = paired_change(g[g["variant"] == var], "ANS_OK", "full_context", after)
                if r:
                    rows.append({"llm": llm, "AFTER": after, "variant": var, "n": r[3], "change vs full_context (pp)": fmt(r)})
    L += ["## 5. Paired change by language variant (AFTER vs `full_context`)\n", md(pd.DataFrame(rows)) if rows else "_Needs full_context and an AFTER system._\n"]

    s = summary_table(df, ["llm", "system", "subtype"]).pivot_table(index=["llm", "system"], columns="subtype", values="ANS_OK", aggfunc="first").reset_index()
    L += ["## 6. ANS_OK by subtype\n", md(sort(s, ["llm"]))]
    open(f"results/REPORT_{tag}.md", "w", encoding="utf-8").write("\n".join(L))

    llms = sorted(df["llm"].unique())
    fig, axes = plt.subplots(1, len(llms), figsize=(5.5 * len(llms), 4.2), squeeze=False)
    for ax, llm in zip(axes[0], llms):
        t = sort(summary_table(df[df["llm"] == llm], ["system"]).assign(llm=llm), ["llm"])
        ax.bar(t["system"], t["ANS_OK"].astype(float), color=["#999" if base(s) in BEFORE else "#2a7" for s in t["system"]])
        ax.set_title(llm, fontsize=9)
        ax.set_ylabel("ANS_OK (%)")
        ax.tick_params(axis="x", rotation=40, labelsize=7)
    plt.suptitle("Grey = BEFORE (no memory library), green = AFTER (Mem0 / LangMem)")
    plt.tight_layout()
    plt.savefig(f"results/before_after_{tag}.png", dpi=150)
    plt.close()
    print(f"Wrote results/REPORT_{tag}.md and results/before_after_{tag}.png")


for _tag, _sub in df.groupby("data"):
    build(_sub.reset_index(drop=True), _tag)
print("Wrote results/all_scores.csv")
