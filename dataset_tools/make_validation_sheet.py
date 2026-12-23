# -*- coding: utf-8 -*-
"""Make a spreadsheet for NATIVE-SPEAKER review of the dataset (Phase 1 of the plan).
python dataset_tools/make_validation_sheet.py --n 30        -> data/validation_sheet.csv
Give the sheet to 2 annotators (each fills the 3 rating columns), then run  python dataset_tools/agreement.py a.csv b.csv"""
import argparse
import csv
import json
import random
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/transmembench_v2.jsonl")
ap.add_argument("--n", type=int, default=30, help="number of scenarios (each has 4 language variants)")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--out", default="data/validation_sheet.csv")
a = ap.parse_args()

by_sc = defaultdict(list)
by_sub = defaultdict(set)
for l in open(a.data, encoding="utf-8"):
    r = json.loads(l)
    by_sc[r["scenario_id"]].append(r)
    by_sub[r["subtype"]].add(r["scenario_id"])
rng = random.Random(a.seed)
per = max(1, a.n // len(by_sub))
pick = [s for sub in sorted(by_sub) for s in rng.sample(sorted(by_sub[sub]), min(per, len(by_sub[sub])))]
ORDER = {"english": 0, "hindi": 1, "hinglish": 2, "code_mixed": 3}
rows = 0
with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["scenario_id", "subtype", "variant", "session", "turn_id", "speaker", "text",
                "natural_1to5 (would a real person write this?)", "same_meaning_as_English (Y/N)", "comment"])
    for sid in pick:
        for r in sorted(by_sc[sid], key=lambda r: ORDER[r["variant"]]):
            for s in r["sessions"]:
                for t in s["turns"]:
                    if t["speaker"] == "user":
                        w.writerow([sid, r["subtype"], r["variant"], s["session_id"], t["turn_id"], "user", t["text"], "", "", ""])
                        rows += 1
print(f"wrote {a.out}: {len(pick)} scenarios, {rows} user messages to rate")
