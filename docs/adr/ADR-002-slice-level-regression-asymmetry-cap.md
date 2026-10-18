# ADR-002: Block Releases on Regression Asymmetry and Slice Regressions

## Status
Accepted

## Context
A candidate prompt can post a positive aggregate delta while breaking high-stakes policy compliance items (`pass -> fail` flips).

## Decision
Enforce both a portfolio-wide regression cap (`5.0%` default) and a per-slice `-5.0%` regression alert (`SLICE_REGRESSION_ALERT`).

## Consequences
High-risk slices such as `policy_compliance` cannot be silently traded away for easier summarization gains.
