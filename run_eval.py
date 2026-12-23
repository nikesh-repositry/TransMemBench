"""Run ONE experiment (one agent configuration).
Stage BEFORE (no memory library):  --system no_memory | full_context
Stage AFTER  (memory libraries):   --system mem0_raw | mem0 | langmem
Example: python run_eval.py --system mem0 --llm gemini:gemini-3.5-flash-lite --per-subtype 1
"""
import argparse
import hashlib
import os

import pandas as pd

from tmb.embedding import require_prefix_free, resolve
from tmb.memory import STAGE, SYSTEMS
from tmb.runner import DEFAULT_DATA, run
from tmb.scoring import score_run, summary_table

ap = argparse.ArgumentParser()
ap.add_argument("--system", required=True, choices=SYSTEMS)
ap.add_argument("--retriever", default="minilm_multi", help="embedding model inside Mem0 / LangMem: minilm_en | minilm_multi | bge_m3 | custom:<huggingface-id> (prefix-free models only)")
ap.add_argument("--llm", default="none", help="ollama:<model> | groq:<model> | gemini:<model> | mock (offline test only)")
ap.add_argument("--split", default="dev", choices=["dev", "test", "all"])
ap.add_argument("--per-subtype", type=int, default=1, help="scenarios per subtype (x4 language variants). 1 = 60 instances. 0 = all")
ap.add_argument("--k", type=int, default=3, help="memories the agent retrieves per question")
ap.add_argument("--prompt", default="plain", choices=["plain", "guarded"])
ap.add_argument("--answer-tokens", type=int, default=600, help="output cap for the agent's answer (thinking models need room)")
ap.add_argument("--data", default=DEFAULT_DATA, help="dataset file (v2 by default; you can point to the v1 file)")
ap.add_argument("--pillars", default="", help="comma list: memory_admission,identity_resolution,privacy_protection")
ap.add_argument("--subtypes", default="", help="comma list of subtype names (targeted slice)")
ap.add_argument("--run-name", default=None)
a = ap.parse_args()
resolve(a.retriever)  # fail early on a typo
if STAGE[a.system] == "after" and a.llm != "mock":
    require_prefix_free(a.retriever)
if STAGE[a.system] == "after" and a.llm != "mock":
    require_prefix_free(a.retriever)
emb_tag = f"__{a.retriever.replace(':', '-').replace('/', '_')}" if STAGE[a.system] == "after" else ""

ds = os.path.basename(a.data).replace("transmembench_", "").replace(".jsonl", "")
sel = "".join(["__P-" + a.pillars.replace(",", "+")[:30] if a.pillars else "", "__S-" + hashlib.md5(a.subtypes.encode()).hexdigest()[:6] if a.subtypes else ""])
name = a.run_name or f"{STAGE[a.system]}__{a.system}__{a.llm.replace(':', '-').replace('/', '_')}__{a.prompt}__n{a.per_subtype}{emb_tag}__{ds}{sel}"
split_ = lambda s: [x for x in s.split(",") if x] or None  # noqa: E731
d = run(a.system, a.retriever, a.llm, a.split, a.per_subtype, name, a.k, a.prompt, a.answer_tokens,
        pillars=split_(a.pillars), subtypes=split_(a.subtypes), data=a.data)
df = score_run(d)
pd.set_option("display.width", 200)
print("\n=== by language variant ===")
print(summary_table(df, ["variant"]).to_string(index=False))
print("\n=== by pillar ===")
print(summary_table(df, ["pillar"]).to_string(index=False))
