# Post-hoc plan, Tests 2 and 3
Written 2026-12-22, after the frozen results were known and before either test was run. Not pre-registered.

Test 2: replay Mem0 2.2.1 search on saved facts at cutoff 0.1, cutoff 0, and unthresholded. Encoders: minilm_multi and bge_m3.
Measures: right fact in the top 3, and number of wrong facts returned. List-everything questions are excluded because they do not use search.

Test 3: 30 new V1 test stories, chosen by rule: the next 6 scenario numbers in each of the 5 subtypes (017 to 022).
Systems: mem0 with minilm_multi, mem0 with bge_m3. All other settings as in the frozen V1 runs.
Main measure: RETR_HIT, Hinglish minus English. Second: ANS_OK. Paired bootstrap 95% CI over stories, seed 42.
Report: old 30 alone, new 30 alone, both together (60). Also search questions only (24 + 24).
A row is redone only if its error count is above 0, never because of its score.
Every result is reported, whichever way it goes. No more stories will be added after seeing the results.

## Run 2 Prediction (2026-12-22 15:14 IST)
Prediction recorded before Run 2: based on the offline replay, BGE-M3 is not expected to close the V2 Hinglish gap. Result reported either way.

## Quota Drop Order (2026-12-22 15:46 IST)
If quota runs short, tests are dropped in this order: Run 2 first, then Test 3B. Test 3A is not dropped. Decision made 22 Dec, before any result is seen.
