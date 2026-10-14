"""Deterministic paired LLM eval benchmark fixture generator (200 items, 4 slices)."""
from __future__ import annotations

import json
from pathlib import Path

from eval_noise_gate.engine import EvalItem


def build_eval_dataset() -> list[EvalItem]:
    """Generate 200 paired prompt evaluation items across 4 enterprise Copilot slices."""
    items: list[EvalItem] = []
    # Slice configs: (name, count, both_pass, both_fail, improve, regress, judge_fp)
    specs = [
        ("rag_grounding", 50, 34, 6, 7, 3, 4),
        ("policy_compliance", 50, 32, 6, 3, 9, 5),
        ("code_generation", 50, 35, 7, 6, 2, 2),
        ("exec_summarization", 50, 36, 7, 5, 2, 1),
    ]
    idx = 1
    for s_name, count, bp, bf, imp, reg, jfp in specs:
        slice_rows: list[tuple[bool, bool]] = (
            [(True, True)] * bp
            + [(False, False)] * bf
            + [(False, True)] * imp
            + [(True, False)] * reg
        )
        assert len(slice_rows) == count
        fp_left = jfp
        for base_ok, cand_ok in slice_rows:
            human_ok = cand_ok
            if not human_ok and fp_left > 0:
                judge_ok = True
                fp_left -= 1
            else:
                judge_ok = human_ok
            items.append(
                EvalItem(
                    item_id=f"eval-{idx:03d}",
                    slice_name=s_name,
                    baseline_pass=base_ok,
                    candidate_pass=cand_ok,
                    judge_pass=judge_ok,
                    human_pass=human_ok,
                )
            )
            idx += 1
    return items


def write_sample_file(out_dir: Path) -> None:
    items = build_eval_dataset()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "eval_sample.json").write_text(
        json.dumps([i.__dict__ for i in items], indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    write_sample_file(Path("docs/fixtures"))
