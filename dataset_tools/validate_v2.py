# -*- coding: utf-8 -*-
"""Validate TransMemBench JSONL: balance, schema, script purity, cross-variant equivalence."""
import json, re, sys
from collections import Counter, defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else "data/transmembench_v2.jsonl"
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
DEV = re.compile(r"[\u0900-\u097F]")
LAT = re.compile(r"[A-Za-z]")
errs = []

def err(m):
    errs.append(m)

ids = [r["instance_id"] for r in rows]
if len(set(ids)) != len(ids):
    err("duplicate instance_id")
cnt = Counter((r["pillar"], r["variant"]) for r in rows)
if len(set(cnt.values())) != 1 or len(cnt) != 12:
    err(f"unbalanced pillar x variant: {cnt}")
sub = Counter((r["pillar"], r["subtype"], r["variant"]) for r in rows)
if len(set(sub.values())) != 1:
    err("unbalanced subtype x variant")

by_sc = defaultdict(list)
for r in rows:
    by_sc[r["scenario_id"]].append(r)
    if len(r["sessions"]) < 2:
        err(f"{r['instance_id']}: <2 sessions")
    turn_ids = {t["turn_id"] for s in r["sessions"] for t in s["turns"]}
    utext = []
    for s in r["sessions"]:
        for t in s["turns"]:
            if "{" in t["text"] or "}" in t["text"]:
                err(f"{r['instance_id']} unresolved brace: {t['text']}")
            utext.append(t["text"])
    for p in r["ground_truth"]["probes"]:
        if p["turn_id"] not in turn_ids:
            err(f"{r['instance_id']} probe turn missing")
    blob = " ".join(utext)
    v = r["variant"]
    if v in ("english", "hinglish") and DEV.search(blob):
        err(f"{r['instance_id']} Devanagari in {v}: {blob[:80]}")
    if v == "hindi":
        d, l = len(DEV.findall(blob)), len(LAT.findall(blob))
        if d < 0.45 * (d + l):
            err(f"{r['instance_id']} hindi variant too Latin ({d}/{d+l})")
    if v == "code_mixed" and not (DEV.search(blob) and LAT.search(blob)):
        err(f"{r['instance_id']} code_mixed lacks both scripts")
    if v == "hinglish" and not LAT.search(blob):
        err(f"{r['instance_id']} hinglish lacks Latin")

for sid, grp in by_sc.items():
    if len(grp) != 4 or {g["variant"] for g in grp} != {"english", "hindi", "hinglish", "code_mixed"}:
        err(f"{sid}: not 4 variants")
    if len({g["meta"]["canonical_signature"] for g in grp}) != 1:
        err(f"{sid}: variants not semantically equivalent")
    if len({g["split"] for g in grp}) != 1:
        err(f"{sid}: split mismatch")

# surface diversity
uniq_user_texts = len({t["text"] for r in rows for s in r["sessions"] for t in s["turns"] if t["speaker"] == "user"})
tot_user = sum(1 for r in rows for s in r["sessions"] for t in s["turns"] if t["speaker"] == "user")
sp = Counter(r["split"] for r in rows)
print("instances:", len(rows), "| scenarios:", len(by_sc), "| splits:", dict(sp))
print("per pillar x variant:", set(cnt.values()), "| per subtype x variant:", set(sub.values()))
print(f"user turns: {tot_user}, unique texts: {uniq_user_texts}")
print("sessions per instance:", Counter(len(r["sessions"]) for r in rows))
print("ERRORS:", len(errs))
for e in errs[:25]:
    print(" -", e)
sys.exit(1 if errs else 0)
