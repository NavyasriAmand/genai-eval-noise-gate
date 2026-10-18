# ADR-001: Use Paired McNemar Test With Yates Continuity Correction

## Status
Accepted

## Context
Comparing two LLM prompts on the same evaluation set produces paired binary outcomes. Unpaired two-proportion z-tests ignore item correlation, while uncorrected McNemar chi-square overstates significance on small discordant counts.

## Decision
Apply paired McNemar chi-square with Yates continuity correction `(max(0, |b-c| - 1))^2 / (b+c)` and return `0.0` cleanly when `b + c == 0`.

## Consequences
Eliminates false promotions driven by small-sample noise and prevents division-by-zero crashes on identical candidates.
