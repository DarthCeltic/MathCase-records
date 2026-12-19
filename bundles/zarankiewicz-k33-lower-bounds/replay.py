#!/usr/bin/env python3
"""Replay the Zarankiewicz K_{3,3} lower-bound record: Z(11,21;3,3) >= 116 and Z(11,22;3,3) >= 121.

Usage (from this folder, Python 3.9 or later, standard library only):
  python replay.py regenerate
      Regenerate both matrices, both false controls and all six Lean files from the scripts
      and compare them byte for byte with the recorded ones (the generator log may differ in
      its timing fields only). A few seconds.
  python replay.py plain
      Run the independent plain checker on the two matrices and the two controls and compare
      its output with out/plain-check-*.txt. The matrices must PASS (exit 0), the controls FAIL (exit 1).
  python replay.py lean --image IMAGE
      Run the six Lean files with plain `lean FILE` in a Docker container (no network, read-only
      root, 4 GB, 2 CPUs) whose image provides Lean (core only, no Mathlib). The two witness files and the two
      negation files must exit 0 and print that the theorem does not depend on any axioms; the two
      must-fail files must exit 1 with `decide` reporting the proposition false.
  python replay.py all --image IMAGE
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAIN = [("m11x22", 11, 22, 121, 0, "plain-check-11x22.txt"),
         ("m11x21", 11, 21, 116, 0, "plain-check-11x21.txt"),
         ("ctl11x22", 11, 22, 122, 1, "plain-check-control-11x22.txt"),
         ("ctl11x21", 11, 21, 117, 1, "plain-check-control-11x21.txt")]
LEAN = [("Zar_11x22", 0, "does not depend on any axioms"), ("Zar_11x21", 0, "does not depend on any axioms"),
        ("Zar_11x22_control_negation", 0, "does not depend on any axioms"),
        ("Zar_11x21_control_negation", 0, "does not depend on any axioms"),
        ("Zar_11x22_control_must_fail", 1, "is false"), ("Zar_11x21_control_must_fail", 1, "is false")]


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, cwd=kw.pop("cwd", HERE), **kw)


def norm(text):
    return text.replace("\r\n", "\n")


def same_bytes(a: Path, b: Path):
    return a.read_bytes() == b.read_bytes()


def regenerate():
    ok = True
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder)
        done = run([sys.executable, "-I", "-B", "zar_generate.py", str(out)])
        ok &= done.returncode == 0
        for name in ("m11x22.txt", "m11x21.txt"):
            good = same_bytes(out / name, HERE / "out" / name)
            print("PASS" if good else "FAIL", "regenerated", name)
            ok &= good
        recorded = json.loads((HERE / "out" / "generator-log.json").read_text(encoding="utf-8"))
        fresh = json.loads((out / "generator-log.json").read_text(encoding="utf-8"))
        for log in (recorded, fresh):
            for part in log.values():
                part.pop("seconds", None)
        good = recorded == fresh
        print("PASS" if good else "FAIL", "generator log (timing fields ignored)")
        ok &= good
        for tag, src in (("ctl11x22.txt", "m11x22.txt"), ("ctl11x21.txt", "m11x21.txt")):
            done = run([sys.executable, "-I", "-B", "zar_control.py", str(out / src), str(out / tag)])
            good = done.returncode == 0 and same_bytes(out / tag, HERE / "out" / tag)
            print("PASS" if good else "FAIL", "regenerated control", tag)
            ok &= good
        # the Lean writer reads the matrices and controls from one folder
        (out / "lean").mkdir()
        done = run([sys.executable, "-I", "-B", "zar_make_lean.py", str(out), str(out / "lean")])
        ok &= done.returncode == 0
        for name, *_ in LEAN:
            good = same_bytes(out / "lean" / f"{name}.lean", HERE / "lean" / f"{name}.lean")
            print("PASS" if good else "FAIL", "regenerated", f"{name}.lean")
            ok &= good
    return ok


def plain():
    ok = True
    for name, rows, cols, ones, code, recorded in PLAIN:
        done = run([sys.executable, "-I", "-B", "zar_plain_check.py", f"out/{name}.txt", str(rows), str(cols), str(ones)])
        good = done.returncode == code and norm(done.stdout) == norm((HERE / "out" / recorded).read_text(encoding="utf-8"))
        print("PASS" if good else "FAIL", f"plain check {name}: exit {done.returncode}")
        ok &= good
    return ok


def lean(image):
    ok = True
    for name, code, needle in LEAN:
        command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,size=512m",
                   "-m", "4g", "--cpus", "2", "-v", f"{HERE / 'lean'}:/in:ro", "--entrypoint", "lean",
                   image, f"/in/{name}.lean"]
        done = run(command)
        text = done.stdout + done.stderr
        good = done.returncode == code and needle in text
        print("PASS" if good else "FAIL", f"lean {name}: exit {done.returncode}")
        ok &= good
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("regenerate", "plain", "lean", "all"))
    parser.add_argument("--image")
    args = parser.parse_args()
    if args.mode in ("lean", "all") and not args.image:
        parser.error("--image is required")
    ok = True
    if args.mode in ("regenerate", "all"):
        ok &= regenerate()
    if args.mode in ("plain", "all"):
        ok &= plain()
    if args.mode in ("lean", "all"):
        ok &= lean(args.image)
    print("REPLAY_OK" if ok else "REPLAY_FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
