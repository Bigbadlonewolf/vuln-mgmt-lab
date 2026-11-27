# ADR-005: Close a ticket only after a re-scan by the scanner that found it

| Status | Date | Owner |
|---|---|---|
| Accepted | 27 Nov 2026 | Lanre Oluokun |

## Context

After the first re-scan, Nessus showed a clean result for a ticket whose findings came from OpenVAS. OpenVAS later showed the fix was incomplete.

## Decision

A ticket closes only when the scanner that made the original finding no longer reports it, plus an attacker-side test.

## Consequences

- Caught the incomplete VT-003 fix.
- Each cycle needs all three scanners.
- Written into POL-001 section 4.

## Options rejected

- Close on the fixer's word: rejected, no independent check.
- Close on any scanner's clean result: rejected, proved unreliable here.
