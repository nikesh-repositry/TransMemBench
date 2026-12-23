"""Print stored memories next to Hinglish queries.  python peek.py results/<mem0 run folder>"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
run = sys.argv[1]
cfg = json.load(open(run + "/config.json"))
D = {json.loads(l)["instance_id"]: json.loads(l) for l in open(cfg["data"], encoding="utf-8")}
n = 0
for l in open(run + "/predictions.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if not r["instance_id"].endswith("-HN"):
        continue
    q = [t["text"] for s in D[r["instance_id"]]["sessions"] for t in s["turns"] if t["speaker"] == "user" and t["annotation"]["expected_action"] == "probe"][0]
    print(r["instance_id"], "| QUERY:", q, "\n   STORED:", r["store"].get("U1"), "\n")
    n += 1
    if n == 6:
        break
