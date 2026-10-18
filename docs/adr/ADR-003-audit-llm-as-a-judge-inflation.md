# ADR-003: Audit LLM-as-a-Judge Inflation Against Human Gold Labels

## Status
Accepted

## Context
Automated LLM-as-a-Judge graders frequently exhibit verbosity and self-preference bias, inflating apparent pass rates above human evaluation.

## Decision
Track `judge_inflation_pct` against human gold labels and emit `JUDGE_DRIFT_DETECTED` whenever bias exceeds `4.0%`.

## Consequences
Teams catch miscalibrated graders before relying on automated scorecards for production launch decisions.
