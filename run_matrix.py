"""Run a preset of agent configurations one after another (resumable).
python run_matrix.py before_gemini            # BEFORE stage: agent without a memory library
python run_matrix.py after_gemini             # AFTER stage: Mem0 + LangMem integrated
python run_matrix.py before_gemini_core / after_gemini_core   # 3-system ablation: full_context, mem0_raw, mem0
python run_matrix.py before_groq / after_groq / before_slm / after_slm
python run_matrix.py after_gemini --n 2       # more scenarios per subtype (1 = 60 instances, 2 = 120)
python run_matrix.py after_gemini_core --n 3 --subtypes admit_buried_fact,update_chain   # targeted slice
python run_matrix.py after_gemini_core --n 6 --split test --data ..\TransMemBench\data\transmembench_v1.jsonl --pillars memory_admission
python run_matrix.py after_gemini_core --retriever bge_m3        # another embedder inside Mem0/LangMem
"""
import argparse
import hashlib
import os

from tmb.embedding import require_prefix_free, resolve
from tmb.memory import STAGE
from tmb.runner import DEFAULT_DATA, run

GEMINI, GROQ = "gemini:gemini-3.5-flash-lite", "groq:openai/gpt-oss-120b"
SLMS = ("gemma3:1b", "qwen2.5:1.5b", "llama3.2:3b")
PRESETS = {
    "before_gemini": [(s, GEMINI) for s in ("no_memory", "full_context")],
    "after_gemini": [(s, GEMINI) for s in ("mem0_raw", "mem0", "langmem")],
    "before_gemini_core": [("full_context", GEMINI)],
    "after_gemini_core": [(s, GEMINI) for s in ("mem0_raw", "mem0")],
    "before_groq": [(s, GROQ) for s in ("no_memory", "full_context")],
    "after_groq": [(s, GROQ) for s in ("mem0_raw", "langmem")],  # mem0 left out: its ~6k-token prompt exceeds the free gpt-oss TPM limit
    "before_slm": [(s, f"ollama:{m}") for m in SLMS for s in ("no_memory", "full_context")],
    "after_slm": [(s, f"ollama:{m}") for m in SLMS for s in ("mem0_raw", "mem0", "langmem")],
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("preset", choices=list(PRESETS))
    ap.add_argument("--n", type=int, default=1, help="scenarios per subtype")
    ap.add_argument("--retriever", default="minilm_multi", help="embedder inside Mem0/LangMem: minilm_en | minilm_multi | bge_m3 | custom:<hf-id>")
    ap.add_argument("--data", default=DEFAULT_DATA, help="dataset file (point to the v1 file to run on v1)")
    ap.add_argument("--pillars", default="", help="comma list of pillars")
    ap.add_argument("--subtypes", default="", help="comma list of subtypes (targeted slice)")
    ap.add_argument("--split", default="dev", choices=["dev", "test", "all"])
    a = ap.parse_args()
    resolve(a.retriever)
    if a.preset.startswith("after"):
        require_prefix_free(a.retriever)
    if a.preset.startswith("after"):
        require_prefix_free(a.retriever)
    ds = os.path.basename(a.data).replace("transmembench_", "").replace(".jsonl", "")
    sel = "".join(["__P-" + a.pillars.replace(",", "+")[:30] if a.pillars else "", "__S-" + hashlib.md5(a.subtypes.encode()).hexdigest()[:6] if a.subtypes else ""])
    lst = lambda s: [x for x in s.split(",") if x] or None  # noqa: E731
    for system, llm in PRESETS[a.preset]:
        emb = f"__{a.retriever.replace(':', '-').replace('/', '_')}" if STAGE[system] == "after" else ""
        name = f"{STAGE[system]}__{system}__{llm.replace(':', '-').replace('/', '_')}__plain__n{a.n}{emb}__{ds}{sel}"
        try:
            run(system, a.retriever, llm, a.split, a.n, name, pillars=lst(a.pillars), subtypes=lst(a.subtypes), data=a.data)
        except BaseException as e:  # keep going if one system/model fails
            print(f"!! {name} failed: {e!r}")
