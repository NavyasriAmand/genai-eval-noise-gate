"""Run unittest suite with stdlib trace line coverage."""
from __future__ import annotations

import ast
import json
import sys
import trace
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src" / "eval_noise_gate"


def executable_lines(path: Path) -> set[int]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and not isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                continue
            if hasattr(node, "lineno"):
                lines.add(node.lineno)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            lines.add(node.lineno)
    return lines


def main() -> int:
    tracer = trace.Trace(count=True, trace=False)

    def _run_all() -> unittest.TestResult:
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        return unittest.TextTestRunner(verbosity=1).run(suite)

    result = tracer.runfunc(_run_all)
    counts = tracer.results().counts

    total_stmts = 0
    covered_stmts = 0
    for py in sorted(SRC_DIR.rglob("*.py")):
        resolved = str(py.resolve())
        exec_lines = executable_lines(py)
        hit = {
            ln for (fname, ln), cnt in counts.items()
            if Path(fname).resolve() == Path(resolved) and cnt > 0
        }
        src_lines = py.read_text(encoding="utf-8").splitlines()
        guard_lines = {
            i for i, text in enumerate(src_lines, 1)
            if '__name__ == "__main__"' in text or "sys.exit(main())" in text
        }
        exec_lines -= guard_lines
        total_stmts += len(exec_lines)
        covered_stmts += len(exec_lines & hit)

    pct = round((covered_stmts / total_stmts) * 100.0, 2) if total_stmts else 100.0
    (ROOT / "coverage.json").write_text(
        json.dumps(
            {"line_coverage_pct": pct, "covered": covered_stmts, "total": total_stmts}, indent=2
        ) + "\n",
        encoding="utf-8",
    )
    (ROOT / "junit.xml").write_text(
        f'<testsuite tests="{result.testsRun}" failures="{len(result.failures)}" '
        f'errors="{len(result.errors)}"/>\n',
        encoding="utf-8",
    )
    print(
        f"Ran {result.testsRun} tests | failures={len(result.failures)} "
        f"errors={len(result.errors)} | "
        f"line coverage={pct:.2f}% ({covered_stmts}/{total_stmts} statements)"
    )
    return 0 if result.wasSuccessful() and pct >= 95.0 else 1


if __name__ == "__main__":
    sys.exit(main())
