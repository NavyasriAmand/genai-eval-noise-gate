"""Verify every metric in docs/metrics.json appears verbatim in README.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    keys = [
        "tests_total",
        "coverage_line_pct",
        "total_items",
        "baseline_acc_pct",
        "candidate_acc_pct",
        "net_delta_pct",
        "ci95_low_pct",
        "ci95_high_pct",
        "improvements",
        "regressions",
        "regression_rate_pct",
        "mcnemar_stat",
        "judge_inflation_pct",
        "judge_agreement_pct",
        "n_for_2pct_mde",
        "n_for_5pct_mde",
    ]
    missing: list[str] = []
    for k in keys:
        val = metrics[k]
        cands = [str(val)]
        if isinstance(val, float):
            cands.extend([f"{val:.2f}", f"{val:.1f}"])
        if not any(c in readme for c in cands):
            missing.append(f"{k}={val}")
    if missing:
        print("README metric drift detected:", ", ".join(missing))
        return 1
    print(f"README receipts verified: all {len(keys)} metrics matched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
