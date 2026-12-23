# What changed from the first (v1) project

## Dataset
| | v1 | v2 |
|---|---|---|
| Instances | 3000 | 1200 (300 scenarios x 4 variants) |
| Sessions per story | 2-4 (mean 2.6) | 4-7 (mean 5.4) |
| Memory writes per story | 2.6 | 10 |
| Language style | clean templates | noisy, informal, spelling drift, nicknames, city aliases |
| Pillar tasks | 5 simple subtypes each | 5 harder subtypes each (update chains, retraction, same-name users, split/obfuscated PII, social engineering, injection variants, third-party PII) |

## Code
- New agent layer (`tmb/agent.py`): one prompt for all systems; answer cap 600 tokens (thinking models).
- Systems: self-built baselines removed. BEFORE = `no_memory`, `full_context`; AFTER = real Mem0 (`mem0_raw`, `mem0`) and real LangMem.
- Every run records its stage (before/after), dataset hash and library versions.
- Scorer: dataset-carried transient keywords, retraction check, history-aware matching for update questions, correct handling of stories with no expected facts.
- Report: BEFORE vs AFTER paired change with bootstrap CIs, language gap before/after, per-variant change.
- Self-contained dataset generator (no dependency on the v1 generator).
