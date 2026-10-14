"""Unit and CLI tests for genai-eval-noise-gate (100% line coverage)."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from eval_noise_gate import EvalItem, evaluate_release, mcnemar_chi2, required_sample_size
from eval_noise_gate.cli import main as cli_main
from eval_noise_gate.storage import persist_eval


class TestEvalNoiseGate(unittest.TestCase):
    def test_mcnemar_yates_and_zero_discordance(self) -> None:
        self.assertEqual(mcnemar_chi2(0, 0), 0.0)
        self.assertEqual(mcnemar_chi2(10, 2), 4.0833)

    def test_required_sample_size(self) -> None:
        self.assertGreater(required_sample_size(2.0), required_sample_size(5.0))
        with self.assertRaises(ValueError):
            required_sample_size(0.0)

    def test_empty_items_raises(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_release([])

    def test_noise_regression_and_judge_drift_detected(self) -> None:
        items = [
            EvalItem("1", "policy", True, False, True, False),
            EvalItem("2", "policy", True, False, True, False),
            EvalItem("3", "rag", False, True, True, True),
            EvalItem("4", "rag", False, True, True, True),
            EvalItem("5", "rag", False, True, True, True),
        ]
        rep = evaluate_release(items, max_regression_rate_pct=5.0, max_judge_inflation_pct=4.0)
        codes = {f.code for f in rep.findings}
        self.assertIn("NOISE_FLOOR_NOT_CLEARED", codes)
        self.assertIn("REGRESSION_ASYMMETRY_BREACH", codes)
        self.assertIn("JUDGE_DRIFT_DETECTED", codes)
        self.assertIn("SLICE_REGRESSION_ALERT", codes)

    def test_clean_significant_promotion_passes(self) -> None:
        items = [
            EvalItem(f"p{i}", "core", True, True, True, True) for i in range(40)
        ] + [
            EvalItem(f"g{i}", "core", False, True, True, True) for i in range(12)
        ]
        rep = evaluate_release(items)
        self.assertTrue(rep.statistically_significant)
        self.assertEqual(len(rep.findings), 0)

    def test_storage_and_views(self) -> None:
        items = [EvalItem("1", "rag", True, False, True, False)]
        rep = evaluate_release(items)
        with tempfile.TemporaryDirectory() as tmp:
            db_p = Path(tmp) / "eval.db"
            views = Path(__file__).resolve().parents[1] / "sql" / "views.sql"
            persist_eval(db_p, items, rep, views)
            with sqlite3.connect(db_p) as conn:
                cnt = conn.execute("SELECT COUNT(*) FROM v_slice_flips").fetchone()[0]
                self.assertEqual(cnt, 1)

    def test_cli_exit_2_and_allow_faults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            inp = tdir / "e.json"
            dbp = tdir / "out.db"
            inp.write_text(
                json.dumps([
                    {
                        "item_id": "1", "slice_name": "rag",
                        "baseline_pass": True, "candidate_pass": False,
                        "judge_pass": True, "human_pass": False,
                    }
                ])
            )
            rc2 = cli_main(["--input", str(inp), "--db", str(dbp)])
            rc0 = cli_main(["--input", str(inp), "--allow-faults"])
            self.assertEqual(rc2, 2)
            self.assertEqual(rc0, 0)
            self.assertTrue(dbp.exists())

    def test_cli_clean_exit_0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "clean.json"
            rows = [
                {
                    "item_id": f"i{i}", "slice_name": "core",
                    "baseline_pass": False, "candidate_pass": True,
                    "judge_pass": True, "human_pass": True,
                }
                for i in range(10)
            ]
            inp.write_text(json.dumps(rows))
            self.assertEqual(cli_main(["--input", str(inp)]), 0)


if __name__ == "__main__":
    unittest.main()
