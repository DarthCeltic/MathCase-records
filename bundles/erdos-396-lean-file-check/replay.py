#!/usr/bin/env python3
"""Identity check for the third-party file recorded in RECORD.md.

Usage (Python 3.9 or later, standard library only):
  python replay.py identity --file PATH
      Compares the SHA-256 and size of PATH with the values in RECORD.md. Exit 0 only if both match.
  python replay.py procedure
      Prints the steps of the compile and kernel replay that RECORD.md reports (they take hours and about 10 GB of memory,
      so they are described, not run, by this script).
"""
import argparse
import hashlib
import sys
from pathlib import Path

EXPECTED_SHA256 = "3ffb43a138a70350c837aa07a36173155f1967d75946cb5cda72f05aa62e2287"
EXPECTED_BYTES = 5110561

PROCEDURE = """1. Lean 4.35.0-rc2 (Linux release archive; sha256 b67d0e0ba959fc74e186f1b44aebca32d6ecb6a28f8e9a029fc4e9f73398a049) and
   Mathlib 065356127b1dc0016f66b7283ce0ce2c4055aa55 with the package pins listed in RECORD.md, built from source in a
   container with no network.
2. Place 508 Mathlib and Batteries imports in front of the file's body (the file's own import list did not work as given)
   and replace the platform macro on the statement line by the public statement
   `True <-> forall k : Nat, exists n : Nat, n.descFactorial (k + 1) divides n.centralBinom` (with type ascriptions on the binders).
3. Compile with the error cap lifted. Reported: 0 errors, 71 linter warnings, no sorry (783 s, container peak about 10 GB).
4. In a separate check file that imports the compiled module, run `#print axioms` on the five declarations in RECORD.md.
5. Run the bundled `leanchecker` and `leanchecker-paranoid` on the compiled module, with LEAN_SYSROOT pointing at the 4.35.0-rc2 tree.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    ident = sub.add_parser("identity")
    ident.add_argument("--file", type=Path, required=True)
    sub.add_parser("procedure")
    args = parser.parse_args()
    if args.mode == "procedure":
        print(PROCEDURE)
        return 0
    data = args.file.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    print("sha256", digest, "bytes", len(data))
    ok = digest == EXPECTED_SHA256 and len(data) == EXPECTED_BYTES
    print("IDENTITY_MATCH" if ok else "IDENTITY_DIFFERS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
