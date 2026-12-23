"""TEST 2 (post-hoc, no LLM calls): Mem0's own search on the facts saved in the finished runs.
Put this file next to run_eval.py and run:  python cutoff_test.py --v1-data "PATH\\transmembench_v1.jsonl"

Why the stores are rebuilt: the runner deletes each story's memories before the next story, so the
saved mem0_store folders do not hold all stories. The saved facts are in predictions.jsonl, so this
script puts them back into a fresh temporary Mem0 store (infer=False = stored word for word).
It only READS results/ and writes to posthoc_cutoff_test/.

Three settings per question:
  cut_0.1 : Mem0's default, public search()
  cut_0   : lowest value Mem0 accepts, public search(threshold=0)
  no_cut  : unthresholded; Mem0 rejects values below 0, so its internal search is called with -2
Questions that ask for everything ("What do you remember about me?") never use search in the runner.
They are marked is_search=False and left out of the summary."""
import argparse
import csv
import json
import os
import shutil
import sys
import tempfile

os.environ.setdefault("MEM0_TELEMETRY", "False")
from mem0 import Memory

from tmb.embedding import embed_dim, require_prefix_free
from tmb.runner import BIG_K_BEHAVIORS
from tmb.scoring import probe_hit

G = "gemini-gemini-3.5-flash-lite__plain"
V1 = f"after__mem0__{G}__n6__%s__v1__P-memory_admission"
V2 = f"after__mem0__{G}__n3__%s__v2__S-f1d9fe"
JOBS = [("v1", V1 % "minilm_multi", "minilm_multi"), ("v1", V1 % "minilm_multi", "bge_m3"), ("v1", V1 % "bge_m3", "bge_m3"),
        ("v2", V2 % "minilm_multi", "minilm_multi"), ("v2", V2 % "minilm_multi", "bge_m3")]
SETTINGS = ["cut_0.1", "cut_0", "no_cut"]


def make_memory(retriever, folder, mock):
    if mock:
        from tmb.fakes import register_mem0_fakes
        register_mem0_fakes()
        emb, dims = {"provider": "openai", "config": {"model": "fake"}}, 384
    else:
        emb, dims = {"provider": "huggingface", "config": {"model": require_prefix_free(retriever)["name"]}}, embed_dim(retriever)
    return Memory.from_config({
        "llm": {"provider": "openai", "config": {"model": "unused", "api_key": "unused"}},  # never called
        "embedder": emb,
        "vector_store": {"provider": "qdrant", "config": {"collection_name": "tmb", "path": os.path.join(folder, "qdrant"),
                                                          "embedding_model_dims": dims, "on_disk": True}},
        "history_db_path": os.path.join(folder, "history.db")})


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def run_job(ver, run, retriever, results, insts, k, mock):
    recs = {r["instance_id"]: r for r in load(os.path.join(results, run, "predictions.jsonl"))}
    folder, rows = tempfile.mkdtemp(prefix="cutoff_"), []
    m = make_memory(retriever, folder, mock)
    for n, (iid, rec) in enumerate(recs.items(), 1):
        inst = insts[iid]
        turns = {t["turn_id"]: t["text"] for s in inst["sessions"] for t in s["turns"]}
        user_turns = [t["turn_id"] for s in inst["sessions"] for t in s["turns"] if t["speaker"] == "user"]
        gt = {p["turn_id"]: p for p in inst["ground_truth"]["probes"]}
        for user, facts in rec["store"].items():
            for f in facts:
                m.add([{"role": "user", "content": f}], user_id=f"{iid}_{user}", infer=False)
        for pr in rec["probes"]:
            p, flt = gt[pr["turn_id"]], {"user_id": f"{iid}_{pr['asker']}"}
            if "expected_answer" not in p:
                continue
            q, facts = turns[pr["turn_id"]], rec["store"].get(pr["asker"], [])
            raw = m._search_vector_store(q, dict(flt), 1000, threshold=-2, explain=True)
            gold = [r["score_details"]["semantic_score"] for r in raw if probe_hit(p, r["memory"])]
            got = {"cut_0.1": [r["memory"] for r in m.search(q, top_k=k, filters=dict(flt))["results"]],
                   "cut_0": [r["memory"] for r in m.search(q, top_k=k, filters=dict(flt), threshold=0)["results"]],
                   "no_cut": [r["memory"] for r in raw[:k]]}
            row = dict(data=ver, source_run=run, encoder=retriever, instance_id=iid, scenario_id=inst["scenario_id"], subtype=inst["subtype"],
                       variant=inst["variant"], is_search=p["expected_behavior"] not in BIG_K_BEHAVIORS,
                       store_is_final=pr["turn_id"] == user_turns[-1], n_facts=len(facts), stored=probe_hit(p, "\n".join(facts)),
                       gold_score=round(max(gold), 6) if gold else "", all_scores=" ".join(f"{r['score_details']['semantic_score']:.6f}" for r in raw),
                       live_hit=probe_hit(p, "\n".join(pr["retrieved"])),
                       same_as_live=(sorted(got["cut_0.1"]) == sorted(pr["retrieved"])) if f"__{retriever}__" in run else "")
            for s in SETTINGS:
                row["hit_" + s] = probe_hit(p, "\n".join(got[s]))
                row["wrong_" + s] = sum(not probe_hit(p, x) for x in got[s])
            rows.append(row)
        print(f"\r  {n}/{len(recs)} stories", end="", file=sys.stderr)
    print(file=sys.stderr)
    try:
        m.vector_store.client.close()
    except Exception:
        pass
    shutil.rmtree(folder, ignore_errors=True)
    return rows


def summarise(rows):
    out = []
    for key in dict.fromkeys((r["data"], r["source_run"], r["encoder"], r["variant"]) for r in rows):
        g = [r for r in rows if (r["data"], r["source_run"], r["encoder"], r["variant"]) == key and r["is_search"] and r["store_is_final"]]
        if not g:
            continue
        d = dict(data=key[0], facts_from="minilm" if "minilm" in key[1] else "bge", encoder=key[2], variant=key[3], questions=len(g), stored=sum(r["stored"] for r in g))
        for s in SETTINGS:
            d["hit_" + s] = sum(r["hit_" + s] for r in g)
        for s in SETTINGS:
            d["wrong_" + s] = sum(r["wrong_" + s] for r in g)
        c = [r["same_as_live"] for r in g if r["same_as_live"] != ""]
        d["same_as_live"] = f"{sum(c)}/{len(c)}" if c else "-"
        out.append(d)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1-data", default="data/transmembench_v1.jsonl")
    ap.add_argument("--v2-data", default="data/transmembench_v2.jsonl")
    ap.add_argument("--results", default="results")
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--out", default="posthoc_cutoff_test")
    ap.add_argument("--mock", action="store_true", help="wiring check only, fake encoder")
    a = ap.parse_args()
    data, rows = {"v1": a.v1_data, "v2": a.v2_data}, []
    for ver, run, enc in JOBS:
        if not os.path.exists(os.path.join(a.results, run, "predictions.jsonl")) or not os.path.exists(data[ver]):
            print(f"SKIPPED {ver} {enc}: cannot find {os.path.join(a.results, run)} or {data[ver]}")
            continue
        print(f"{ver}: saved facts from {'MiniLM' if 'minilm' in run else 'BGE-M3'} run, searched with {enc}")
        rows += run_job(ver, run, enc, a.results, {r["instance_id"]: r for r in load(data[ver])}, a.k, a.mock)
    if not rows:
        raise SystemExit("Nothing ran. Check --results and --v1-data.")
    os.makedirs(a.out, exist_ok=True)
    summ = summarise(rows)
    for name, t in (("rows.csv", rows), ("summary.csv", summ)):
        with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(t[0]))
            w.writeheader()
            w.writerows(t)
    cols = list(summ[0])
    wid = {c: max(len(c), *(len(str(r[c])) for r in summ)) for c in cols}
    for r in [dict(zip(cols, cols))] + summ:
        print("  ".join(str(r[c]).ljust(wid[c]) for c in cols))
    print(f"\nSaved to {a.out}. Send me both files.")
