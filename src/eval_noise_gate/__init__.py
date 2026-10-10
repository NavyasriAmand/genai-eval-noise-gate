"""Statistical LLM evaluation promotion gate for Azure AI Foundry and Databricks GenAI."""

from eval_noise_gate.engine import (
    EvalFinding,
    EvalItem,
    EvalReport,
    SliceSummary,
    evaluate_release,
    mcnemar_chi2,
    required_sample_size,
)

__all__ = [
    "EvalFinding",
    "EvalItem",
    "EvalReport",
    "SliceSummary",
    "evaluate_release",
    "mcnemar_chi2",
    "required_sample_size",
]
