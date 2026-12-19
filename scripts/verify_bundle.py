#!/usr/bin/env python3
"""Verify a record bundle against its SHA-256 manifest.

Usage:
    python -I -B scripts/verify_bundle.py bundles/<name> [...]
    python -I -B scripts/verify_bundle.py --all

Each bundle folder holds a SHA256SUMS file in the usual `<hex>  <path>` form
(a `*` before the path marks binary mode). The check passes when every listed
file exists inside the folder with the listed hash, no folder file is missing
from the manifest, and no listed path leaves the folder. With --all it also
checks that the README index names exactly the bundle folders that exist.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINE = re.compile(r"^([0-9a-f]{64}) [ *](.+)$")


def read_manifest(folder: Path) -> tuple[dict[str, str], list[str]]:
    problems: list[str] = []
    entries: dict[str, str] = {}
    manifest = folder / "SHA256SUMS"
    if not manifest.is_file():
        return entries, [f"{folder.name}: SHA256SUMS is missing"]
    for number, raw in enumerate(manifest.read_bytes().decode("utf-8").split("\n"), 1):
        if not raw:
            continue
        match = LINE.match(raw)
        if not match:
            problems.append(f"{folder.name}: SHA256SUMS line {number} is not '<sha256>  <path>'")
            continue
        digest, name = match.groups()
        parts = Path(name).parts
        if name.startswith("/") or ".." in parts or ":" in name or "\\" in name:
            problems.append(f"{folder.name}: SHA256SUMS line {number} names a path outside the bundle: {name}")
            continue
        if name in entries:
            problems.append(f"{folder.name}: {name} is listed twice")
            continue
        entries[name] = digest
    return entries, problems


def verify_bundle(folder: Path) -> list[str]:
    entries, problems = read_manifest(folder)
    for name, digest in sorted(entries.items()):
        target = folder / name
        if not target.is_file():
            problems.append(f"{folder.name}: {name} is listed but missing")
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != digest:
            problems.append(f"{folder.name}: {name} has hash {actual}, manifest says {digest}")
    present = {
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file() and path.name != "SHA256SUMS"
    }
    for name in sorted(present - set(entries)):
        problems.append(f"{folder.name}: {name} is in the folder but not in the manifest")
    if not (folder / "RECORD.md").is_file():
        problems.append(f"{folder.name}: RECORD.md is missing")
    return problems


def index_problems(root: Path) -> list[str]:
    readme = (root / "README.md").read_text(encoding="utf-8")
    listed = set(re.findall(r"^\| \[`([^`]+)`\]\(bundles/[^)]+\) \|", readme, flags=re.M))
    folders = {p.name for p in (root / "bundles").iterdir() if p.is_dir()} if (root / "bundles").is_dir() else set()
    problems = [f"README lists {name}, which is not a folder in bundles/" for name in sorted(listed - folders)]
    problems += [f"bundles/{name} is not listed in the README table" for name in sorted(folders - listed)]
    return problems


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    problems: list[str] = []
    if argv == ["--all"]:
        bundles_dir = ROOT / "bundles"
        folders = sorted(p for p in bundles_dir.iterdir() if p.is_dir()) if bundles_dir.is_dir() else []
        problems += index_problems(ROOT)
    else:
        folders = [Path(arg).resolve() for arg in argv]
    for folder in folders:
        if not folder.is_dir():
            problems.append(f"{folder} is not a folder")
            continue
        problems += verify_bundle(folder)
    for problem in problems:
        print(f"FAIL {problem}")
    if problems:
        return 1
    print(f"PASS {len(folders)} bundle(s) match their manifests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
