# ADR-002: Use three scanners, not one

| Status | Date | Owner |
|---|---|---|
| Accepted | 24 Nov 2026 | Lanre Oluokun |

## Context

Scanners detect differently. A single tool's clean result can hide real problems.

## Decision

Scan with OpenVAS, Qualys Community Edition and Nessus Essentials. Compare results. Re-scan each fix with the scanner that found it.

## Consequences

- Two incomplete fixes were caught (VT-003, VT-011) that one scanner would have missed.
- More work per cycle: three runs, one at a time.
- All three are free tiers, with limits: Nessus Essentials cannot export, Qualys CE caps assets.

## Options rejected

- One scanner only: rejected, each tool missed findings the others proved.
- Commercial licences: rejected, no budget for a lab.
