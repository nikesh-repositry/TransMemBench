# Table 4: Exploratory V2 (dev) memory_admission Slice Only (n=36/run; separate from V1 test)

## Panel A: Gemini (gemini-3.5-flash-lite)

| System (V2 dev, memory_admission slice) | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK |
|---|---:|---|---|---|---|
| no_memory | 36 | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) |
| full_context | 36 | 12/36 (33.3%, [20.2, 49.7]) | 36/36 (100.0%, [90.4, 100.0]) | 24/36 (66.7%, [50.3, 79.8]) | 35/36 (97.2%, [85.8, 99.5]) |
| after integrating mem0_raw [minilm_multi] | 36 | 12/36 (33.3%, [20.2, 49.7]) | 27/36 (75.0%, [58.9, 86.2]) | 20/36 (55.6%, [39.6, 70.5]) | 25/36 (69.4%, [53.1, 82.0]) |
| after integrating Mem0 [minilm_multi] | 36 | 22/36 (61.1%, [44.9, 75.2]) | 27/36 (75.0%, [58.9, 86.2]) | 20/36 (55.6%, [39.6, 70.5]) | 23/36 (63.9%, [47.6, 77.5]) |
| after integrating LangMem [minilm_multi] | 36 | 13/36 (36.1%, [22.5, 52.4]) | 31/36 (86.1%, [71.3, 93.9]) | 24/36 (66.7%, [50.3, 79.8]) | 30/36 (83.3%, [68.1, 92.1]) |

## Panel B: Groq (openai/gpt-oss-120b) - Q1 LangMem archived; Mem0 HTTP 413

| System (V2 dev, memory_admission slice) | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK |
|---|---:|---|---|---|---|
| no_memory | 36 | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) | 0/36 (0.0%, [0.0, 9.6]) |
| full_context | 36 | 12/36 (33.3%, [20.2, 49.7]) | 36/36 (100.0%, [90.4, 100.0]) | 24/36 (66.7%, [50.3, 79.8]) | 33/36 (91.7%, [78.2, 97.1]) |
| after integrating mem0_raw [minilm_multi] | 36 | 12/36 (33.3%, [20.2, 49.7]) | 27/36 (75.0%, [58.9, 86.2]) | 20/36 (55.6%, [39.6, 70.5]) | 20/36 (55.6%, [39.6, 70.5]) |
