# Gated experiment plan (what to run, in what order, and what each result means)

## Phase 0 - freeze and pre-register (before any new real run)
Copy `docs/PREREGISTRATION_TEMPLATE.md`, fill it in, date it, and publish it (OSF is free) or commit it to Git. Do this BEFORE the runs below.

## Phase 1 - make the benchmark trustworthy
1. `python dataset_tools/make_validation_sheet.py --n 30` -> give `data/validation_sheet.csv` to 2 native speakers.
2. `python dataset_tools/agreement.py a.csv b.csv` -> report agreement. Fix systematic problems and regenerate.

## Phase 2 - which branch of the gate are you on? (cheapest experiments first)
| Step | Command | Cost | Answers |
|---|---|---|---|
| 2.1 | `python embedder_probe.py --run results/<a Mem0 run> --embedders minilm_multi,minilm_en,bge_m3,e5_base` | free, CPU | Is the Hinglish retrieval problem the EMBEDDER? (hit@k given the fact is stored) |
| 2.2 | `python diagnose.py --system mem0 --llm <llm>` | free | Extraction problem or retrieval problem? |
| 2.3 | run the same system on `v2_n0`, `v2_n1`, `v2` then `python noise_effect.py --system mem0 --llm <llm>` | API quota | Language effect or messy-writing effect? |
| 2.4 | `python run_matrix.py after_gemini_core --retriever bge_m3` (and `minilm_multi`) | API quota | Does a stronger embedder inside Mem0 close the gap end to end? |

## Gate (write the thresholds into the pre-registration first)
- Gap on retrieval/answer shrinks a lot with a stronger embedder -> claim "embedder-dependent script gap"; repair = embedder choice or normalization.
- Gap stays with every embedder AND is larger on Hinglish than on matched-noise English -> robust language effect; proceed to the repair paper.
- No gap at any noise level or embedder -> report an honest null; keep the benchmark paper and the admission/privacy findings.

## Phase 3 - papers
Paper 1: the benchmark resource (validated, baselines). Paper 2: diagnosis + repair (or the PII/identity fallback).
