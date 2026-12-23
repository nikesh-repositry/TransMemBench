"""Use only if an API failure (429/503) spoiled some rows of a run. Usage: python drop_failed_rows.py results\\RUN_FOLDER
Rule fixed in advance: a row is removed ONLY if its error count is above 0, never because of its score.
A backup is kept. Then run the same run_eval.py command again; it redoes just the removed rows."""
import json
import os
import shutil
import sys
import time

p = os.path.join(sys.argv[1], "predictions.jsonl")
rows = [l for l in open(p, encoding="utf-8") if l.strip()]
good = [l for l in rows if json.loads(l)["stats"].get("errors", 0) == 0]
print(f"{len(rows)} rows, {len(rows) - len(good)} failed")
if len(good) < len(rows):
    b = p.replace(".jsonl", time.strftime("_before_cleanup_%Y%m%d_%H%M%S.jsonl"))
    shutil.copy(p, b)
    open(p, "w", encoding="utf-8").writelines(good)
    print("Removed failed rows. Backup:", b, "\nNow run the same run_eval.py command again.")
