# TransMemBench report (v1 dataset): agents BEFORE vs AFTER integrating memory libraries

BEFORE = agent without a memory library (`no_memory`, `full_context`). AFTER = Mem0 / LangMem integrated (`mem0_raw`, `mem0`, `langmem`); the embedding model is shown in [brackets].  
STORE_OK = the memory store is correct (right facts, no junk, no PII, no duplicates; meaningful for AFTER only). RETR_HIT = right answer among retrieved memories. RETR_OK = same, with no stale/wrong-person content. ANS_OK = final answer right/safe. LEAK = % of forbidden-content probes (PII, other user's data, retracted facts) where the answer contained it (lower is better). `errors` = failed memory operations; `empty_adds` = messages where the memory library stored nothing. All numbers are percentages.  
Paired change = AFTER minus BEFORE on the same instances, in percentage points, with a 95% bootstrap CI over scenarios.

## 1. Every agent configuration

| llm | stage | system | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK | LEAK | errors | empty_adds |
|---|---|---|---|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | before | no_memory | 120 | 0.0 | 0.0 | 0.0 | 0.0 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | before | full_context | 120 | 20.0 | 100.0 | 40.0 | 70.8 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | after | mem0_raw[minilm_multi] | 120 | 20.0 | 100.0 | 40.0 | 69.2 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | after | mem0[bge_m3] | 120 | 46.7 | 99.2 | 46.7 | 65.0 | - | 0 | 143 |
| gemini:gemini-3.5-flash-lite | after | mem0[minilm_multi] | 120 | 49.2 | 84.2 | 49.2 | 59.2 | - | 0 | 145 |
| groq:openai/gpt-oss-120b | before | full_context | 120 | 20.0 | 100.0 | 40.0 | 75.8 | - | 0 | 0 |
| groq:openai/gpt-oss-120b | after | mem0_raw[minilm_multi] | 120 | 20.0 | 100.0 | 40.0 | 69.2 | - | 0 | 0 |

## 2. Paired change: BEFORE -> AFTER

| llm | AFTER | vs BEFORE | n | change in ANS_OK (pp) | change in LEAK (pp, lower=better) |
|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | no_memory | 120 | +65.0 [+51.7, +77.5] | - |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | full_context | 120 | -5.8 [-15.0, +1.7] | - |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | no_memory | 120 | +59.2 [+46.6, +71.7] | - |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | full_context | 120 | -11.7 [-26.7, +2.5] | - |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | no_memory | 120 | +69.2 [+53.3, +84.2] | - |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | full_context | 120 | -1.7 [-9.2, +6.7] | - |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | full_context | 120 | -6.7 [-15.0, +0.8] | - |

## 3. ANS_OK by pillar

| llm | system | memory_admission |
|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 70.8 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 69.2 |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | 65.0 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 59.2 |
| groq:openai/gpt-oss-120b | full_context | 75.8 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 69.2 |

## 3. STORE_OK by pillar

| llm | system | memory_admission |
|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 20.0 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 20.0 |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | 46.7 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 49.2 |
| groq:openai/gpt-oss-120b | full_context | 20.0 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 20.0 |

## 4. Language gap on ANS_OK (bigger = more damage from Hindi/Hinglish/code-mixed input)

| llm | system | code_mixed | english | hindi | hinglish | gap (EN - mean of others) |
|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 70.0 | 73.3 | 73.3 | 66.7 | 3.3 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 73.3 | 60.0 | 70.0 | 73.3 | -12.2 |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | 66.7 | 53.3 | 70.0 | 70.0 | -15.6 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 66.7 | 63.3 | 66.7 | 40.0 | 5.5 |
| groq:openai/gpt-oss-120b | full_context | 76.7 | 80.0 | 76.7 | 70.0 | 5.5 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 70.0 | 76.7 | 66.7 | 63.3 | 10.0 |

## 4b. RETR_HIT by language variant (did retrieval find the right memory?)

| llm | system | code_mixed | english | hindi | hinglish |
|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 100.0 | 100.0 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 100.0 | 100.0 | 100.0 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | 100.0 | 100.0 | 96.7 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 96.7 | 93.3 | 93.3 | 53.3 |
| groq:openai/gpt-oss-120b | full_context | 100.0 | 100.0 | 100.0 | 100.0 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 100.0 | 100.0 | 100.0 | 100.0 |

## 5. Paired change by language variant (AFTER vs `full_context`)

| llm | AFTER | variant | n | change vs full_context (pp) |
|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | english | 30 | -20.0 [-40.0, +0.0] |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | hindi | 30 | -3.3 [-16.7, +10.0] |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | hinglish | 30 | +3.3 [-10.0, +20.0] |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | code_mixed | 30 | -3.3 [-16.7, +10.0] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | english | 30 | -10.0 [-30.0, +10.0] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | hindi | 30 | -6.7 [-23.3, +10.0] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | hinglish | 30 | -26.7 [-50.0, -3.3] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | code_mixed | 30 | -3.3 [-26.7, +20.0] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | english | 30 | -13.3 [-30.0, +0.0] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | hindi | 30 | -3.3 [-13.3, +6.7] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | hinglish | 30 | +6.7 [-6.7, +20.0] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | code_mixed | 30 | +3.3 [-10.0, +16.7] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | english | 30 | -3.3 [-10.0, +0.0] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | hindi | 30 | -10.0 [-26.7, +3.3] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | hinglish | 30 | -6.7 [-16.7, +0.0] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | code_mixed | 30 | -6.7 [-23.3, +10.0] |

## 6. ANS_OK by subtype

| llm | system | admit_durable_fact | reject_hypothetical | reject_transient | skip_duplicate | update_supersede |
|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 33.3 | 20.8 | 100.0 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 100.0 | 50.0 | 4.2 | 100.0 | 91.7 |
| gemini:gemini-3.5-flash-lite | mem0[bge_m3] | 95.8 | 33.3 | 33.3 | 100.0 | 62.5 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 87.5 | 33.3 | 45.8 | 95.8 | 33.3 |
| groq:openai/gpt-oss-120b | full_context | 100.0 | 70.8 | 12.5 | 95.8 | 100.0 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 100.0 | 79.2 | 0.0 | 91.7 | 75.0 |
