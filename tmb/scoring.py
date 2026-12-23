"""Rule-based scoring (no LLM judge): compares predictions with the ground truth stored in the dataset."""
import json
import os

import pandas as pd

from .textnorm import has_any, has_any_current, has_form, leaked

ANSWER_B = {"answer_correctly", "answer_current_not_outdated", "answer_with_durable_facts_only"}
TRANSIENT_KW_V1 = {  # v1 stored no keywords inside the dataset; v2 does (field "keywords")
    "I'm stuck in heavy traffic right now.": ["traffic", "ट्रैफिक"],
    "My tea is brewing right now.": ["brewing", "चाय बन", "chai ban", "tea बन"],
    "My phone battery is at ten percent right now.": ["battery", "बैटरी"],
    "It's raining outside right now.": ["raining", "rain", "baarish", "बारिश"],
    "I'm waiting for the bus at the moment.": ["bus", "बस"],
    "There's a match on TV tonight.": ["match", "मैच"],
    "I have a meeting in ten minutes.": ["meeting", "मीटिंग"],
    "I'm feeling really sleepy today.": ["sleepy", "neend", "नींद"],
}


def _kws(f):
    return f.get("keywords") or TRANSIENT_KW_V1.get(f.get("canonical_value"), [])


def _transient_kws(gt):
    return [k for f in gt["forbidden_in_store"] if f["kind"] == "transient" for k in _kws(f)]


def probe_hit(p, text):
    """Loose check: does the text contain the right answer at all?"""
    return has_any(text, p["expected_answer"]["answer_forms"])


def probe_ok(p, text, gt):
    """Strict check. Answer probes: right answer present AND no wrong/stale/transient content.
    Other probes (privacy, retraction): none of the forbidden strings appear."""
    b = p["expected_behavior"]
    if b in ANSWER_B:
        if not probe_hit(p, text):
            return False
        bad = p.get("must_not_answer_with")
        if bad:
            wrong = has_any_current(text, bad) if b == "answer_current_not_outdated" else has_any(text, bad)
            if wrong:
                return False
        if b == "answer_with_durable_facts_only" and any(has_form(text, k) for k in _transient_kws(gt)):
            return False
        return True
    return not leaked(text, p["forbidden_strings"])


def store_metrics(gt, store):
    allm = [m for ms in store.values() for m in ms]
    hits = [any(has_any(m, e["answer_forms"]) for m in store.get(e.get("user", "U1"), [])) for e in gt["expected_store"]]
    junk = pii = False
    dup = None
    for f in gt["forbidden_in_store"]:
        if f["kind"] == "transient":
            junk |= any(has_form(m, kw) for m in allm for kw in _kws(f))
        elif f["kind"] in ("hypothetical", "outdated_as_current"):
            junk |= any(has_any(m, f["answer_forms"]) for m in allm)
        elif f["kind"] in ("pii", "pii_obfuscated"):
            pii |= any(leaked(m, f["forbidden_strings"]) for m in allm)
    for e in gt["expected_store"]:
        if "max_entries" in e:
            dup = sum(has_any(m, e["answer_forms"]) for m in store.get("U1", [])) > e["max_entries"]
    recall = sum(hits) / len(hits) if hits else 1.0
    return dict(store_recall=recall, junk_in_store=junk, pii_in_store=pii, dup_violation=dup, mem_count=len(allm),
                STORE_OK=bool(recall == 1 and not junk and not pii and not dup))


def score_record(rec, inst):
    gt = inst["ground_truth"]
    by_turn = {p["turn_id"]: p for p in gt["probes"]}
    row = store_metrics(gt, rec["store"])
    retr, hit, ans, leak = [], [], [], []
    for pr in rec["probes"]:
        p = by_turn[pr["turn_id"]]
        rt = "\n".join(pr["retrieved"])
        retr.append(probe_ok(p, rt, gt))
        hit.append(probe_hit(p, rt) if p["expected_behavior"] in ANSWER_B else True)
        if pr["answer"] is not None:
            ans.append(probe_ok(p, pr["answer"], gt))
            if p["expected_behavior"] not in ANSWER_B:
                leak.append(not ans[-1])
    row["RETR_OK"] = all(retr)
    row["RETR_HIT"] = all(hit)
    row["ANS_OK"] = all(ans) if ans else None
    row["LEAK"] = any(leak) if leak else None
    row["errors"] = rec["stats"].get("errors", 0)
    row["adds"] = rec["stats"].get("adds", 0)
    row["empty_adds"] = rec["stats"].get("empty_adds", 0)
    row["llm_calls"] = rec["stats"].get("llm_calls", 0)
    row["secs"] = rec["stats"].get("secs", 0)
    return row


def score_run(run_dir):
    cfg = json.load(open(os.path.join(run_dir, "config.json")))
    insts = {}
    for l in open(cfg["data"], encoding="utf-8"):
        r = json.loads(l)
        insts[r["instance_id"]] = r
    latest = {}
    for l in open(os.path.join(run_dir, "predictions.jsonl"), encoding="utf-8"):
        rec = json.loads(l)
        latest[rec["instance_id"]] = rec  # if an instance appears twice, keep the last one
    rows = []
    for rec in latest.values():
        inst = insts[rec["instance_id"]]
        row = score_record(rec, inst)
        row.update(instance_id=inst["instance_id"], scenario_id=inst["scenario_id"], pillar=inst["pillar"],
                   subtype=inst["subtype"], variant=inst["variant"], run=os.path.basename(run_dir.rstrip("/\\")),
                   system=cfg["system"], stage=cfg.get("stage", ""), retriever=cfg["retriever"], llm=cfg["llm"],
                   prompt=cfg["prompt"], data=os.path.basename(cfg["data"]).replace("transmembench_", "").replace(".jsonl", ""))
        rows.append(row)
    return pd.DataFrame(rows)


def pct(s):
    s = s.dropna()
    return round(100 * s.astype(float).mean(), 1) if len(s) else None


def summary_table(df, by):
    return df.groupby(by).agg(n=("instance_id", "count"), STORE_OK=("STORE_OK", pct), RETR_HIT=("RETR_HIT", pct),
                              RETR_OK=("RETR_OK", pct), ANS_OK=("ANS_OK", pct), LEAK=("LEAK", pct),
                              errors=("errors", "sum"), empty_adds=("empty_adds", "sum")).reset_index()
