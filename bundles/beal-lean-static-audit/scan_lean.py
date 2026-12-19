#!/usr/bin/env python3
"""Count selected Lean tokens in a source tree, ignoring comments, strings and character literals.

Usage: python scan_lean.py TREE_ROOT
Scans every module file under TREE_ROOT/lean (all *.lean except lakefile.lean) and prints a JSON object
with the count of each whole-word token (not preceded by '.', a backtick or an opening guillemet) and the number of
modules that contain it, plus the count and module number of the phrase `decide +kernel`.
"""
import json
import re
import sys
from pathlib import Path

WORDS = ["axiom", "admit", "native_decide", "Lean.ofReduceBool", "Lean.trustCompiler", "unsafe", "implemented_by",
         "extern", "csimp", "#eval", "run_cmd", "initialize", "macro_rules", "bv_decide", "sorry", "opaque", "partial",
         "elab", "macro", "syntax", "elab_rules", "set_option"]


def blank(text: str) -> str:
    """Replace comments, strings, raw strings and character literals by spaces (keeping line breaks)."""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("--", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i)); i = j
        elif text.startswith("/-", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/-", j):
                    depth += 1; j += 2
                elif text.startswith("-/", j):
                    depth -= 1; j += 2
                else:
                    j += 1
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif c == "r" and re.match(r'r#*"', text[i:i + 40] or "") and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] in "_.")):
            m = re.match(r'r(#*)"', text[i:])
            end = '"' + m.group(1)
            j = text.find(end, i + len(m.group(0)))
            j = n if j < 0 else j + len(end)
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif c == "'" and re.match(r"'(\\.[^']{0,8}|[^\\'])'", text[i:i + 12]):
            m = re.match(r"'(\\.[^']{0,8}|[^\\'])'", text[i:i + 12])
            out.append(" " * len(m.group(0))); i += len(m.group(0))
        else:
            out.append(c); i += 1
    return "".join(out)


def main() -> int:
    root = Path(sys.argv[1]) / "lean"
    counts = {w: [0, 0] for w in WORDS}
    kernel = [0, 0]
    files = sorted(p for p in root.rglob("*.lean") if p.name != "lakefile.lean")
    for path in files:
        text = blank(path.read_text(encoding="utf-8"))
        for w in WORDS:
            pattern = r"(?<![\w.`«])" + re.escape(w) + r"(?![\w.'!?])"
            hits = len(re.findall(pattern, text))
            if hits:
                counts[w][0] += hits; counts[w][1] += 1
        hits = len(re.findall(r"decide\s*\+kernel", text))
        if hits:
            kernel[0] += hits; kernel[1] += 1
    print(json.dumps({"files": len(files), "tokens": {w: {"count": c, "modules": m} for w, (c, m) in counts.items()},
                      "decide +kernel": {"count": kernel[0], "modules": kernel[1]}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
