# TransMemBench V2 - separate environment (hard + messy dataset, agents BEFORE vs AFTER memory libraries)

This folder is fully independent of your first (v1) project. It has its own dataset, code, virtual environment and results.

## What is tested
| Stage | Agent configuration | Meaning |
|---|---|---|
| BEFORE | `no_memory` | the agent sees only the current question |
| BEFORE | `full_context` | the agent gets the whole chat history (no memory library) |
| AFTER | `mem0_raw` | real Mem0 library, raw mode (stores messages as they are) |
| AFTER | `mem0` | real Mem0 library with its normal LLM memory extraction |
| AFTER | `langmem` | real LangMem library (LangChain's memory manager) |

Every configuration uses the same agent prompt and the same model, so any change comes from the memory layer.
`python make_report.py` compares BEFORE with AFTER on the same instances (paired change with 95% confidence intervals) and shows what happens to the Hindi / Hinglish / code-mixed gap.

## Step-by-step setup from scratch (Windows + VS Code)
1. **Make a NEW folder** outside your old project, for example `C:\Research\TransMemBench_V2`. Do NOT unzip into the old folder.
2. **Unzip** `TransMemBench_V2.zip` so that `README.md`, `run_eval.py`, `data\`, `tmb\` ... sit directly inside that folder.
3. **VS Code**: File -> Open Folder -> pick `TransMemBench_V2`. Open the terminal with Ctrl+` (backtick).
4. **Python 3.10-3.12**: run `python --version`. Install from python.org (tick "Add to PATH") if needed.
5. **Create this project's own virtual environment** (do not reuse the old one):
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
   If PowerShell blocks it: `Set-ExecutionPolicy -Scope Process Bypass`, then activate again. The prompt should start with `(.venv)`.
6. **Install** (torch first, so you get the small CPU build):
   ```
   pip install torch --index-url https://download.pytorch.org/whl/cpu
   pip install -r requirements.txt
   ```
   This is a big download (several GB). It is a one-time cost.
7. **API keys**: copy `.env.example` to a new file named `.env` and paste your keys (`GEMINI_API_KEY=...`, `GROQ_API_KEY=...`). Never share `.env`.
8. **Optional - local small models**: install Ollama (ollama.com), then `ollama pull gemma3:1b`, `ollama pull qwen2.5:1.5b`, `ollama pull llama3.2:3b`.
9. **Check everything**: `python check_setup.py --models`. You want `ALL GOOD`. It tests the dataset, the scorer, and all five agent configurations offline (with tiny stand-ins) before you spend any API quota.
10. **Smoke test** (60 instances each, cheap):
    ```
    python run_eval.py --system full_context --llm gemini:gemini-3.5-flash-lite
    python run_eval.py --system mem0_raw     --llm gemini:gemini-3.5-flash-lite
    ```

## Running the real experiments (resumable: rerun the same command after a crash or quota reset)
```
python run_matrix.py before_gemini        # BEFORE stage (cheap)
python run_matrix.py after_gemini         # AFTER stage: mem0_raw, mem0, langmem (expensive)
python run_matrix.py before_groq
python run_matrix.py after_groq           # mem0 skipped on Groq free gpt-oss (prompt too large for its token limit)
python run_matrix.py before_slm           # local small models, slow: run overnight
python run_matrix.py after_slm
python make_report.py                     # -> results\REPORT.md, results\before_after.png, results\all_scores.csv
```
`--n 2` gives 120 instances instead of 60 (`python run_matrix.py after_gemini --n 2`). To reuse an earlier smaller run: `python merge_runs.py results\<small> results\<big>`.

**Quota warning**: a V2 story has about 10 memory writes (v1: 2.6). `mem0` needs roughly 10 model calls per instance, so 60 instances is about 600 calls. Free daily limits (for example Gemini's 500 requests/day) mean the AFTER stage takes days; that is normal and the runs resume where they stopped.

## Reading results
- `python check_answers.py` counts empty answers per run (empty answers usually mean the model ran out of tokens).
- `python check_answers.py update_chain` shows failing answers of one subtype so you can judge whether the scorer was fair.
- Results of different models or different `n` should not be compared unless the paired table says `n` is the same.

## Folder map
```
TransMemBench_V2/
  README.md  requirements.txt  .env.example   <- you create .env
  check_setup.py run_eval.py run_matrix.py make_report.py merge_runs.py check_answers.py
  data/transmembench_v2.jsonl                 <- the hard + messy dataset (1200 instances)
  dataset_tools/                              <- regenerate/validate the dataset (optional)
  tmb/                                        <- the engine (agent, memory systems, scoring, statistics)
  docs/METHODOLOGY.md  docs/CHANGES_V1_TO_V2.md   <- text you can adapt for your paper
  results/                                    <- created automatically
```
Regenerate or validate the dataset (optional): `python dataset_tools/generate_v2.py --out data --per-subtype 20` and `python dataset_tools/validate_v2.py data/transmembench_v2.jsonl`.
