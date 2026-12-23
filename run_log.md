
- **2026-12-15 (Afternoon, Gemini):** fter_gemini (2 slice S-f1d9fe) — mem0_raw 72/72, mem0 23/72 (paused during 503 spike), langmem 36/72 (paused at daily quota). Backed up to 
esults_backup\2026-12-15.

- **2026-12-15 (Evening, Groq):** efore__full_context finished 72/72 (Task A4 complete); fter__mem0_raw reached 60/72 before hitting Groq HTTP 429 (864s wait); fter__langmem stopped at 0/72 on quota. Backed up to 
esults_backup\2026-12-15.

- 2026-12-16: Groq after__mem0_raw finished 72/72 and after__langmem reached 10/72 (Task A5); Gemini after__mem0 reached 31/72 and paused on 503 UNAVAILABLE server spike (Tasks A1-A2). Backed up to results_backup\2026-12-16.

- 2026-12-17 (late night Dec 18 00:44 IST): Groq Q1 after__langmem reached 18/72 clean; Gemini G1 after__mem0 reached 39/41 new rows before 429 (500 RPD hit, ~13 rows logged 503 warnings during extraction). Raw backup saved to results_backup\2026-12-17_raw pending surgical row trim.

- 2026-12-18 (00:45 IST): Removed 13 503-flagged rows from Gemini after__mem0 V2 slice (70 -> 57 clean; raw copy in results_backup\2026-12-17_raw). before__no_memory Gemini not found in results\ or results_backup\.

- 2026-12-18 (00:45 IST): Removed 13 503-flagged rows from Gemini after__mem0 V2 slice (70 -> 57 clean; raw copy in results_backup\2026-12-17_raw). before__no_memory Gemini not found in results\ or results_backup\.

- 2026-12-18 (00:50 IST): STOP-RULE FLAG on Groq Q1 after__langmem V2 slice: 11/18 rows clean (err=0), 7/18 rows hit HTTP 400 tool_use_failed ('Failed to parse tool call arguments as JSON'), 11/154 turns dropped (7.1%: EN 1/4 rows, HI 2/5, HN 3/5, CM 1/4; ADM3-001-CM dropped 4/11 turns). ADM3-001-EN missing. Paused pending Option A/B/C decision.

- 2026-12-18 (01:17 IST): Option C locked for Groq Q1 (after integrating LangMem, V2 slice): 18/72 rows preserved untouched in results_backup\2026-12-18_q1_partial_archive (excluded from main tables; never rerun after_groq). Plan corrected: (1) Verified total = 831 rows (720 complete + 93 in-progress clean [57 mem0 V2 + 36 langmem V2] + 18 archived Groq Q1). (2) Added Gemini V1 no_memory (120 calls, sequential BEFORE G2 bge_m3 on Dec 20—same 500 RPD quota, not parallel). Groq Q2 RPD cap to be verified from observed morning run.

- 2026-12-18 (01:20 IST): DECISION — Groq V1 no_memory left unscheduled and disclosed in Methods as core-slice-only (V2 72/72, 0 errors; not replicated on V1 due to schedule constraints; lowest-priority Dec 24-26 fallback only if G1-G4 and Q2 clear early). Reminder: Gemini V1 no_memory runs sequentially before G2 bge_m3 (shared ~500 RPD quota).

- 2026-12-18 (19:37 IST): Groq Q2 full_context V1 reached 81/120 clean (errors=0) before HTTP 429 waiting 864s (~100 RPD confirmed). Total saved rows = 912 (720 complete + 174 clean in-progress + 18 archived Groq Q1). Starting Gemini G1 after_gemini.

- 2026-12-18 (19:46 IST): Gemini G1 after_gemini hit 503 UNAVAILABLE on rows 58-59 (TMB2-ADM5-002-CM, TMB2-ADM5-003-EN) after integrating Mem0. Backed up to results_backup\2026-12-18_mem0_503_partial and trimmed after__mem0 back to 57/72 clean; after__langmem untouched at 36/72 (err_rows=0). Total saved = 912.

- 2026-12-18 (20:05 IST): Gemini V2 before__no_memory finished 72/72 (~9.5 min, 2 transient HTTP 503 retries handled by llm.py). Verified error count checked, backup refreshed in results_backup\2026-12-18.

- 2026-12-18 (20:08 IST): Gemini V1 before__no_memory finished 120/120 (errors=0, 0 HTTP 503 retries; 0.0 across all 4 variants as expected floor baseline). Total saved rows = 1104 (912 complete + 174 clean in-progress + 18 archived Groq Q1). Backup refreshed in results_backup\2026-12-18.

- 2026-12-18 (20:13 IST): Gemini V2 after integrating Mem0 reached 58/72 clean (TMB2-ADM5-002-CM, errors=0, adds=9, empty_adds=6, secs=74.66); stopped on row 59 silent 503. Root cause confirmed in tmb/real_systems.py: mem0ai catches 503 internally inside m.add() before _retry() can fire. Total saved = 1105 (912 complete + 175 clean in-progress + 18 archived Groq Q1).

- 2026-12-18 (22:45 IST): END OF DAY — Gemini V2 after integrating LangMem reached 57/72 clean (errors=0, empty_adds=0 on rows 53-57; stopped on row 58 inside google-genai tenacity retry sleep, likely near ~500 RPD cap). Total saved = 1126 (912 complete + 196 clean in-progress [57 langmem V2, 58 mem0 V2, 81 Groq full_context V1] + 18 archived Groq Q1).

- 2026-12-19 (18:45 IST): Groq V1 before__full_context confirmed 120/120 (errors=0, ANS_OK=75.8). Groq V1 after__mem0_raw hit HTTP 429 waiting 864s immediately on startup (rolling TPD/RPD limit); stopped cleanly with Ctrl+C. Backup refreshed in results_backup\2026-12-19.

- 2026-12-19 (18:45 IST correction): Groq V1 after__mem0_raw actually saved 57/120 clean rows (err_rows=0, err_events=0) before hitting HTTP 429 (864s wait); 63 rows remain. Total saved = 1222 (1032 complete + 172 clean in-progress + 18 archived Groq Q1).

- 2026-12-19 (19:22 IST): Gemini V2 after integrating LangMem finished 72/72 (errors=0, empty_adds=10 total; ANS_OK: CM 94.4, EN 83.3, HI 83.3, HN 72.2; RETR_HIT: CM 100.0, EN 94.4, HI 88.9, HN 72.2). One non-fatal trustcall warning at 47% ('Could not find existing schema in dict'). Total saved = 1237 (1104 complete + 115 clean in-progress + 18 archived Groq Q1). Backup refreshed in results_backup\2026-12-19.

- 2026-12-19 (19:51 IST): G1 COMPLETE — Gemini V2 after integrating Mem0 finished 72/72 after rerunning 4 clean rows (0 silent 503 warnings, errors=0, empty_adds=271 total; ANS_OK: EN 77.8, HI 77.8, CM 77.8, HN 61.1; RETR_HIT: HI 94.4, CM 94.4, EN 88.9, HN 66.7). Total saved = 1251 (1176 complete + 57 clean in-progress [Groq V1 mem0_raw] + 18 archived Groq Q1). Backup refreshed in results_backup\2026-12-19.

- 2026-12-19 (20:15 IST): OFFLINE DIAGNOSTICS — Confirmed mechanism for V1 Hinglish drop after integrating Mem0 (minilm_multi): LLM extraction rewrites -HN turns into English (e.g., TMB-ADM1-013-HN 'User lives in Indore', TMB-ADM1-014-HN 'User works professionally as an accountant'), tmb/real_systems.py:124 uses Mem0 default threshold=0.1, returning [] even with store_count=1. Store sizes: V1 Mem0 median=2.0 (120/120 <=3, isolates cutoff not ranking); V2 Mem0 median=8.0 (max 14, 8/72 <=3); V2 LangMem median=10.0 (max 13, 0/72 <=3). Embedder replay V1 Mem0 (% >=0.1 | stored): minilm_multi HN 48.3% -> bge_m3 100.0% / e5_base 100.0%; V2 exploratory Mem0 HN hit@3|stored stays 76.5% on minilm_multi and bge_m3, V2 LangMem HN hit@3|stored rises 76.5% -> 94.1% on bge_m3. V1 mem0_raw +13.3 pp HN vs EN driven by 4 EN misses (3 reject_hypothetical: ADM3-013/014/016, 1 update_supersede: ADM4-016).

- 2026-12-19 (20:25 IST): PLAN LOCKED (instructor directives) — Groq V1 mem0_raw (57/120 clean) to be finished starting Dec 20 (partial only if unresolvable errors remain by Dec 22). Priority order: Q2 -> G2 (V1 Mem0 + bge_m3, 120 rows) -> G3 (V1 LangMem + minilm_multi, only if quota allows). Noise (n0/n1) deferred to Paper 2; Groq V1 no_memory unscheduled. Freeze Dec 25-26, analysis Dec 27-28, first draft Dec 29.

- 2026-12-19 (20:30 IST): DECISIONS LOCKED ? Internal draft target Dec 28 evening (review Dec 29; pending Dr. Rashmi check vs Dec 31); G2 keeps threshold=0.1 (bge_m3 only); G3 full 120 or drop (no 60-row cell). Verified 18-row Groq Q1 archive in results_backup\2026-12-18_q1_partial_archive, moved live folder out of results\ to results_backup\2026-12-19_q1_moved_from_results, rebuilt reports (live total=1233, 0 Groq-LangMem rows in all_scores.csv).

- 2026-12-20 (12:11 IST): Q2 COMPLETE — Groq V1 mem0_raw (minilm_multi) finished 120/120 (errors=0, empty_adds=0; overall ANS_OK 69.2%, EN 76.7, CM 70.0, HI 66.7, HN 63.3; STORE_OK 20.0, RETR_HIT 100.0, RETR_OK 40.0). All 14 live runs now complete = 1296 rows (errors=0). Snapshot saved to results_backup\2026-12-20.

- 2026-12-20 (12:22 IST): GROQ DIAGNOSTICS & MECHANISM CONFIRMED — Confirmatory V1 (n=30/var): mem0_raw HN-EN ANS_OK -13.3 pp [-30.0, +0.0] (RETR_HIT +0.0), full_context HN-EN ANS_OK -10.0 pp [-23.3, +0.0]. Exploratory V2 dev (n=18/var): full_context HN-EN ANS_OK +0.0 pp; mem0_raw (minilm_multi, no LLM rewrite, store size min=6 med=11.0 max=13) dropped HN RETR_HIT -33.3 pp [-61.1, -5.6] and ANS_OK -38.9 pp [-61.1, -16.7]. Confirmed embedder_probe.py:68 measures best sim among CORRECT stored memories only: Groq V2 mem0_raw minilm_multi HN mean best sim=0.646 (100.0% >=0.1) yet hit@3|stored=55.6% (distractor outranking, not cutoff); bge_m3 lifts HN hit@3|stored to 83.3% (-11.1 pp [-27.8, +0.0]), e5_base to 72.2% (-27.8 pp [-50.0, -11.1]). Pulled verbatim V1 Mem0 failing pairs TMB-ADM1-013-HN and TMB-ADM1-014-HN (store_count=1, retrieved=[]).

- 2026-12-20 (12:25 IST): SECTION 4 CASE-STUDY COSINE SCORES — TMB-ADM1-013-HN ('Mera ghar kahan hai?'): minilm_multi q vs Mem0-EN=0.0275 (<0.1, False) vs raw-HN=0.4040; bge_m3 q vs Mem0-EN=0.3412 (>=0.1, True) vs raw-HN=0.6436. TMB-ADM1-014-HN ('Mera peshaa kya hai?'): minilm_multi q vs Mem0-EN=-0.0071 (<0.1, False) vs raw-HN=0.2492; bge_m3 q vs Mem0-EN=0.3654 (>=0.1, True) vs raw-HN=0.4946.

- 2026-12-20 (13:50 IST): G2 PAUSED (503) — Gemini V1 after integrating Mem0 (bge_m3, threshold=0.1) stopped at 26/120 after silent 'LLM extraction failed: 503 UNAVAILABLE' on row 27 (TMB-ADM2-011-HN). Audited predictions.jsonl: 26/120 saved, 0 empty stores, 0 errors; no trimming needed.

- 2026-12-20 (13:56 IST): G2 PAUSED (503) & TRIMMED — Second silent 'LLM extraction failed: 503 UNAVAILABLE' fired at 3/94 (while processing row 30, TMB-ADM2-012-HI), which still saved with errors=0. Backed up 30-row file to results_backup\2026-12-20_g2_pretrim\predictions_30rows.jsonl and trimmed back to 29 clean rows (ending at TMB-ADM2-012-EN). Pausing ~20-30 min before resuming.

- 2026-12-20 (14:47 IST): G2 PAUSED (503) — Gemini V1 after integrating Mem0 (bge_m3, threshold=0.1) progressed +37 rows to 66/120 (~9.5 min). Hit 503 UNAVAILABLE on row 67 (TMB-ADM3-015-HN); traceback showed mem0 raised LLMError to _retry(), interrupted during backoff sleep. Audited predictions.jsonl: 66/120 saved, 0 empty stores, 0 errors; no trimming needed (54 rows left).

- 2026-12-20 (21:52 IST): G2 PAUSED (503) — Gemini V1 after integrating Mem0 (bge_m3, threshold=0.1) progressed +36 rows to 102/120 (85% done, 18 rows left). Hit 3x 503 UNAVAILABLE warnings (likely retries on row 103, TMB-ADM5-012-HN). Verified tmb/real_systems.py:42-51 retries 3x (20s/40s/80s) then raises. Audited predictions.jsonl: 102/120 saved, 0 empty stores, 0 errors; no trimming needed.

- 2026-12-20 (22:00 IST): G2 COMPLETE (120/120) — Gemini V1 confirmatory memory_admission after integrating Mem0 (bge_m3, threshold=0.1) finished remaining 18 rows cleanly (0 errors, 143 empty_adds). By variant (n=30 each): english RETR_HIT=100.0 STORE_OK=43.3 ANS_OK=53.3; hindi RETR_HIT=96.7 STORE_OK=43.3 ANS_OK=70.0; hinglish RETR_HIT=100.0 STORE_OK=50.0 ANS_OK=70.0; code_mixed RETR_HIT=100.0 STORE_OK=50.0 ANS_OK=66.7. Overall (n=120): RETR_HIT=99.2 STORE_OK=46.7 ANS_OK=65.0. Rebuilt reports via make_report.py and refreshed results_backup\2026-12-20\.

- 2026-12-20 (22:06 IST): G2 PAIRED BOOTSTRAP COMPLETE (n=30 scenarios, 10k resamples, Gemini V1 after integrating Mem0, bge_m3 vs minilm_multi): RETR_HIT minilm HN-EN=-40.0 pp [-56.7,-23.3], bge_m3 HN-EN=+0.0 pp [+0.0,+0.0] (30/30 vs 30/30; pair with Wilson CI), HN bge-minilm=+46.7 pp [+30.0,+63.3], EN bge-minilm=+6.7 pp [+0.0,+16.7], DiD=+40.0 pp [+23.3,+56.7]. ANS_OK HN bge-minilm=+30.0 pp [+10.0,+50.0], EN bge-minilm=-10.0 pp [-30.0,+10.0], DiD=+40.0 pp [+13.3,+66.7]. STORE_OK all CIs span 0 (retrieval isolated). RETR_OK DiD=+20.0 pp [+3.3,+40.0]. HN subtypes: ADM1 4->6/4->6, ADM4 0->6/0->6, ADM5 5->6/5->6, ADM3 RETR_HIT 1->6 but ANS_OK 1->0 (retrieval surfaced wrongly admitted hypothetical). Flagged TMB-ADM1-011-HI (bge_m3) & TMB-ADM4-012-HN (minilm_multi) store_recall=0.0 for scorer audit.

- 2026-12-20 (22:07 IST): SCORER AUDIT & LOG UTF-8 CLEANUP - Audited the only 2 store_recall=0.0 rows across both Gemini V1 runs after integrating Mem0 (240 rows total): (1) TMB-ADM1-011-HI (bge_m3): gold=['Coco','कोको'], stored & retrieved 'User has a cat named Koko', answered correctly in Hindi (ANS_OK=True); transliteration spelling false negative (minilm_multi wrote 'Coco'). Automated score stays frozen (HI RETR_HIT=29/30, ALL=119/120); manual audit note: 30/30 HI, 120/120 ALL. (2) TMB-ADM4-012-HN (minilm_multi): gold=['civil engineer','सिविल इंजीनियर'], stored '...to civil engineering' (string/phrasing mismatch), while retrieved=[] (real RETR_HIT=False & ANS_OK=False). Normalized run_log.md to clean UTF-8 (backup: results_backup/2026-12-20/run_log_pre_utf8.md).
