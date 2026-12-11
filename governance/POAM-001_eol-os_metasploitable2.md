# POA&M-001 — End-of-Life Operating System on Metasploitable 2

| Field | Value |
|---|---|
| ID | POA&M-001 |
| Issue | #1, End-of-life OS (Ubuntu 8.04) |
| Asset | Metasploitable 2, `10.10.10.100`, lab network `lab-net` |
| Weakness | Operating system out of vendor support since 2013; no security patches |
| Identified | 24 Nov 2026, OpenVAS Run 1 (NC-OpenVAS-MS2); also reported by Qualys QID 105604 (Potential), 25 Nov 2026 |
| Tier and policy deadline | P1, fix within 7 days: **1 Dec 2026** |
| Can the deadline be met? | No. A rebuild or replacement takes longer than 7 days |
| Scheduled completion | **31 Dec 2026** |
| Point of contact | Lanre Oluokun |
| Resources needed | None beyond lab time; replacement images are free |
| Status | Open |

## Bottom line

The operating system cannot be patched, so the only real fix is to retire or replace the host. That cannot happen inside the 7-day P1 deadline. The host is contained by 1 Dec 2026 instead, and replaced by 31 Dec 2026. The gap between the two dates is an accepted interim risk.

## Milestones

| # | Milestone | Due | Status | Evidence |
|---|---|---|---|---|
| M1 | Contain: confirm internal-network-only and pfSense egress block | 1 Dec 2026 | Met early, 23 Nov 2026 | Before/after ping screenshot; VirtualBox network setting |
| M2 | Decide: retire, or replace with a supported target (Metasploitable 3 or patched Ubuntu 26.04.1) | 15 Dec 2026 | **Met 10 Dec 2026** (5 days early) — decision: **retire, no replacement** | Decision recorded below |
| M2b | Confirm on 1 Jan 2027 that the host is gone. If it is still running, the two P2 TLS items superseded on 6 Dec (issues 11 and 13) revert to overdue and need a fix or an acceptance within seven days | 1 Jan 2027 | **Met early, 10 Dec 2026** — host removed, so the reversion condition can no longer fire | [nmap: host down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png) |
| M3 | Retire or replace the host | 31 Dec 2026 | **Met 10 Dec 2026** (21 days early) | VM removed from VirtualBox; [nmap confirms host down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png) |
| M4 | Re-scan to confirm the EOL finding is gone | 7 Jan 2027 | **Closed 10 Dec 2026 — superseded by retirement.** No re-scan is possible or needed: the asset no longer exists, so the finding is removed by avoidance rather than remediation | [nmap: 0 hosts up on 10.10.10.100](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png) |

## Decision, 10 December 2026 — retire, no replacement

M2 asked whether to retire the host or replace it with a supported target. **Retire, with no replacement.**

The host existed to give the scanners something to find. It did that: it produced the Phase 1 baseline, the credentialed-versus-non-credentialed comparison, and eleven P1 findings that drove the remediation cycle. It had also accumulated two P1 risk acceptances running on a 90-day clock against a 30-day policy cap (R-02, R-09), both of which close with the asset.

Replacing it would mean rebuilding a deliberately vulnerable host and re-accepting the same risks to produce findings the lab has already demonstrated. The remaining lab — Kali, pfSense, the Qualys appliance and a clean Ubuntu target — carries no deliberately vulnerable asset, which is the correct end state for a programme that has finished its scanning phase.

**Retirement is a risk treatment of Avoid**, not a lapse. It is recorded as such against R-05 in the [risk register](RISK-REGISTER.md).

### Last action before removal

The host was kept alive long enough to run one outstanding control test — R-15 action 2, open since 5 December, which required a target on `lab-net` to be running. See the [risk register](RISK-REGISTER.md) entry for R-15: the test **confirmed a control gap** rather than clearing one, and that gap survives the retirement.

## Interim risk (1 Dec to 31 Dec 2026)

Between the policy deadline and replacement, the unpatched OS remains. Accepted for that window on the same conditions as RA-001: internal network only, egress blocked at pfSense, no real data. If any condition fails, the host is powered off until replacement.

## Note on the fix

Metasploitable 2 is deliberately vulnerable. "Fixing" it by upgrading would destroy it as a scanner target. So M3 means replacing it with a supported target, not patching it. The scan comparisons already captured from it are kept as evidence.

## Framework mapping

- **NIST SP 800-53 Rev. 5:** CA-5 (Plan of Action and Milestones), SI-2 (Flaw Remediation), SA-22 (Unsupported System Components), SC-7 (Boundary Protection).
- **NIST CSF 2.0:** ID.RA-06 (risk responses chosen, prioritised, planned, tracked and communicated).
- **CIS Controls v8:** 2.2 (Ensure authorized software is currently supported).

## Change log

| Date | Change |
|---|---|
| 26 Nov 2026 | Created. M1 recorded as met on 23 Nov 2026. |
| 27 Nov 2026 | Signed. |

## Sign-off

System owner: Lanre Oluokun   Date: 27 Nov 2026

Approver (authorizing official): Lanre Oluokun   Date: 27 Nov 2026

*Signed electronically by typing the name above. Owner and approver are the same person in this one-person lab; in an organisation they are separate roles.*
