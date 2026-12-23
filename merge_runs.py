"""Re-use finished instances of an earlier run (saves API quota).
python merge_runs.py results/<small_run_folder> results/<big_run_folder>
Copies every instance the big run does not have yet. Only valid when BOTH runs used the same system, model, embedder, prompt and dataset."""
import json
import os
import sys

src, dst = sys.argv[1], sys.argv[2]
KEYS = ("system", "retriever", "llm", "prompt", "k", "split", "answer_tokens", "data_sha1")
cfg = lambda d: {k: v for k, v in json.load(open(os.path.join(d, "config.json"))).items() if k in KEYS}  # noqa: E731
if cfg(src) != cfg(dst):
    raise SystemExit(f"Refusing: the two runs have different settings:\n {cfg(src)}\n {cfg(dst)}")
p_dst = os.path.join(dst, "predictions.jsonl")
have = {json.loads(l)["instance_id"] for l in open(p_dst, encoding="utf-8")} if os.path.exists(p_dst) else set()
added = 0
with open(p_dst, "a", encoding="utf-8") as f:
    for l in open(os.path.join(src, "predictions.jsonl"), encoding="utf-8"):
        if json.loads(l)["instance_id"] not in have:
            f.write(l if l.endswith("\n") else l + "\n")
            added += 1
print(f"copied {added} instances; {len(have)} were already there")
