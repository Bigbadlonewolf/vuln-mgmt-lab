# ADR-004: Keep old SSH encryption so scanners can log in

| Status | Date | Owner |
|---|---|---|
| Accepted | 26 Nov 2026 | Lanre Oluokun |

## Context

OpenSSH 4.7 on the target has almost no modern algorithms. Removing the old ones would likely stop credentialed scans from logging in.

## Decision

Replace the weak host key (VT-009). Keep the old key exchange, ciphers and MACs. Accept the residual risk in RA-002.

## Consequences

- Credentialed scans remain possible.
- Residual risk is low on an isolated network.
- Closes early if a credentialed scan proves the old algorithms are not needed.

## Options rejected

- Strip the old algorithms: rejected, likely blocks scanning.
- Turn SSH off: rejected, credentialed scans need it.
