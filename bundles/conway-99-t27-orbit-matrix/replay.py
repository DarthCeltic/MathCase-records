#!/usr/bin/env python3
"""Replay the T = 27 stage-1 check for the (99,14,1,2) orbit matrix.

Usage (from this folder):
  python replay.py regenerate
      Generate the four T = 27 formulas with code/make_controls.py and compare
      their SHA-256 with results/formulas.SHA256SUMS. Takes seconds.
  python replay.py check-proofs --proofs DIR --drat-trim EXE
      Regenerate the formulas, check that the two proof files in DIR have the
      recorded hashes (results/large-files.SHA256SUMS), and run drat-trim on
      each formula and its proof. Both must print "s VERIFIED".
  python replay.py solve --image IMAGE --drat-trim EXE
      Solve the two symmetry-broken formulas with CaDiCaL 2.1.2 (default
      options, binary DRAT proof) in a Docker container whose image provides
      /opt/lean/bin/cadical, then check each new proof with drat-trim. Both
      must be UNSATISFIABLE (exit 20) with "s VERIFIED". The proof bytes can
      differ from the recorded ones only if the solver build differs.

The proofs are not in Git; see RECORD.md for where they are attached.
"""
import argparse
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYM = ("t27_c6_sym", "t27_c3-3_sym")


def read_sums(path: Path) -> dict[str, str]:
    table = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            table[name.strip().lstrip("*")] = digest
    return table


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def regenerate(out: Path) -> bool:
    done = subprocess.run([sys.executable, "-B", "make_controls.py", str(out), "t27"], cwd=HERE / "code",
                          capture_output=True, text=True)
    if done.returncode != 0:
        print(done.stdout, done.stderr)
        return False
    expected = read_sums(HERE / "results" / "formulas.SHA256SUMS")
    ok = True
    for name, digest in sorted(expected.items()):
        actual = sha256(out / name)
        print(("PASS" if actual == digest else "FAIL"), name, actual)
        ok &= actual == digest
    return ok


def drat_check(drat_trim: Path, cnf: Path, proof: Path) -> bool:
    done = subprocess.run([str(drat_trim), str(cnf), str(proof)], capture_output=True, text=True)
    verified = done.returncode == 0 and "\ns VERIFIED" in "\n" + done.stdout
    print(("PASS" if verified else "FAIL"), f"drat-trim {proof.name}: exit {done.returncode}")
    return verified


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("regenerate", "check-proofs", "solve"))
    parser.add_argument("--proofs", type=Path)
    parser.add_argument("--drat-trim", type=Path)
    parser.add_argument("--image")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "cnf"
        ok = regenerate(out)
        if not ok or args.mode == "regenerate":
            print("REPLAY_OK" if ok else "REPLAY_FAILED")
            return 0 if ok else 1
        if not args.drat_trim:
            parser.error("--drat-trim is required")
        if args.mode == "check-proofs":
            if not args.proofs:
                parser.error("--proofs is required")
            recorded = read_sums(HERE / "results" / "large-files.SHA256SUMS")
            for name in SYM:
                proof = args.proofs / f"{name}.drat"
                actual = sha256(proof)
                good = actual == recorded[f"{name}.drat"]
                print(("PASS" if good else "FAIL"), f"{proof.name} hash {actual}")
                ok &= good and drat_check(args.drat_trim, out / f"{name}.cnf", proof)
        else:
            if not args.image:
                parser.error("--image is required")
            for name in SYM:
                command = ["docker", "run", "--rm", "--network", "none", "-m", "4g", "--cpus", "2",
                           "-v", f"{out}:/in:ro", "-v", f"{folder}:/o", "--entrypoint", "/opt/lean/bin/cadical",
                           args.image, f"/in/{name}.cnf", f"/o/{name}.drat"]
                done = subprocess.run(command, capture_output=True, text=True)
                unsat = done.returncode == 20 and "s UNSATISFIABLE" in done.stdout
                print(("PASS" if unsat else "FAIL"), f"cadical {name}: exit {done.returncode}")
                ok &= unsat and drat_check(args.drat_trim, out / f"{name}.cnf", Path(folder) / f"{name}.drat")
        print("REPLAY_OK" if ok else "REPLAY_FAILED")
        return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
