#!/usr/bin/env python3
"""Replay the issue-14576 regression test.

Usage: python replay.py IMAGE

IMAGE is a Docker image whose entry point is `lean` and whose Lean is 4.33.1
(the record used a local image built from the 4.33.1 release). The script
reads the public issue body from the GitHub API, takes the largest Lean block,
checks its SHA-256 against the recorded value, then runs it twice (default
trust and --trust=0) in a container with no network, a read-only root, 4 GB of
memory and 2 CPUs. It passes when every run exits non-zero with the kernel's
`(kernel) invalid projection` error and no run prints an axiom-free
declaration or a hash-collision message.

The file comes from a public issue and is untrusted: Lean runs it only inside
the container.
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

SHA256 = "f46b478f0838cd4b5a78a0e0beaa5947ef17851e24e5aa015e7e384bcdf7186a"
URL = "https://api.github.com/repos/leanprover/lean4/issues/14576"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    image = argv[0]
    request = urllib.request.Request(URL, headers={"Accept": "application/vnd.github+json", "User-Agent": "records-replay"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = json.load(response)["body"].replace("\r\n", "\n")
    blocks = re.findall(r"```lean4?\n(.*?)```", body, flags=re.S)
    data = max(blocks, key=len).encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    print(f"reproducer: {len(data)} bytes, sha256 {digest}")
    if digest != SHA256:
        print("FAIL the issue's reproducer is not the recorded file")
        return 1
    failures = []
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "Bug.lean").write_bytes(data)
        for trust in ([], ["--trust=0"]):
            command = [
                "docker", "run", "--rm", "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,size=512m",
                "-m", "4g", "--cpus", "2", "-v", f"{folder}:/in:ro", "--entrypoint", "sh", image, "-c",
                "cp /in/Bug.lean /tmp/Bug.lean && cd /tmp && lean --version | head -1 && lean " + " ".join(trust) + " Bug.lean",
            ]
            done = subprocess.run(command, capture_output=True, text=True)
            text = done.stdout + done.stderr
            label = " ".join(trust) or "default trust"
            print(f"--- {label}: exit {done.returncode}")
            print(text.strip())
            if done.returncode == 0 or "(kernel) invalid projection" not in text:
                failures.append(f"{label}: the kernel did not reject the declaration")
            if "does not depend on any axioms" in text or "hash collision failed" in text:
                failures.append(f"{label}: an axiom-free or collision line appeared")
    for failure in failures:
        print("FAIL", failure)
    if failures:
        return 1
    print("PASS the kernel rejects the reproducer under both trust settings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
