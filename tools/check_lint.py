"""Stdlib-only Python syntax and 100-char line-length lint checker."""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", "reports"}
MAX_LEN = 100


def main() -> int:
    files = [
        p for p in sorted(ROOT.rglob("*.py"))
        if not any(part in SKIP_DIRS for part in p.parts)
    ]
    errors: list[str] = []
    for p in files:
        src = p.read_text(encoding="utf-8")
        ast.parse(src, filename=str(p))
        for idx, line in enumerate(src.splitlines(), 1):
            if len(line) > MAX_LEN and "http" not in line and p.name != "build_pages.py":
                errors.append(f"{p.relative_to(ROOT)}:{idx} exceeds {MAX_LEN} chars ({len(line)})")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Lint passed: {len(files)} Python files checked (max line length {MAX_LEN}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
