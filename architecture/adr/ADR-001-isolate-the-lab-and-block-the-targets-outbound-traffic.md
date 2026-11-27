# ADR-001: Isolate the lab and block the target's outbound traffic

| Status | Date | Owner |
|---|---|---|
| Accepted | 20 Nov 2026 | Lanre Oluokun |

## Context

The target is built to be insecure. If it were taken over, it could attack other systems or the internet.

## Decision

Put every target on an internal VirtualBox network (`lab-net`). Route it only through pfSense. Block all outbound traffic from targets. Let only the Qualys appliance reach its cloud service.

## Consequences

- The weak server cannot reach the internet, even if compromised.
- Every risk acceptance can rely on this condition.
- Targets cannot download updates or tools. That is intended.

## Options rejected

- Run targets on the host's normal network: rejected, exposes the home network.
- Use only VirtualBox host-only networking: rejected, no firewall rules or logs.
