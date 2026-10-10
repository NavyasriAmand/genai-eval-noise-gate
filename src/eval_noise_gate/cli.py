"""CLI release gate for statistical LLM evaluation audits."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from eval_noise_gate.engine import EvalItem, evaluate_release
from eval_noise_gate.storage import persist_eval


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GenAI evaluation noise & regression gate")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--max-regression-pct", type=float, default=5.0)
    parser.add_argument("--max-judge-inflation-pct", type=float, default=4.0)
    parser.add_argument("--db", type=Path, default=None)
    parser.add_argument("--allow-faults", action="store_true")
    args = parser.parse_args(argv)

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    items = [EvalItem(**r) for r in raw]
    rep = evaluate_release(
        items,
        max_regression_rate_pct=args.max_regression_pct,
        max_judge_inflation_pct=args.max_judge_inflation_pct,
    )
    if args.db is not None:
        views = Path(__file__).resolve().parents[2] / "sql" / "views.sql"
        persist_eval(args.db, items, rep, views)

    summary = {
        "total_items": rep.total_items,
        "baseline_acc_pct": rep.baseline_acc_pct,
        "candidate_acc_pct": rep.candidate_acc_pct,
        "net_delta_pct": rep.net_delta_pct,
        "ci95_low_pct": rep.ci95_low_pct,
        "ci95_high_pct": rep.ci95_high_pct,
        "mcnemar_stat": rep.mcnemar_stat,
        "statistically_significant": rep.statistically_significant,
        "judge_inflation_pct": rep.judge_inflation_pct,
        "blocking_findings": len(rep.findings),
    }
    print(json.dumps(summary, indent=2))
    if rep.findings and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
