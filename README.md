# TransMemBench

Code, data and results for the paper **"Stored but Not Recalled: A Fixed Similarity Cutoff Can Silently Drop Hinglish Facts in Mem0 with a MiniLM Encoder"** (Nikesh Kumar, Rashmi Sharma, Aditee Mattoo; Noida Institute of Engineering and Technology).

TransMemBench is a synthetic benchmark for conversational agent memory. Every scenario exists in four matched forms with the same meaning and the same answer: English, Hindi in Devanagari, Hinglish (Hindi in Latin letters) and code-mixed text. The paper tests the Mem0 library (v2.2.1) and finds that Hinglish facts are stored correctly but often not retrieved, because a fixed similarity cutoff of 0.1 discards them.

## Repository layout

| Path | What it holds |
|---|---|
| `run_eval.py`, `run_matrix.py` | Run one configuration, or the full matrix |
| `tmb/` | Agent, memory adapters (Mem0, LangMem), encoders, rule-based scoring, statistics |
| `dataset_tools/` | Scripts that generate and check the benchmark |
| `data/` | Benchmark files (version 1, the 30-scenario replication set, version 2) |
| `docs/PREREGISTRATION.md` | Analysis plan, committed on 2026-12-13 before the version 1 test runs (commit `a03bdf4`) |
| `POSTHOC_PLAN_TESTS_2_3.md`, `POSTHOC_RUN2_2026-12-22.md` | Plans for the later tests, written before they were run (not pre-registered) |
| `results/` | Frozen predictions and configs for every run. `all_scores.csv` covers the 15 original runs (1,416 rows); the two replication runs (`*_v1_new30_*`, 240 rows) are scored from their own `predictions.jsonl` || `posthoc_cutoff_test/` | Replay of Mem0's search with the cutoff changed (Table III of the paper) |
| `cutoff_test.py`, `embedder_probe.py`, `scorer_check.py` | Analysis scripts used in the paper |
| `paper1_artifacts/` | Tables and figures built from the results |

## Reproducing the results

Requirements: Python 3.13.1, a CPU (no GPU needed), and a free Gemini API key for runs that call a language model.

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          then add your own key to .env (never commit it)
```

`run_eval.py` uses version 2 data unless `--data` is given. Main runs (version 1 test split, 6 scenarios per type, k = 3):

```
python run_eval.py --system mem0 --retriever minilm_multi --llm gemini:gemini-3.5-flash-lite --data data/transmembench_v1.jsonl --split test --per-subtype 6 --pillars memory_admission
python run_eval.py --system mem0 --retriever bge_m3      --llm gemini:gemini-3.5-flash-lite --data data/transmembench_v1.jsonl --split test --per-subtype 6 --pillars memory_admission
```

For the replication set, use `--data data/transmembench_v1_new30.jsonl` instead. Scores are recomputed from the saved predictions with `tmb.scoring`; no language model is used as a judge.

## Notes on the results folder

- `results/after__mem0__...__bge_m3__v2__S-f1d9fe` is a live version 2 run with BGE-M3 that was stopped after 1 of 72 instances. It is not used in the paper.
- Runs interrupted by a provider outage were identified from the warning log, not from their scores, and repeated.

## Licence

Code: MIT. Benchmark data: CC BY 4.0. All names and personal details in the data are invented.
