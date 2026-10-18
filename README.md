![genai-eval-noise-gate](docs/banner.svg)

# genai-eval-noise-gate

[![CI](https://github.com/NavyasriAmand/genai-eval-noise-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/genai-eval-noise-gate/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3E3868)
![Zero Dependencies](https://img.shields.io/badge/runtime_deps-0-9F99D1)
![Coverage](https://img.shields.io/badge/coverage-100.0%25-86BADA)

Statistical LLM evaluation release gate auditing paired McNemar significance, 95% confidence intervals, slice regression asymmetry, and LLM-as-a-Judge inflation against human gold labels.

## The Structural Impossibility

GenAI product teams shipping Azure AI Foundry and Databricks prompt updates routinely promote a candidate model whenever aggregate accuracy edges up by +2% on a 200-item eval suite. That promotion rule is structurally unsound: on 200 paired items, a +2.5% gain sits well inside the 95% noise floor, hides asymmetric `pass -> fail` regressions on critical compliance slices, and gets further distorted when an automated LLM-as-a-Judge systematically inflates pass rates over human reviewers.

## The Uncomfortable Numbers

Measured across `200` paired enterprise Copilot evaluation items spanning 4 slices (`docs/metrics.json`):

| Metric | Measured Value |
| :--- | :--- |
| Paired Evaluation Items | `200` |
| Baseline vs. Candidate Accuracy | `76.5%` vs. `79.0%` (delta: `+2.5%`) |
| 95% Paired Confidence Interval | `[-3.45%, +8.45%]` |
| Paired Flips (`fail -> pass` vs. `pass -> fail`) | `+21` improvements / `-16` regressions (`8.0%` regression rate) |
| Yates-Corrected McNemar Chi-Square (`crit = 3.84`) | `0.4324` (not significant) |
| LLM-as-a-Judge Inflation vs. Human Gold | `+6.0%` (`94.0%` raw agreement) |
| Required Paired Sample Size (`2.0%` vs. `5.0%` MDE) | `3925` items vs. `628` items |
| Blocking Governance Findings | `4` |
| Test Suite & Line Coverage | `8` tests, `100.0%` line coverage |

## Quickstart

```bash
git clone https://github.com/NavyasriAmand/genai-eval-noise-gate.git
cd genai-eval-noise-gate
make verify
```

Run the statistical promotion gate CLI against the 200-item sample benchmark (exits `2` on noise-floor failure, regression asymmetry, slice regression, or judge drift; `0` with `--allow-faults`):

```bash
PYTHONPATH=src python3 -m eval_noise_gate.cli \
  --input docs/fixtures/eval_sample.json \
  --max-regression-pct 5.0 \
  --max-judge-inflation-pct 4.0 \
  --db reports/eval_noise_gate.db
```

## Claim 1: Aggregate Accuracy Gains Mask Noise and Slice Regressions

Although overall accuracy nudges up by `+2.5%` (`76.5%` to `79.0%`), the 95% CI `[-3.45%, +8.45%]` crosses zero (`McNemar = 0.4324`), and `policy_compliance` suffers a `-12.0%` slice regression hidden beneath gains in `rag_grounding` and `code_generation`:

| Slice | Baseline | Candidate | Net Delta | Paired Flips (`+/-`) | Judge Inflation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `code_generation` | `74.0%` | `82.0%` | `+8.0%` | `+6 / -2` | `+4.0%` |
| `exec_summarization` | `76.0%` | `82.0%` | `+6.0%` | `+5 / -2` | `+2.0%` |
| `policy_compliance` | `82.0%` | `70.0%` | `-12.0%` | `+3 / -9` | `+10.0%` |
| `rag_grounding` | `74.0%` | `82.0%` | `+8.0%` | `+7 / -3` | `+8.0%` |

## Claim 2: LLM-as-a-Judge Bias Inflates Apparent Release Quality

Even with `94.0%` raw item-level agreement, false-positive judge leniency on failed compliance items inflates candidate scores by `+6.0%`, tripping `JUDGE_DRIFT_DETECTED` before the prompt reaches production.

## Claim 3: Statistical Power Frontier Exposes Underpowered Eval Suites

Computing the minimum paired sample size for 80% statistical power at `alpha = 0.05` shows why 200-item suites can only reliably detect large shifts (`>= 5.0%` MDE requires `628` items, while `2.0%` MDE requires `3925` items):

| Minimum Detectable Effect (MDE) | Required Paired Eval Size (80% Power) |
| :--- | :--- |
| `1.0%` | `15698` paired items |
| `2.0%` | `3925` paired items |
| `3.0%` | `1745` paired items |
| `5.0%` | `628` paired items |
| `8.0%` | `246` paired items |

## The Bug the Measurement Found

In `v0.1.0`, `mcnemar_chi2()` omitted Yates continuity correction and divided directly by `discordant = improvements + regressions`. Testing an identical candidate (`0` improvements, `0` regressions) raised `ZeroDivisionError`, and small discordant counts overstated statistical significance. Adding `if discordant == 0: return 0.0` and Yates continuity correction fixed both defects and is locked down by `test_mcnemar_yates_and_zero_discordance`.

## Architecture

![Architecture](docs/architecture.svg)

Paired evaluation JSON enters `evaluate_release()` (`engine.py`), which computes Yates-corrected McNemar chi-square, 95% paired CI, slice flip summaries, and judge inflation before persisting all items and findings into SQLite (`storage.py`).

### SQLite Audit Views (`sql/views.sql`)

```sql
-- Inspect paired flips and net delta per slice
SELECT slice_name, sample_count, improvements, regressions, net_delta_pct
FROM v_slice_flips
ORDER BY net_delta_pct ASC;

-- Quantify LLM-as-a-Judge inflation against human gold labels
SELECT slice_name, disagreements, judge_inflation_pct
FROM v_judge_bias;
```

## Evidence & Interactive Explorer

![GenAI Eval Noise Gate Overview](docs/evidence/eval_noise_gate_overview.png)

Open the interactive glassmorphic Statistical Eval Explorer on GitHub Pages (`index.html` and `docs/index.html`) to test live paired flip sliders with an updating flip-ratio bar chart, filter slices interactively, expand inline ADRs, switch Light/Dark glass modes, and copy the CLI command in one click.

## What This Cannot Measure

- **Semantic severity weighting**: All `pass -> fail` flips carry equal weight within a slice; catastrophic safety failures should additionally enforce zero-tolerance hard-fail unit tests.
- **Multi-turn conversational drift**: The paired schema evaluates single-turn prompt/response pairs rather than stateful multi-turn agent trajectories.
- **Non-deterministic sampling temperature**: Run candidates at `temperature = 0` or aggregate majority-vote outcomes across seeds before feeding paired binary results into the gate.

## Layout, Exit Codes, and Reproduction

```text
src/eval_noise_gate/   McNemar test, 95% CI, slice & judge audit, SQLite storage, CLI
experiments/           Deterministic 200-item paired benchmark and 3-experiment runner
sql/views.sql          SQLite slice flip, judge bias, and gate findings views
tests/                 8 unit and CLI tests (100.0% line coverage)
tools/                 Hygiene, lint, coverage, receipt verification, Pages builder
docs/adr/              3 Architecture Decision Records (ADR-001 through ADR-003)
```

- Exit `0`: Candidate clears statistical significance, regression asymmetry, slice regression, and judge bias gates (or `--allow-faults`).
- Exit `2`: One or more blocking statistical or governance violations detected.

### Full Reproduction Commands

```bash
make experiments   # Re-run all 3 statistical audits and refresh docs/metrics.json
make evidence      # Regenerate evidence chart and glassmorphic social preview
make pages         # Rebuild dual interactive glassmorphic GitHub Pages (/ and docs/)
make verify        # Run hygiene, lint, 100% coverage tests, and README receipt check
```

## Tech Stack & Architecture Decisions

- **Python 3.12 stdlib + SQLite**: Zero third-party runtime dependencies ensure reproducible CI/CD execution across Linux, macOS, and Windows (`verify.bat`).
- **ADRs**: See [ADR-001](docs/adr/ADR-001-paired-mcnemar-with-yates-correction.md), [ADR-002](docs/adr/ADR-002-slice-level-regression-asymmetry-cap.md), and [ADR-003](docs/adr/ADR-003-audit-llm-as-a-judge-inflation.md).

## The Pivot & Future Work

Next iterations can plug directly into Azure AI Foundry Evaluation SDK exports and MLflow/Databricks Mosaic AI Agent Evaluation tables, adding stratified bootstrap intervals for graded 1-5 rubric scores.
