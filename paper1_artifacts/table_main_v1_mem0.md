# Table 1: Confirmatory V1 (test), Gemini (gemini-3.5-flash-lite) - After Integrating Mem0 (threshold = 0.1)

Format: `k/n (%, [Wilson 95% CI])`. Frozen automated scores (`all_scores.csv` SHA-256: `D7540ED3...ED31`).

| Variant | n | RETR_HIT: minilm_multi | RETR_HIT: bge_m3 | ANS_OK: minilm_multi | ANS_OK: bge_m3 | STORE_OK: minilm_multi | STORE_OK: bge_m3 | RETR_OK: minilm_multi | RETR_OK: bge_m3 |
|---|---:|---|---|---|---|---|---|---|---|
| EN | 30 | 28/30 (93.3%, [78.7, 98.2]) | 30/30 (100.0%, [88.6, 100.0]) | 19/30 (63.3%, [45.5, 78.1]) | 16/30 (53.3%, [36.1, 69.8]) | 14/30 (46.7%, [30.2, 63.9]) | 13/30 (43.3%, [27.4, 60.8]) | 16/30 (53.3%, [36.1, 69.8]) | 13/30 (43.3%, [27.4, 60.8]) |
| HI | 30 | 28/30 (93.3%, [78.7, 98.2]) | 29/30 (96.7%, [83.3, 99.4]) | 20/30 (66.7%, [48.8, 80.8]) | 21/30 (70.0%, [52.1, 83.3]) | 15/30 (50.0%, [33.2, 66.8]) | 13/30 (43.3%, [27.4, 60.8]) | 15/30 (50.0%, [33.2, 66.8]) | 13/30 (43.3%, [27.4, 60.8]) |
| HN | 30 | 16/30 (53.3%, [36.1, 69.8]) | 30/30 (100.0%, [88.6, 100.0]) | 12/30 (40.0%, [24.6, 57.7]) | 21/30 (70.0%, [52.1, 83.3]) | 14/30 (46.7%, [30.2, 63.9]) | 15/30 (50.0%, [33.2, 66.8]) | 12/30 (40.0%, [24.6, 57.7]) | 15/30 (50.0%, [33.2, 66.8]) |
| CM | 30 | 29/30 (96.7%, [83.3, 99.4]) | 30/30 (100.0%, [88.6, 100.0]) | 20/30 (66.7%, [48.8, 80.8]) | 20/30 (66.7%, [48.8, 80.8]) | 16/30 (53.3%, [36.1, 69.8]) | 15/30 (50.0%, [33.2, 66.8]) | 16/30 (53.3%, [36.1, 69.8]) | 15/30 (50.0%, [33.2, 66.8]) |
| ALL | 120 | 101/120 (84.2%, [76.6, 89.6]) | 119/120 (99.2%, [95.4, 99.9]) | 71/120 (59.2%, [50.2, 67.5]) | 78/120 (65.0%, [56.1, 72.9]) | 59/120 (49.2%, [40.4, 58.0]) | 56/120 (46.7%, [38.0, 55.6]) | 59/120 (49.2%, [40.4, 58.0]) | 56/120 (46.7%, [38.0, 55.6]) |

## Paired Bootstrap 95% CIs (n = 30 scenarios, 10,000 resamples, seed = 42)

| Metric | Contrast | Delta (pp) | 95% CI (pp) |
|---|---|---:|---|
| RETR_HIT | minilm_multi: HN - EN | -40.0 | [-56.7, -23.3] |
| RETR_HIT | bge_m3: HN - EN | +0.0 | [+0.0, +0.0] |
| RETR_HIT | HN: bge_m3 - minilm | +46.7 | [+30.0, +63.3] |
| RETR_HIT | EN: bge_m3 - minilm | +6.7 | [+0.0, +16.7] |
| RETR_HIT | DiD: (HN bge-mini) - (EN bge-mini) | +40.0 | [+23.3, +56.7] |
| RETR_HIT | HI: bge_m3 - minilm | +3.3 | [-6.7, +13.3] |
| RETR_HIT | CM: bge_m3 - minilm | +3.3 | [+0.0, +10.0] |
| ANS_OK | minilm_multi: HN - EN | -23.3 | [-46.7, +0.0] |
| ANS_OK | bge_m3: HN - EN | +16.7 | [-3.3, +36.7] |
| ANS_OK | HN: bge_m3 - minilm | +30.0 | [+10.0, +50.0] |
| ANS_OK | EN: bge_m3 - minilm | -10.0 | [-30.0, +10.0] |
| ANS_OK | DiD: (HN bge-mini) - (EN bge-mini) | +40.0 | [+13.3, +70.0] |
| ANS_OK | HI: bge_m3 - minilm | +3.3 | [-10.0, +16.7] |
| ANS_OK | CM: bge_m3 - minilm | +0.0 | [-16.7, +16.7] |
| STORE_OK | minilm_multi: HN - EN | +0.0 | [-13.3, +13.3] |
| STORE_OK | bge_m3: HN - EN | +6.7 | [+0.0, +16.7] |
| STORE_OK | HN: bge_m3 - minilm | +3.3 | [+0.0, +10.0] |
| STORE_OK | EN: bge_m3 - minilm | -3.3 | [-13.3, +6.7] |
| STORE_OK | DiD: (HN bge-mini) - (EN bge-mini) | +6.7 | [-6.7, +23.3] |
| STORE_OK | HI: bge_m3 - minilm | -6.7 | [-16.7, +0.0] |
| STORE_OK | CM: bge_m3 - minilm | -3.3 | [-16.7, +10.0] |
| RETR_OK | minilm_multi: HN - EN | -13.3 | [-33.3, +3.3] |
| RETR_OK | bge_m3: HN - EN | +6.7 | [+0.0, +16.7] |
| RETR_OK | HN: bge_m3 - minilm | +10.0 | [-3.3, +23.3] |
| RETR_OK | EN: bge_m3 - minilm | -10.0 | [-23.3, +3.3] |
| RETR_OK | DiD: (HN bge-mini) - (EN bge-mini) | +20.0 | [+3.3, +40.0] |
| RETR_OK | HI: bge_m3 - minilm | -6.7 | [-16.7, +0.0] |
| RETR_OK | CM: bge_m3 - minilm | -3.3 | [-16.7, +10.0] |
