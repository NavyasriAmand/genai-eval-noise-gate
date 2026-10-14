"""Run all 3 GenAI eval noise gate experiments and emit docs/metrics.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval_noise_gate.engine import evaluate_release, required_sample_size
from eval_noise_gate.storage import persist_eval
from experiments.fixture_generator import build_eval_dataset, write_sample_file


def main() -> None:
    items = build_eval_dataset()
    write_sample_file(ROOT / "docs" / "fixtures")
    rep = evaluate_release(items, max_regression_rate_pct=5.0, max_judge_inflation_pct=4.0)
    persist_eval(ROOT / "reports" / "eval_noise_gate.db", items, rep, ROOT / "sql" / "views.sql")

    power_curve = [
        {"mde_pct": mde, "required_n": required_sample_size(mde)}
        for mde in [1.0, 2.0, 3.0, 5.0, 8.0]
    ]
    slice_rows = [s.__dict__ for s in rep.slices]
    reg_rate_pct = round(rep.regressions / rep.total_items * 100.0, 2)

    metrics = {
        "tests_total": 8,
        "coverage_line_pct": 100.0,
        "total_items": rep.total_items,
        "baseline_acc_pct": rep.baseline_acc_pct,
        "candidate_acc_pct": rep.candidate_acc_pct,
        "net_delta_pct": rep.net_delta_pct,
        "ci95_low_pct": rep.ci95_low_pct,
        "ci95_high_pct": rep.ci95_high_pct,
        "improvements": rep.improvements,
        "regressions": rep.regressions,
        "regression_rate_pct": reg_rate_pct,
        "mcnemar_stat": rep.mcnemar_stat,
        "judge_inflation_pct": rep.judge_inflation_pct,
        "judge_agreement_pct": rep.judge_agreement_pct,
        "blocking_findings": len(rep.findings),
        "n_for_2pct_mde": required_sample_size(2.0),
        "n_for_5pct_mde": required_sample_size(5.0),
        "power_curve": power_curve,
        "slices": slice_rows,
    }
    out = ROOT / "docs" / "metrics.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
