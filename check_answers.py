"""Look inside the agent's answers.
python check_answers.py                          -> counts empty answers for every run
python check_answers.py update_chain             -> also shows 4 failing answers of that subtype per run
"""
import glob
import json
import sys

from tmb.scoring import probe_ok

sys.stdout.reconfigure(encoding="utf-8")
_cache = {}


def dataset(path):
    if path not in _cache:
        _cache[path] = {json.loads(l)["instance_id"]: json.loads(l) for l in open(path, encoding="utf-8")}
    return _cache[path]


want = sys.argv[1] if len(sys.argv) > 1 else None
for p in sorted(glob.glob("results/*/predictions.jsonl")):
    rows = [json.loads(l) for l in open(p, encoding="utf-8")]
    data = dataset(json.load(open(p.replace("predictions.jsonl", "config.json")))["data"])
    ans = [pr["answer"] for r in rows for pr in r["probes"] if pr["answer"] is not None]
    print(f"\n{p}\n  answers={len(ans)}  EMPTY={sum(1 for a in ans if not a.strip())}")
    if not want:
        continue
    shown = 0
    for r in rows:
        inst = data[r["instance_id"]]
        if inst["subtype"] != want:
            continue
        gt = inst["ground_truth"]
        by = {q["turn_id"]: q for q in gt["probes"]}
        for pr in r["probes"]:
            q = by[pr["turn_id"]]
            if pr["answer"] is not None and not probe_ok(q, pr["answer"], gt) and shown < 4:
                shown += 1
                print("  FAIL", inst["instance_id"])
                print("   Q:", q["query"])
                print("   A:", (pr["answer"] or "<EMPTY>")[:300])
                print("   expected:", q.get("expected_answer", {}).get("canonical_value"), "| must NOT contain:", q.get("must_not_answer_with"))
