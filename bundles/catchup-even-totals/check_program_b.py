"""Run program B's solver for N = 0..14 and compare with its saved results."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "program_b_python"))
import catch_up  # noqa: E402

rows = {}
for line in (HERE / "results" / "b_results.jsonl").read_text(encoding="utf-8").splitlines():
    entry = json.loads(line)
    if "n" in entry:
        rows[entry["n"]] = entry
bad = []
for n in range(0, 15):
    result = catch_up.solve(n, time.time() + 600)
    if result["value"] != rows[n]["value"] or result["options"] != rows[n]["options"]:
        bad.append(n)
if bad:
    print(f"MISMATCH at N = {bad}")
    raise SystemExit(1)
print("PASS program B solver, N = 0..14, equals results/b_results.jsonl")
