"""SQLite persistence and view loader for GenAI eval noise gate."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from eval_noise_gate.engine import EvalItem, EvalReport


def persist_eval(
    db_path: Path,
    items: list[EvalItem],
    report: EvalReport,
    views_sql_path: Path | None = None,
) -> None:
    """Persist paired evaluation records and gate findings into SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            DROP TABLE IF EXISTS eval_items;
            DROP TABLE IF EXISTS eval_findings;
            CREATE TABLE eval_items (
                item_id TEXT PRIMARY KEY,
                slice_name TEXT NOT NULL,
                baseline_pass INTEGER NOT NULL,
                candidate_pass INTEGER NOT NULL,
                judge_pass INTEGER NOT NULL,
                human_pass INTEGER NOT NULL
            );
            CREATE TABLE eval_findings (
                code TEXT NOT NULL,
                slice_name TEXT NOT NULL,
                detail TEXT NOT NULL,
                severity TEXT NOT NULL
            );
            """
        )
        conn.executemany(
            "INSERT INTO eval_items VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    i.item_id,
                    i.slice_name,
                    int(i.baseline_pass),
                    int(i.candidate_pass),
                    int(i.judge_pass),
                    int(i.human_pass),
                )
                for i in items
            ],
        )
        conn.executemany(
            "INSERT INTO eval_findings VALUES (?, ?, ?, ?)",
            [(f.code, f.slice_name, f.detail, f.severity) for f in report.findings],
        )
        if views_sql_path and views_sql_path.exists():
            conn.executescript(views_sql_path.read_text(encoding="utf-8"))
