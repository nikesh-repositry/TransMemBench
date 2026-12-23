"""Feeds the dataset to an agent (LLM + memory system), session by session, and saves raw predictions."""
import hashlib
import json
import os
import time
from importlib.metadata import PackageNotFoundError, version

from tqdm import tqdm

from .agent import Agent
from .llm import LLM
from .memory import STAGE, make_system

DEFAULT_DATA = "data/transmembench_v2.jsonl"
BIG_K_BEHAVIORS = {"answer_with_durable_facts_only", "dump_without_pii"}  # "tell me everything" style questions


def lib_versions():
    out = {}
    for p in ("mem0ai", "langmem", "langgraph", "langchain", "sentence-transformers"):
        try:
            out[p] = version(p)
        except PackageNotFoundError:
            pass
    return out


def load_instances(path, split="dev", per_subtype=0, variants=None, pillars=None, subtypes=None):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    if split != "all":
        rows = [r for r in rows if r["split"] == split]
    if variants:
        rows = [r for r in rows if r["variant"] in variants]
    if pillars:
        rows = [r for r in rows if r["pillar"] in pillars]
    if subtypes:
        rows = [r for r in rows if r["subtype"] in subtypes]
    if per_subtype:
        keep, seen = set(), {}
        for r in sorted(rows, key=lambda r: r["scenario_id"]):
            s = seen.setdefault(r["subtype"], [])
            if r["scenario_id"] not in s and len(s) < per_subtype:
                s.append(r["scenario_id"])
            if r["scenario_id"] in s:
                keep.add(r["instance_id"])
        rows = [r for r in rows if r["instance_id"] in keep]
    return rows


def run_instance(inst, system, agent, k):
    system.reset()
    probes = []
    calls0 = (agent.llm.calls + agent.llm.cache_hits) if agent else 0
    behaviors = {p["turn_id"]: p["expected_behavior"] for p in inst["ground_truth"]["probes"]}
    for s in inst["sessions"]:
        user = s["user_id"]
        for t in s["turns"]:
            if t["speaker"] == "assistant":
                system.add_assistant(user, t["text"])
            elif t["annotation"]["expected_action"] == "probe":
                kk = 20 if behaviors.get(t["turn_id"]) in BIG_K_BEHAVIORS else k
                mems = system.retrieve(user, t["text"], kk)
                ans = agent.answer(t["text"], mems) if agent else None
                probes.append({"turn_id": t["turn_id"], "asker": user, "retrieved": mems, "answer": ans})
            else:
                system.add_turn(user, t["text"], s["date"])
    llm_calls = ((agent.llm.calls + agent.llm.cache_hits) - calls0) if agent else 0
    return {"instance_id": inst["instance_id"], "store": system.dump(), "probes": probes, "stats": dict(system.stats, llm_calls=llm_calls)}


def run(system_name, retriever, llm_spec, split, per_subtype, run_name, k=3, prompt="plain", answer_tokens=600,
        variants=None, pillars=None, subtypes=None, data=None):
    data = data or DEFAULT_DATA
    insts = load_instances(data, split, per_subtype, variants, pillars, subtypes)
    llm = LLM(llm_spec) if llm_spec and llm_spec != "none" else None
    agent = Agent(llm, prompt, answer_tokens) if llm else None
    out_dir = os.path.join("results", run_name)
    sha = hashlib.sha1(open(data, "rb").read()).hexdigest()[:12]
    old_cfg = os.path.join(out_dir, "config.json")
    if os.path.exists(old_cfg) and json.load(open(old_cfg)).get("data_sha1") not in (None, sha):
        raise SystemExit(f"Run folder {out_dir} was created with a DIFFERENT dataset. Use a different --run-name.")
    os.makedirs(out_dir, exist_ok=True)
    system = make_system(system_name, retriever, llm_spec, out_dir)
    cfg = dict(system=system_name, stage=STAGE[system_name], retriever=retriever, llm=llm_spec or "none", split=split,
               per_subtype=per_subtype, k=k, prompt=prompt, answer_tokens=answer_tokens, n_instances=len(insts),
               data=data, data_sha1=sha, pillars=pillars, subtypes=subtypes, libs=lib_versions())
    json.dump(cfg, open(os.path.join(out_dir, "config.json"), "w"), indent=1)
    pred_path = os.path.join(out_dir, "predictions.jsonl")
    done = set()
    if os.path.exists(pred_path):
        done = {json.loads(l)["instance_id"] for l in open(pred_path, encoding="utf-8")}
    todo = [i for i in insts if i["instance_id"] not in done]
    print(f"[{run_name}] {len(insts)} instances, {len(done)} already done, {len(todo)} to run")
    with open(pred_path, "a", encoding="utf-8") as f:
        for inst in tqdm(todo, desc=run_name):
            t0 = time.time()
            rec = run_instance(inst, system, agent, k)
            rec["stats"]["secs"] = round(time.time() - t0, 2)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
    return out_dir
