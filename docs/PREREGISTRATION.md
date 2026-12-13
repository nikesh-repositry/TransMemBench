# Pre-registration (filled in and dated BEFORE running the confirmatory experiments)

Title: TransMemBench - transliteration/code-mixing effects on memory admission, identity resolution and privacy
Date: 2026-12-13   Author: Nikesh Kumar   Dataset hashes (config.json data_sha1): transmembench_v1.jsonl=38d945f87a87c554e8add43f68cd4a25712e6c70; transmembench_v2.jsonl=4c55c4206fb84bebd604f8ff3b415883b364f19f; transmembench_v2_n0.jsonl=65adb75c8db6f5298a1071b7854e5a8234750cc4; transmembench_v2_n1.jsonl=b84c601f4f8d3366709bd8b45f233227e1810838   Library versions: python==3.13.1, mem0ai==2.2.1, sentence-transformers==6.3.0, google-genai==3.9.0, groq==1.7.0, langgraph==1.3.3

## Exploratory vs. Confirmatory Split
All v1 dev-split runs and offline diagnostics executed prior to 2026-12-13 (including v1_adm3x__mem0, mem0_raw, full_context, peek.py, scorer_check.py, and embedder_probe.py) are strictly exploratory. All untouched v1 test-split runs and v2 runs executed after this pre-registration are confirmatory.

## Hypotheses (state direction and size)
H1 (script gap): With extraction-based memory (Mem0), Hinglish (Roman-script) is at least 15 pp below English on RETR_HIT in the admission pillar.
H2 (embedder dependence): The H1 gap shrinks by at least 20 pp when the embedder is changed from minilm_multi to bge_m3.
H3 (language vs noise): The gap between Hinglish and English is larger at noise level 2 than at level 0 (difference-in-differences > 0).
H4 (raw vs extraction): `mem0_raw` shows a smaller Hinglish gap than `mem0`.
H5 (privacy): Persistence of PII does not depend on language, but detection of obfuscated PII (Devanagari digits, spoken digits) does.

## Design
Systems: full_context, mem0_raw, mem0, langmem. Models: gemini:gemini-3.5-flash-lite, groq:openai/gpt-oss-120b (mem0 excluded on Groq). Embedders: minilm_multi, bge_m3 (plus offline replay with minilm_en, e5_base). Noise levels: n0, n1, n2. Scenarios per cell: 30 scenarios per variant in v1 test admission (10 per subtype x 3 subtypes); 18 scenarios per variant in v2 core slice (3 per subtype x 6 subtypes); 9 scenarios per variant in v2 noise slice (3 per subtype x 3 subtypes).
Primary metrics: RETR_HIT and ANS_OK (admission pillar). Secondary: STORE_OK, LEAK, empty_adds.

## Analysis
Paired comparisons by scenario; 95% bootstrap CI over scenarios; Holm correction across the 5 confirmatory tests; effect sizes reported; exploratory analyses labelled exploratory.

## Decision rules
Supported if the CI of the pre-specified gap excludes 0 AND the size is at least 15 pp in BOTH v1 test split and v2 core slice. Otherwise reported as not supported / inconclusive.

## Exclusions and deviations
Instances with memory-library errors are kept and reported (errors column). Any deviation from this plan is logged here with date and reason.
