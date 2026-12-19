#!/usr/bin/env python3
"""Replay the file-identity and token-count parts of the static audit of a Lean proof tree.

Usage (Python 3.9 or later, standard library only):
  python replay.py manifest --tree DIR
      DIR is a checkout of the audited repository at the audited commit (see RECORD.md). Checks that every file listed
      in held-files.tsv exists under DIR with the recorded SHA-256 (files outside the list are ignored) and that
      held-files.tsv itself has the recorded manifest hash.
  python replay.py scan --tree DIR
      Runs scan_lean.py over the module files in the listed set and compares the token counts with the recorded ones.
  python replay.py graph --tree DIR
      Runs walk_refs.py (declaration and reference graph) in a temporary folder and compares the totals with the recorded
      ones: 19,211 declarations, 67,063 reference edges, 925 module files.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST_SHA256 = "ea037a16dd86c7cc77d8e62f3e013b02580299ea9e735105fbaf6bed302a0dd1"
EXPECTED_FILES = 935
EXPECTED_BYTES = 8727606
EXPECTED_SCAN = {
    "files": 927,
    "zero": ["axiom", "admit", "native_decide", "Lean.ofReduceBool", "Lean.trustCompiler", "unsafe", "implemented_by",
             "extern", "csimp", "#eval", "run_cmd", "initialize", "macro_rules", "bv_decide"],
    "counts": {"sorry": [2, 2], "opaque": [2, 2], "partial": [3, 1], "elab": [11, 9], "macro": [2, 1],
               "syntax": [3, 2], "elab_rules": [1, 1], "set_option": [529, 507]},
    "decide +kernel": [22, 13],
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def listing():
    data = (HERE / "held-files.tsv").read_bytes()
    rows = [line.split("\t") for line in data.decode("utf-8").splitlines()]
    return data, rows


def manifest(tree: Path) -> bool:
    data, rows = listing()
    ok = hashlib.sha256(data).hexdigest() == MANIFEST_SHA256 and len(rows) == EXPECTED_FILES
    print("PASS" if ok else "FAIL", "listing hash and size", hashlib.sha256(data).hexdigest(), len(rows))
    bad = missing = size = 0
    for rel, digest in rows:
        path = tree / rel
        if not path.is_file():
            missing += 1
            continue
        size += path.stat().st_size
        if sha256(path) != digest:
            bad += 1
    good = not bad and not missing and size == EXPECTED_BYTES
    print("PASS" if good else "FAIL", f"files: {len(rows) - missing - bad} match, {bad} differ, {missing} missing; {size} bytes")
    return ok and good


def scan(tree: Path) -> bool:
    _, rows = listing()
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        for rel, _ in rows:
            if rel.startswith("lean/") and rel.endswith(".lean") and rel != "lean/lakefile.lean":
                target = copy / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((tree / rel).read_bytes())
        done = subprocess.run([sys.executable, "-I", "-B", str(HERE / "scan_lean.py"), str(copy)], capture_output=True, text=True)
    if done.returncode != 0:
        print(done.stderr)
        return False
    result = json.loads(done.stdout)
    ok = result["files"] == EXPECTED_SCAN["files"]
    print("PASS" if ok else "FAIL", "module files", result["files"])
    for word in EXPECTED_SCAN["zero"]:
        good = result["tokens"][word]["count"] == 0
        ok &= good
        if not good:
            print("FAIL", word, result["tokens"][word])
    print("PASS" if all(result["tokens"][w]["count"] == 0 for w in EXPECTED_SCAN["zero"]) else "FAIL", "banned tokens all zero")
    for word, (count, modules) in EXPECTED_SCAN["counts"].items():
        got = result["tokens"][word]
        good = [got["count"], got["modules"]] == [count, modules]
        ok &= good
        print("PASS" if good else "FAIL", word, got)
    got = result["decide +kernel"]
    good = [got["count"], got["modules"]] == EXPECTED_SCAN["decide +kernel"]
    ok &= good
    print("PASS" if good else "FAIL", "decide +kernel outside comments", got)
    return ok


def graph(tree: Path) -> bool:
    with tempfile.TemporaryDirectory() as folder:
        for name in ("walk_refs.py", "stripmod.py"):
            (Path(folder) / name).write_bytes((HERE / name).read_bytes())
        done = subprocess.run([sys.executable, "-I", "-B", "-c",
                               "import sys, runpy; sys.path.insert(0, '.'); sys.argv = ['walk_refs.py', sys.argv[1]]; "
                               "runpy.run_path('walk_refs.py')", str(tree)],
                              cwd=folder, capture_output=True, text=True)
    if done.returncode != 0:
        print(done.stderr)
        return False
    got = done.stdout.split()[-3:]
    ok = got == ["19211", "67063", "925"]
    print("PASS" if ok else "FAIL", "declarations, edges, module files:", " ".join(got))
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("manifest", "scan", "graph"))
    parser.add_argument("--tree", type=Path, required=True)
    args = parser.parse_args()
    ok = {"manifest": manifest, "scan": scan, "graph": graph}[args.mode](args.tree)
    print("REPLAY_OK" if ok else "REPLAY_FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
