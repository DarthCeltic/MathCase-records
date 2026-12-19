#!/usr/bin/env python3
"""Replay the Catch-Up record: check the hashes, build the table from the three programs' result files,
and assert that every program that covers an N agrees on its value and its first-pick vector.

    python replay.py            checks hashes, builds TABLE.md, asserts agreement
    python replay.py --solve 16 also builds and runs programs A (gcc) and C (go) for N <= 16 and compares

Standard library only. Exit status 0 means every check passed."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN_N19_27 = "25130955e7155711cc0cbd371aef1e4770b3c836b49b934307306e93377dc5e0"  # program C, N = 19..27
FINAL_N19_28 = "354d25f20cc777fdc845c0afe6f5656e04d65e70c251a032263d322dddbabc71"   # program C, N = 19..28


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_hashes() -> None:
    bad = []
    lines = [line for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if line.strip()]
    for line in lines:
        digest, name = line.split(" *", 1)
        if sha(HERE / name) != digest:
            bad.append(name)
    if bad:
        sys.exit("HASH MISMATCH: " + ", ".join(bad))
    print(f"PASS hashes: {len(lines)} files match SHA256SUMS")
    raw = (HERE / "results/c_N19-28.txt").read_bytes()
    rows = raw.split(b"\r\n")
    assert hashlib.sha256(b"\r\n".join(rows[:9]) + b"\r\n").hexdigest() == FROZEN_N19_27, "program C N=19..27 differs from the frozen hash"
    assert hashlib.sha256(raw).hexdigest() == FINAL_N19_28, "program C N=19..28 differs from the final hash"
    print("PASS program C: the first nine lines (N = 19..27) hash to the frozen value and the whole file to the final value")


def ints(text: str) -> tuple[int, ...]:
    text = text.strip().strip("[]")
    return tuple(int(part) for part in text.split(",") if part.strip())


def read_a() -> dict[int, tuple[int, tuple[int, ...]]]:
    out = {}
    for name in ("results/a_N0-26.txt", "results/a_N27-N28.txt"):
        for line in (HERE / name).read_text(encoding="utf-8").splitlines():
            m = re.match(r"N=(\d+) T=(\d+) value=(-?\d+) visited=\d+(?: secs=[\d.]+ tableMB=\d+)? firsts=(.*)$", line)
            assert m, line
            n = int(m.group(1))
            assert int(m.group(2)) == n * (n + 1) // 2
            out[n] = (int(m.group(3)), ints(m.group(4)))
    return out


def read_b() -> dict[int, tuple[int, tuple[int, ...]]]:
    out = {}
    for line in (HERE / "results/b_results.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if "n" in row and "value" in row and "options" in row:
            out[row["n"]] = (row["value"], tuple(row["options"]))
    return out


def read_c() -> dict[int, tuple[int, tuple[int, ...]]]:
    out = {}
    for name in ("results/c_N0-18.txt", "results/c_N19-28.txt"):
        for line in (HERE / name).read_bytes().decode("utf-8").replace("\r\n", "\n").splitlines():
            n, total, value, vector = line.split("\t")
            assert int(total) == int(n) * (int(n) + 1) // 2
            out[int(n)] = (int(value), ints(vector))
    return out


WORDS = {1: "win", 0: "draw", -1: "loss"}


def build_table() -> dict[int, tuple[int, tuple[int, ...]]]:
    sources = {"A": read_a(), "B": read_b(), "C": read_c()}
    expected = {"A": range(0, 29), "B": range(0, 27), "C": range(0, 29)}
    for name, rows in sources.items():
        assert sorted(rows) == list(expected[name]), (name, sorted(rows))
    merged = {}
    lines = ["| N | total | even total | value (first player) | programs | agreement |", "|---|---|---|---|---|---|"]
    for n in range(0, 29):
        have = {name: rows[n] for name, rows in sources.items() if n in rows}
        distinct = set(have.values())
        assert len(distinct) == 1, f"DISAGREEMENT at N={n}: {have}"
        value, vector = next(iter(distinct))
        assert len(vector) == n and all(v in (-1, 0, 1) for v in vector)
        total = n * (n + 1) // 2
        if total % 2 == 0:
            assert value == 0, f"even total N={n} is not a draw"
        merged[n] = (value, vector)
        lines.append(f"| {n} | {total} | {'yes' if total % 2 == 0 else ''} | {WORDS[value]} | {''.join(sorted(have))} | value and {n}-entry first-pick vector identical |")
    (HERE / "TABLE.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    three = [n for n in range(29) if all(n in rows for rows in sources.values())]
    print(f"PASS agreement: N = 0..28, three programs for N = {three[0]}..{three[-1]}, two (A and C) for N = 27..28; no disagreement; every even total is a draw")
    return merged


def solve(max_n: int, merged: dict) -> None:
    ran = []
    with tempfile.TemporaryDirectory() as raw:
        work = Path(raw)
        if shutil.which("gcc"):
            exe = work / "catchup"
            subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "program_a_c/catchup.c")], check=True)
            out = subprocess.run([str(exe), "0", str(max_n)], capture_output=True, text=True, check=True).stdout
            for line in out.splitlines():
                m = re.match(r"N=(\d+) T=\d+ value=(-?\d+) .*firsts=(.*)$", line.strip())
                assert m and (int(m.group(2)), ints(m.group(3))) == merged[int(m.group(1))], line
            ran.append("A (gcc)")
        if shutil.which("go"):
            exe = work / "fast"
            subprocess.run(["go", "build", "-o", str(exe), "./fast"], cwd=HERE / "program_c_go", check=True)
            out = subprocess.run([str(exe), "0", str(max_n)], capture_output=True, text=True, check=True).stdout
            for line in out.replace("\r\n", "\n").splitlines():
                n, _total, value, vector = line.split("\t")
                assert (int(value), ints(vector)) == merged[int(n)], line
            ran.append("C (go)")
    print(f"PASS solve: rebuilt and ran {', '.join(ran) or 'nothing (no compiler found)'} for N = 0..{max_n}, results equal the table")


def main() -> int:
    check_hashes()
    merged = build_table()
    if "--solve" in sys.argv:
        solve(int(sys.argv[sys.argv.index("--solve") + 1]) if len(sys.argv) > sys.argv.index("--solve") + 1 else 16, merged)
    print("REPLAY_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
