"""Paired McNemar significance, 95% CI noise floor, regression asymmetry, and judge bias."""
from __future__ import annotations

import math
from dataclasses import dataclass

CHI2_CRIT_95 = 3.8415
Z_95 = 1.96


@dataclass(frozen=True)
class EvalItem:
    item_id: str
    slice_name: str
    baseline_pass: bool
    candidate_pass: bool
    judge_pass: bool
    human_pass: bool


@dataclass(frozen=True)
class SliceSummary:
    slice_name: str
    count: int
    baseline_pct: float
    candidate_pct: float
    net_delta_pct: float
    improvements: int
    regressions: int
    judge_inflation_pct: float


@dataclass(frozen=True)
class EvalFinding:
    code: str
    slice_name: str
    detail: str
    severity: str


@dataclass(frozen=True)
class EvalReport:
    total_items: int
    baseline_acc_pct: float
    candidate_acc_pct: float
    net_delta_pct: float
    ci95_low_pct: float
    ci95_high_pct: float
    improvements: int
    regressions: int
    mcnemar_stat: float
    statistically_significant: bool
    judge_inflation_pct: float
    judge_agreement_pct: float
    slices: list[SliceSummary]
    findings: list[EvalFinding]


def mcnemar_chi2(improvements: int, regressions: int) -> float:
    """Compute paired McNemar chi-square statistic."""
    discordant = improvements + regressions
    # Bug in v0.1.0: omits Yates continuity correction and crashes on discordant == 0
    return round(((improvements - regressions) ** 2) / discordant, 4)


def required_sample_size(mde_pct: float, discordant_rate: float = 0.20) -> int:
    """Minimum paired eval items required for 80% power at alpha=0.05."""
    if mde_pct <= 0:
        raise ValueError("mde_pct must be positive")
    delta = mde_pct / 100.0
    z_alpha = 1.96
    z_beta = 0.8416
    n = ((z_alpha + z_beta) ** 2) * discordant_rate / (delta ** 2)
    return int(math.ceil(n))


def evaluate_release(
    items: list[EvalItem],
    max_regression_rate_pct: float = 5.0,
    max_judge_inflation_pct: float = 4.0,
) -> EvalReport:
    """Evaluate candidate vs. baseline LLM outputs across statistical and governance gates."""
    if not items:
        raise ValueError("items cannot be empty")

    n = len(items)
    base_hits = sum(1 for i in items if i.baseline_pass)
    cand_hits = sum(1 for i in items if i.candidate_pass)
    improvements = sum(1 for i in items if not i.baseline_pass and i.candidate_pass)
    regressions = sum(1 for i in items if i.baseline_pass and not i.candidate_pass)

    base_pct = base_hits / n * 100.0
    cand_pct = cand_hits / n * 100.0
    delta = (cand_hits - base_hits) / n
    se = math.sqrt(max(0.0, ((improvements + regressions) / n - (delta ** 2)) / n))
    ci_low = (delta - Z_95 * se) * 100.0
    ci_high = (delta + Z_95 * se) * 100.0

    chi2 = mcnemar_chi2(improvements, regressions)
    significant = chi2 >= CHI2_CRIT_95 and delta > 0

    judge_hits = sum(1 for i in items if i.judge_pass)
    human_hits = sum(1 for i in items if i.human_pass)
    agree = sum(1 for i in items if i.judge_pass == i.human_pass)
    judge_inf = (judge_hits - human_hits) / n * 100.0
    judge_agree = agree / n * 100.0

    by_slice: dict[str, list[EvalItem]] = {}
    for it in items:
        by_slice.setdefault(it.slice_name, []).append(it)

    slices: list[SliceSummary] = []
    findings: list[EvalFinding] = []

    if not significant:
        findings.append(
            EvalFinding(
                "NOISE_FLOOR_NOT_CLEARED",
                "ALL",
                f"Delta {delta * 100.0:+.2f}% (95% CI [{ci_low:+.2f}%, {ci_high:+.2f}%]) "
                f"with McNemar chi2={chi2:.2f} < {CHI2_CRIT_95}",
                "BLOCK",
            )
        )

    reg_rate = regressions / n * 100.0
    if reg_rate > max_regression_rate_pct:
        findings.append(
            EvalFinding(
                "REGRESSION_ASYMMETRY_BREACH",
                "ALL",
                f"{regressions} pass->fail flips ({reg_rate:.2f}%) exceed "
                f"{max_regression_rate_pct:.2f}% cap",
                "BLOCK",
            )
        )

    if abs(judge_inf) > max_judge_inflation_pct:
        findings.append(
            EvalFinding(
                "JUDGE_DRIFT_DETECTED",
                "ALL",
                f"LLM-as-a-Judge inflation {judge_inf:+.2f}% exceeds "
                f"{max_judge_inflation_pct:.2f}% cap",
                "BLOCK",
            )
        )

    for s_name, s_items in sorted(by_slice.items()):
        sn = len(s_items)
        sb = sum(1 for i in s_items if i.baseline_pass) / sn * 100.0
        sc = sum(1 for i in s_items if i.candidate_pass) / sn * 100.0
        si = sum(1 for i in s_items if not i.baseline_pass and i.candidate_pass)
        sr = sum(1 for i in s_items if i.baseline_pass and not i.candidate_pass)
        sj = (sum(1 for i in s_items if i.judge_pass) - sum(1 for i in s_items if i.human_pass))
        sj_pct = sj / sn * 100.0
        slices.append(
            SliceSummary(
                slice_name=s_name,
                count=sn,
                baseline_pct=round(sb, 2),
                candidate_pct=round(sc, 2),
                net_delta_pct=round(sc - sb, 2),
                improvements=si,
                regressions=sr,
                judge_inflation_pct=round(sj_pct, 2),
            )
        )
        if sc - sb < -5.0:
            findings.append(
                EvalFinding(
                    "SLICE_REGRESSION_ALERT",
                    s_name,
                    f"Slice {s_name} regressed by {sc - sb:.2f}% ({sr} regressions)",
                    "BLOCK",
                )
            )

    return EvalReport(
        total_items=n,
        baseline_acc_pct=round(base_pct, 2),
        candidate_acc_pct=round(cand_pct, 2),
        net_delta_pct=round(delta * 100.0, 2),
        ci95_low_pct=round(ci_low, 2),
        ci95_high_pct=round(ci_high, 2),
        improvements=improvements,
        regressions=regressions,
        mcnemar_stat=chi2,
        statistically_significant=significant,
        judge_inflation_pct=round(judge_inf, 2),
        judge_agreement_pct=round(judge_agree, 2),
        slices=slices,
        findings=findings,
    )
