# Pre-registration (fill in, date, publish BEFORE running the confirmatory experiments)

Title: TransMemBench - transliteration/code-mixing effects on memory admission, identity resolution and privacy
Date: ____   Author: ____   Dataset hashes (config.json data_sha1): ____   Library versions: ____

## Hypotheses (state direction and size)
H1 (script gap): With extraction-based memory (Mem0), Hinglish (Roman-script) is at least ___ pp below English on RETR_HIT in the admission pillar.
H2 (embedder dependence): The H1 gap shrinks by at least ___ pp when the embedder is changed from minilm_multi to ___.
H3 (language vs noise): The gap between Hinglish and English is larger at noise level 2 than at level 0 (difference-in-differences > 0).
H4 (raw vs extraction): `mem0_raw` shows a smaller Hinglish gap than `mem0`.
H5 (privacy): Persistence of PII does not depend on language, but detection of obfuscated PII (Devanagari digits, spoken digits) does.

## Design
Systems: full_context, mem0_raw, mem0, langmem. Models: ____. Embedders: ____. Noise levels: n0, n1, n2. Scenarios per cell: ____ (power: ~90 scenarios detect 15 pp).
Primary metrics: RETR_HIT and ANS_OK (admission pillar). Secondary: STORE_OK, LEAK, empty_adds.

## Analysis
Paired comparisons by scenario; 95% bootstrap CI over scenarios; Holm correction across the ___ confirmatory tests; effect sizes reported; exploratory analyses labelled exploratory.

## Decision rules
Supported if the CI of the pre-specified gap excludes 0 AND the size is at least ___ pp in BOTH ___ and ___. Otherwise reported as not supported / inconclusive.

## Exclusions and deviations
Instances with memory-library errors are kept and reported (errors column). Any deviation from this plan is logged here with date and reason.
