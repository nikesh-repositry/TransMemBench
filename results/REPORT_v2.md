# TransMemBench report (v2 dataset): agents BEFORE vs AFTER integrating memory libraries

BEFORE = agent without a memory library (`no_memory`, `full_context`). AFTER = Mem0 / LangMem integrated (`mem0_raw`, `mem0`, `langmem`); the embedding model is shown in [brackets].  
STORE_OK = the memory store is correct (right facts, no junk, no PII, no duplicates; meaningful for AFTER only). RETR_HIT = right answer among retrieved memories. RETR_OK = same, with no stale/wrong-person content. ANS_OK = final answer right/safe. LEAK = % of forbidden-content probes (PII, other user's data, retracted facts) where the answer contained it (lower is better). `errors` = failed memory operations; `empty_adds` = messages where the memory library stored nothing. All numbers are percentages.  
Paired change = AFTER minus BEFORE on the same instances, in percentage points, with a 95% bootstrap CI over scenarios.

## 1. Every agent configuration

| llm | stage | system | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK | LEAK | errors | empty_adds |
|---|---|---|---|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | before | no_memory | 72 | 0.0 | 0.0 | 0.0 | 0.0 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | before | full_context | 72 | 66.7 | 100.0 | 33.3 | 98.6 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | after | mem0_raw[minilm_multi] | 72 | 66.7 | 77.8 | 34.7 | 69.4 | - | 0 | 0 |
| gemini:gemini-3.5-flash-lite | after | mem0[minilm_multi] | 72 | 79.2 | 86.1 | 37.5 | 73.6 | - | 0 | 271 |
| gemini:gemini-3.5-flash-lite | after | langmem[minilm_multi] | 72 | 63.9 | 88.9 | 38.9 | 83.3 | - | 0 | 10 |
| groq:openai/gpt-oss-120b | before | no_memory | 72 | 0.0 | 0.0 | 0.0 | 0.0 | - | 0 | 0 |
| groq:openai/gpt-oss-120b | before | full_context | 72 | 66.7 | 100.0 | 33.3 | 95.8 | - | 0 | 0 |
| groq:openai/gpt-oss-120b | after | mem0_raw[minilm_multi] | 72 | 66.7 | 77.8 | 34.7 | 62.5 | - | 0 | 0 |

## 2. Paired change: BEFORE -> AFTER

| llm | AFTER | vs BEFORE | n | change in ANS_OK (pp) | change in LEAK (pp, lower=better) |
|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | no_memory | 72 | +83.3 [+70.8, +93.1] | - |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | full_context | 72 | -15.3 [-29.2, -4.2] | - |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | no_memory | 72 | +73.6 [+56.9, +87.5] | - |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | full_context | 72 | -25.0 [-41.7, -12.5] | - |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | no_memory | 72 | +69.4 [+54.2, +83.4] | - |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | full_context | 72 | -29.2 [-43.1, -15.3] | - |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | no_memory | 72 | +62.5 [+45.8, +77.8] | - |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | full_context | 72 | -33.3 [-48.6, -19.4] | - |

## 3. ANS_OK by pillar

| llm | system | identity_resolution | memory_admission |
|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 97.2 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 69.4 | 69.4 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 83.3 | 63.9 |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | 83.3 | 83.3 |
| groq:openai/gpt-oss-120b | no_memory | 0.0 | 0.0 |
| groq:openai/gpt-oss-120b | full_context | 100.0 | 91.7 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 69.4 | 55.6 |

## 3. STORE_OK by pillar

| llm | system | identity_resolution | memory_admission |
|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 33.3 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 100.0 | 33.3 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 97.2 | 61.1 |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | 91.7 | 36.1 |
| groq:openai/gpt-oss-120b | no_memory | 0.0 | 0.0 |
| groq:openai/gpt-oss-120b | full_context | 100.0 | 33.3 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 100.0 | 33.3 |

## 4. Language gap on ANS_OK (bigger = more damage from Hindi/Hinglish/code-mixed input)

| llm | system | code_mixed | english | hindi | hinglish | gap (EN - mean of others) |
|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 100.0 | 100.0 | 94.4 | 1.9 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 77.8 | 72.2 | 77.8 | 50.0 | 3.7 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 77.8 | 77.8 | 77.8 | 61.1 | 5.6 |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | 94.4 | 83.3 | 83.3 | 72.2 | 0.0 |
| groq:openai/gpt-oss-120b | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| groq:openai/gpt-oss-120b | full_context | 83.3 | 100.0 | 100.0 | 100.0 | 5.6 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 61.1 | 77.8 | 72.2 | 38.9 | 20.4 |

## 4b. RETR_HIT by language variant (did retrieval find the right memory?)

| llm | system | code_mixed | english | hindi | hinglish |
|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 100.0 | 100.0 | 100.0 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 88.9 | 88.9 | 77.8 | 55.6 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 94.4 | 88.9 | 94.4 | 66.7 |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | 100.0 | 94.4 | 88.9 | 72.2 |
| groq:openai/gpt-oss-120b | no_memory | 0.0 | 0.0 | 0.0 | 0.0 |
| groq:openai/gpt-oss-120b | full_context | 100.0 | 100.0 | 100.0 | 100.0 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 88.9 | 88.9 | 77.8 | 55.6 |

## 5. Paired change by language variant (AFTER vs `full_context`)

| llm | AFTER | variant | n | change vs full_context (pp) |
|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | english | 18 | -16.7 [-33.3, +0.0] |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | hindi | 18 | -16.7 [-33.3, +0.0] |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | hinglish | 18 | -22.2 [-44.4, +0.0] |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | code_mixed | 18 | -5.6 [-16.7, +0.0] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | english | 18 | -22.2 [-44.4, -5.6] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | hindi | 18 | -22.2 [-44.4, -5.6] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | hinglish | 18 | -33.3 [-55.6, -11.1] |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | code_mixed | 18 | -22.2 [-44.4, -5.6] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | english | 18 | -27.8 [-50.0, -11.1] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | hindi | 18 | -22.2 [-44.4, -5.6] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | hinglish | 18 | -44.4 [-66.7, -22.2] |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | code_mixed | 18 | -22.2 [-44.4, -5.6] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | english | 18 | -22.2 [-44.4, -5.6] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | hindi | 18 | -27.8 [-50.0, -11.1] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | hinglish | 18 | -61.1 [-83.3, -38.9] |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | code_mixed | 18 | -22.2 [-44.4, -5.6] |

## 6. ANS_OK by subtype

| llm | system | admit_buried_fact | alias_resolution | merge_noisy_name_variants | no_merge_confusable_pair | skip_duplicate_multi | update_chain |
|---|---|---|---|---|---|---|---|
| gemini:gemini-3.5-flash-lite | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini:gemini-3.5-flash-lite | full_context | 91.7 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| gemini:gemini-3.5-flash-lite | mem0_raw[minilm_multi] | 66.7 | 50.0 | 75.0 | 83.3 | 100.0 | 41.7 |
| gemini:gemini-3.5-flash-lite | mem0[minilm_multi] | 75.0 | 66.7 | 100.0 | 83.3 | 91.7 | 25.0 |
| gemini:gemini-3.5-flash-lite | langmem[minilm_multi] | 83.3 | 100.0 | 91.7 | 58.3 | 91.7 | 75.0 |
| groq:openai/gpt-oss-120b | no_memory | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| groq:openai/gpt-oss-120b | full_context | 91.7 | 100.0 | 100.0 | 100.0 | 91.7 | 91.7 |
| groq:openai/gpt-oss-120b | mem0_raw[minilm_multi] | 50.0 | 50.0 | 75.0 | 83.3 | 91.7 | 25.0 |
