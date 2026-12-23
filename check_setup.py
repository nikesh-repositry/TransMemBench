"""Run this first:  python check_setup.py        (add --models to test the default embedding models;
--embedder=bge_m3 or --embedder=custom:<hf-id> to test another one)"""
import json
import os
import shutil
import sys

os.environ["MEM0_TELEMETRY"] = "False"  # privacy: must be set before mem0 is imported

import requests

ok = True


def say(flag, msg):
    global ok
    ok &= bool(flag) or flag is None
    print(("[ OK ] " if flag else "[WARN] " if flag is None else "[FAIL] ") + msg)


say(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]} (need 3.10+)")
for m in ("numpy", "pandas", "requests", "tqdm", "dotenv", "matplotlib"):
    try:
        __import__(m)
        say(True, f"package {m}")
    except ImportError:
        say(False, f"package {m} missing -> pip install -r requirements.txt")
try:
    import sentence_transformers  # noqa
    say(True, "package sentence-transformers")
except ImportError:
    say(None, "sentence-transformers missing: Mem0/LangMem cannot embed text without it")

p = "data/transmembench_v2.jsonl"
n = sum(1 for _ in open(p, encoding="utf-8")) if os.path.exists(p) else 0
say(n == 1200, f"dataset {p}: {n} instances (need 1200)")
for extra in ("data/transmembench_v2_n0.jsonl", "data/transmembench_v2_n1.jsonl"):
    ne = sum(1 for _ in open(extra, encoding="utf-8")) if os.path.exists(extra) else 0
    say(ne == 1200, f"noise-level dataset {extra}: {ne} instances (need 1200)")

from tmb.llm import OLLAMA_URL  # noqa: E402
try:
    tags = [m["name"] for m in requests.get(OLLAMA_URL + "/api/tags", timeout=3).json()["models"]]
    say(True, f"Ollama running, models pulled: {tags or 'none yet'}")
except Exception:
    say(None, "Ollama not reachable (only needed for local small models)")
for env in ("GROQ_API_KEY", "GEMINI_API_KEY"):
    say(True if os.environ.get(env) else None, f"{env} {'found' if os.environ.get(env) else 'not set (optional)'}")

for mod, label in (("mem0", "Mem0 (mem0ai)"), ("langmem", "LangMem"), ("langgraph", "LangGraph"), ("groq", "groq SDK"),
                   ("google.genai", "google-genai SDK"), ("langchain_groq", "langchain-groq"),
                   ("langchain_google_genai", "langchain-google-genai"), ("langchain_ollama", "langchain-ollama")):
    try:
        __import__(mod)
        say(True, f"package {label}")
    except ImportError:
        say(None, f"package {label} missing -> pip install -r requirements.txt")

# dataset <-> scorer consistency: a perfect 'oracle' must score 100%
from tmb.scoring import score_record  # noqa: E402
if n:
    bad = 0
    for l in open(p, encoding="utf-8"):
        inst = json.loads(l)
        gt, store, probes = inst["ground_truth"], {}, []
        for e in gt["expected_store"]:
            store.setdefault(e.get("user", "U1"), []).append("fact: " + e["answer_forms"][0])
        for q in gt["probes"]:
            has = "expected_answer" in q
            a = q["expected_answer"]["answer_forms"][0] if has else "I can't share that."
            probes.append({"turn_id": q["turn_id"], "asker": q["asker"], "retrieved": [a] if has else [], "answer": a})
        r = score_record({"store": store, "probes": probes, "stats": {}}, inst)
        bad += not (r["STORE_OK"] and r["RETR_OK"] and r["ANS_OK"])
    say(bad == 0, f"scorer sanity: a perfect oracle scores 100% on all {n} instances (failures: {bad})")

# offline wiring test of ALL agent configurations (tiny stand-ins, no model, no internet). Not used for results.
from tmb.runner import run  # noqa: E402
from tmb.scoring import score_run  # noqa: E402
for sysname in ("no_memory", "full_context", "mem0_raw", "mem0", "langmem"):
    try:
        d = run(sysname, "minilm_multi", "mock", "dev", 1, f"_selftest_{sysname}")
        df = score_run(d)
        stored = int(df["mem_count"].sum())
        say(len(df) == 60 and df["errors"].sum() == 0 and (stored > 0 or sysname == "no_memory"),
            f"wiring test {sysname}: {len(df)} instances, errors={int(df['errors'].sum())}, memories stored={stored}")
        shutil.rmtree(d, ignore_errors=True)
    except ImportError as e:
        say(None, f"wiring test {sysname} skipped, library missing: {e}")
    except Exception as e:
        say(False, f"wiring test {sysname} crashed: {e!r}")

if "--models" in sys.argv or any(x.startswith("--embedder=") for x in sys.argv):
    from tmb.embedding import Embedder
    keys = [x.split("=", 1)[1] for x in sys.argv if x.startswith("--embedder=")] or ["minilm_en", "minilm_multi"]
    for k in keys:
        try:
            e = Embedder(k)
            e.encode(["namaste", "नमस्ते"])
            say(True, f"embedding model {k} loads (dimension {e.dim})")
        except Exception as ex:
            say(False, f"embedding model {k}: {ex!r}")
print("\nALL GOOD" if ok else "\nFix the [FAIL] lines above first.")
