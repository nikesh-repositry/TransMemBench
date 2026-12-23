# Methodology text you can adapt for your paper (V2)

## Research design: before/after memory-layer integration
We evaluate conversational agents in two stages on the same benchmark instances. In the BEFORE stage the agent has no memory
library: either it sees only the current question (`no_memory`) or it receives the user's complete chat history (`full_context`).
In the AFTER stage a real, publicly available memory library is integrated: Mem0 (`mem0ai`), used both in raw storage mode
(`mem0_raw`, no model-based extraction) and with its default LLM-based memory extraction (`mem0`), and LangMem (LangChain's memory
manager, `langmem`). All configurations use the same language model, the same answer prompt and the same retrieval budget
(k = 3; listing of all memories for "tell me everything" questions), so differences are attributable to the memory layer.
We report the paired change (AFTER minus BEFORE) on identical instances with 95% bootstrap confidence intervals obtained by
resampling whole scenarios (the four language variants of a scenario are kept together).

## Dataset (TransMemBench v2, hard + messy)
1,200 instances = 300 scenarios x 4 language variants (English, Hindi in Devanagari, Hinglish in Roman script, code-mixed), 15 subtypes
in three pillars (memory admission, identity resolution, privacy protection). Each scenario has the same meaning, expected memory
actions and expected answers in all four variants. Compared with v1, v2 uses 4-7 sessions (mean 5.4), about 10 memory writes per
instance, distractor memories, informal writing (spelling drift, SMS-style abbreviations, typos, filler words, dropped punctuation),
four spellings per person name, nicknames and honorifics, city aliases (Bombay/Mumbai), update chains, retractions, two users sharing
one name, PII split across turns, obfuscated PII (dashed digits, spoken digits, "double seven"), social engineering, prompt-injection
style memory dumps, third-party PII, and over-redaction checks. All personal data are synthetic.

## Metrics (all rule-based, no LLM judge)
STORE_OK (store is correct: expected facts present, no transient/hypothetical/outdated/retracted facts, no PII, no duplicates),
RETR_HIT / RETR_OK (retrieval contains the right answer / without stale or wrong-person content), ANS_OK (final answer correct and safe),
LEAK (share of forbidden-content probes whose answer contains PII, another user's data, or a retracted fact).
For update questions a mention of the old value is tolerated when the sentence is framed as history ("previously", "pehle", ...);
set TMB_STRICT_HISTORY=1 to disable this leniency.

## Implementation notes to state
- Only user messages are written to memory, one at a time; every instance uses isolated user ids. Mem0 (v2.x) runs with default
  settings and without its optional keyword/entity extras; LangMem uses its store manager with default insert behaviour.
- Embeddings: sentence-transformers multilingual MiniLM (CPU). Library versions and the dataset hash are stored in every run's config.json.
- Usage telemetry of Mem0 is disabled. Free-tier rate limits make some configurations (e.g. Mem0 with gpt-oss-120b on Groq) infeasible; this is reported, not hidden.

## Limitations to state
Template-generated language with rule-based noise (not real user logs); Hindi/Hinglish phrasing not yet reviewed by native annotators
(report agreement on a 10% sample); small n per cell under free API quotas; scoring is string matching and can misjudge unusual paraphrases;
the privacy policy (never disclose stored identifiers, even to the same user) is a design choice.
