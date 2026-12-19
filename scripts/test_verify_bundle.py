from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "verify_bundle.py"


def sums(folder: Path) -> None:
    lines = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()} *{path.relative_to(folder).as_posix()}\n")
    (folder / "SHA256SUMS").write_bytes("".join(lines).encode("utf-8"))


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args], capture_output=True, text=True)


class VerifyBundleTests(unittest.TestCase):
    def make(self, root: Path) -> Path:
        folder = root / "demo"
        (folder / "data").mkdir(parents=True)
        (folder / "RECORD.md").write_bytes(b"# demo\n")
        (folder / "data" / "a.txt").write_bytes(b"one\r\ntwo\r\n")
        sums(folder)
        return folder

    def test_a_matching_bundle_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            done = run(str(self.make(Path(tmp))))
            self.assertEqual(done.returncode, 0, done.stdout)

    def test_a_changed_byte_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make(Path(tmp))
            (folder / "data" / "a.txt").write_bytes(b"one\r\ntwo\r\n!")
            done = run(str(folder))
            self.assertEqual(done.returncode, 1)
            self.assertIn("data/a.txt has hash", done.stdout)

    def test_a_missing_and_an_unlisted_file_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make(Path(tmp))
            (folder / "data" / "a.txt").unlink()
            (folder / "extra.txt").write_bytes(b"x")
            done = run(str(folder))
            self.assertEqual(done.returncode, 1)
            self.assertIn("listed but missing", done.stdout)
            self.assertIn("not in the manifest", done.stdout)

    def test_a_path_that_leaves_the_folder_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make(Path(tmp))
            with (folder / "SHA256SUMS").open("ab") as handle:
                handle.write(b"0" * 64 + b"  ../outside.txt\n")
            done = run(str(folder))
            self.assertEqual(done.returncode, 1)
            self.assertIn("outside the bundle", done.stdout)

    def test_a_missing_record_or_manifest_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make(Path(tmp))
            (folder / "RECORD.md").unlink()
            sums(folder)
            self.assertIn("RECORD.md is missing", run(str(folder)).stdout)
            (folder / "SHA256SUMS").unlink()
            self.assertIn("SHA256SUMS is missing", run(str(folder)).stdout)


if __name__ == "__main__":
    unittest.main()
