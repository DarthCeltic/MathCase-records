"""Offline source identity and receipt checks. This command never runs Lean."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check_file(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path}")


def identity(relay, companion, returns):
    pins = json.loads((HERE / "sources.json").read_bytes())
    receipt = HERE / "checks.json"
    check_file(receipt, pins["companion_receipt_sha256"])
    data = json.loads(receipt.read_bytes())
    for name, digest in pins["files"].items():
        check_file(relay / name, digest)
    if data["toolkit"]["checker_sha256"] != pins["files"]["Check.lean"]:
        raise ValueError("checker mismatch between relay and companion")
    for name, digest in data["sources"].items():
        if digest != pins["files"].get(name):
            raise ValueError(f"kit dependency mismatch: {name}")

    for name, digest in pins["return_module"].items():
        check_file(returns / name, digest)
    for name, digest in pins["files"].items():
        if not name.endswith("/Rule30IgnitionRelay.lean"):
            check_file(returns / name, digest)
    previous = HERE / "ignition-check.json"
    check_file(previous, pins["ignition_receipt_sha256"])
    a = json.loads(previous.read_bytes())
    if (a["module"] != "Ruliology.CellularAutomata.Rule30IgnitionRelay"
            or a["verdict"] != "pass" or a["claim"] != "partial" or a["newAxioms"]
            or a["official"] or a["verifiedTargets"] or len(a["headlines"]) != 9
            or not all(t["ok"] and t["typeMatches"] for t in a["headlines"])
            or a["replay"] != {"ok": True, "constants": 102}):
        raise ValueError("unexpected ignition receipt")
    print("PASS ignition identity and receipt for 9 statements and 102 constants")
    followup = HERE / "return-check.json"
    check_file(followup, pins["return_receipt_sha256"])
    q = json.loads(followup.read_bytes())
    if (q["module"] != "Ruliology.CellularAutomata.Rule30ReturnRelay"
            or q["verdict"] != "pass" or q["claim"] != "partial" or q["newAxioms"]
            or q["official"] or q["verifiedTargets"] or len(q["headlines"]) != 10
            or not all(t["ok"] and t["typeMatches"] for t in q["headlines"])
            or q["replay"] != {"ok": True, "constants": 270}):
        raise ValueError("unexpected return receipt")
    print("PASS return identity and receipt for 10 statements and 270 constants")

    chapters = companion / "prizekit"
    check_file(chapters / "checks.json", pins["companion_receipt_sha256"])
    check_file(chapters / "verify.py", pins["companion_check_script_sha256"])
    theorems = constants = 0
    for name, row in data["modules"].items():
        check_file(chapters / (name + ".lean"), row["sha256"])
        if row["new_axioms"] or row["leanchecker"] != "pass" or row["kit_partial"] != "pass":
            raise ValueError(f"unexpected receipt verdict for {name}")
        theorems += len(row["theorems"])
        constants += row["replayed_constants"]
    counts = len(pins["files"]), len(data["sources"]), len(data["modules"]), theorems, constants
    if counts != (31, 22, 6, 291, 1649):
        raise ValueError(f"unexpected counts: {counts}")
    print("PASS identity: 31 relay and kit files, 6 companion chapters, verifier and receipt")
    print("Receipt reports 291 statements and 1649 constants. No Lean execution.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["identity"])
    cli.add_argument("--relay", required=True, type=Path)
    cli.add_argument("--companion", required=True, type=Path)
    cli.add_argument("--returns", required=True, type=Path)
    args = cli.parse_args()
    try:
        identity(args.relay, args.companion, args.returns)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        cli.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
