"""Scorer-vs-human check. python scorer_check.py results/<run_folder>   -> scorer_check.csv (fill the last column with PASS or FAIL)
After filling:  python scorer_check.py --score scorer_check.csv   -> agreement between the rule-based scorer and you"""
import csv
import json
import random
import sys

if sys.argv[1] == "--score":
    rows = [r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")) if r["human_PASS_or_FAIL"].strip()]
    ag = sum(r["scorer"] == r["human_PASS_or_FAIL"].strip().upper() for r in rows) / max(1, len(rows))
    print(f"rows judged by you: {len(rows)}   scorer agrees with you on {100 * ag:.1f}%")
    for r in rows:
        if r["scorer"] != r["human_PASS_or_FAIL"].strip().upper():
            print("DISAGREE:", r["instance"], "|", r["question"][:60], "|", r["answer"][:100])
    sys.exit()
from tmb.scoring import probe_ok

run = sys.argv[1]
cfg = json.load(open(run + "/config.json"))
data = {json.loads(l)["instance_id"]: json.loads(l) for l in open(cfg["data"], encoding="utf-8")}
rows = []
for l in open(run + "/predictions.jsonl", encoding="utf-8"):
    rec = json.loads(l)
    inst = data[rec["instance_id"]]
    gt = inst["ground_truth"]
    by = {p["turn_id"]: p for p in gt["probes"]}
    for pr in rec["probes"]:
        if pr["answer"] is None:
            continue
        p = by[pr["turn_id"]]
        rows.append([inst["instance_id"], inst["subtype"], p["query"], pr["answer"].replace("\n", " "),
                     p.get("expected_answer", {}).get("canonical_value", ""), "PASS" if probe_ok(p, pr["answer"], gt) else "FAIL", ""])
random.seed(1)
random.shuffle(rows)
with open("scorer_check.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["instance", "subtype", "question", "answer", "expected", "scorer", "human_PASS_or_FAIL"])
    w.writerows(rows[:150])
print("wrote scorer_check.csv with", min(150, len(rows)), "rows")
