# Product requirements — Vulnerability Management Programme

| | |
|---|---|
| **Owner** | Lanre Oluokun — product owner and programme manager |
| **Status** | Closed. Written at closure, 20 December 2026 |
| **Programme** | 20 November – 20 December 2026 |
| **Supersedes** | Nothing. This is the first written requirements document for this programme |

> **This document is a reconstruction, not a charter.** It was written on 20 December 2026, after the programme finished, from the decisions actually made and recorded in the [ADRs](architecture/adr/), the [risk register](governance/RISK-REGISTER.md) and the [evidence log](EVIDENCE.md). It is not backdated and it did not steer the work. The final section states what a real up-front PRD would have changed, which is the only honest reason to write one late.

---

## 1. Problem

A vulnerability management programme is easy to describe and hard to evidence. Most descriptions of one are a tool list and a screenshot of a dashboard. They do not show the decisions: what gets fixed first and on what rule, what happens when a fix fails, who accepts a risk that cannot be closed, and how anyone knows the fix worked.

There was no environment in which to practise those decisions and no record that would survive someone checking it.

## 2. Goal

Run a complete vulnerability management cycle on an estate under the operator's own control, and produce a record where every claim resolves to dated evidence.

**Done means:** a reader can pick any number in the repository and follow it to the scan, ticket or screenshot it came from — including the numbers that are unflattering.

## 3. Non-goals

| Not in scope | Why |
|---|---|
| Production-realistic scale | Three hosts. The programme demonstrates method, not capacity. Stated wherever a metric appears |
| Segregation of duties | One person is scanner, ticket-raiser, fixer and verifier. Disclosed, not engineered away |
| Container and pipeline scanning | Running hosts only, after deployment. Named as the successor programme |
| Red-team or exploitation beyond proof | Verification is from the attacker's side, but the objective is remediation, not compromise |
| Real personal data | The estate carries simulated data only. No DPIA is triggered; see §9 |

## 4. Users

| User | What they need from the programme |
|---|---|
| **Simulated business unit owners** — Security Training, Payments, Retail Banking | To know what is exposed on assets they own, and to be asked before a fix changes their service |
| **Board Risk Committee (simulated)** | Risk position against stated appetite, and a short list of decisions to make |
| **A successor** | Enough written record to pick the programme up without the author |
| **A reviewer checking the work** | Every claim traceable to evidence, including the gaps |

## 5. Requirements

### Functional

| ID | Requirement | Met by |
|---|---|---|
| F-1 | Discover every listening service on every in-scope host, not only the scanner's default port list | All 65,535 ports scanned; default lists shown to miss services |
| F-2 | Scan with more than one engine, so engine blind spots are visible rather than assumed away | [ADR-002](architecture/adr/ADR-002-use-three-scanners-not-one.md) — OpenVAS, Nessus, Qualys |
| F-3 | Scan with credentials as well as without, and record the difference | [Credentialed scans](scans/credentialed/README.md). Windows was clean from outside and carried 25 critical / 48 high once logged in |
| F-4 | Rank findings by evidence of real-world exploitation before CVSS | [ADR-003](architecture/adr/ADR-003-rank-by-kev-and-proven-exploitation-first-then-cvss-and-epss.md) — CISA KEV and proven exploitation first, then CVSS and EPSS |
| F-5 | Set fix deadlines from a written rule, not from judgement per finding | [POL-001](governance/POL-001_vulnerability-remediation-standard.md) — P1 7 days, P2 30, P3 90, P4 180 |
| F-6 | Raise a ticket per P1 as an explicit hand-off, even where one person holds both roles | [P1 tickets](governance/TICKETS-P1_metasploitable2.md) |
| F-7 | Close a ticket only on a re-scan by the engine that raised it | [ADR-005](architecture/adr/ADR-005-close-tickets-only-after-originating-scanner-rescan.md). One ticket failed re-scan and reopened (VT-003) |
| F-8 | Where a finding cannot be fixed, contain it and accept it in writing with an expiry | [ADR-006](architecture/adr/ADR-006-contain-a-server-that-cannot-be-patched.md), RA-001 to RA-003, POA&M-001 and 002 |
| F-9 | Maintain a risk register with an explicit treatment per risk under a recognised taxonomy | [Risk register](governance/RISK-REGISTER.md), NIST IR 8286 treatments |
| F-10 | Express at least one risk in monetary terms, with assumptions shown | [FAIR R-13](governance/FAIR-R13_payments-egress.md) — about $120,000 to $24,000 expected annual loss. Inputs simulated |
| F-11 | Record architectural decisions, including decisions not to act | Nine ADRs. [ADR-008](architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md) declines to weaken the scanner host in order to measure it |
| F-12 | Map controls to the frameworks a regulated reader expects | [Control mapping](governance/CONTROL-MAPPING.md) — NIST CSF 2.0, 800-53 Rev 5, CIS v8, ISO 27001:2022, NYDFS Part 500 |

### Non-functional

| ID | Requirement | Met by |
|---|---|---|
| N-1 | The estate cannot reach the internet or the host network | [ADR-001](architecture/adr/ADR-001-isolate-the-lab-and-block-the-targets-outbound-traffic.md). Later found incomplete — the block covered one host, recorded as R-13 and fixed |
| N-2 | The control plane is not reachable from the assets it controls | [ADR-007](architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md). This was violated for most of the programme and recorded as R-15, the only risk ever outside appetite |
| N-3 | Scanner health is verified by function, not by process state | [ADR-009](architecture/adr/ADR-009-check-that-the-scanner-works-not-that-its-processes-exist.md), written after the platform failed for up to a day with every indicator green |
| N-4 | Credentials, device identifiers and licence keys never enter the repository | Enforced per commit. Scan accounts are named; no password is recorded anywhere |
| N-5 | Metric definitions are published before the metrics are quoted | [METRICS.md](METRICS.md). Two defensible figures existed (10 of 10, and 6 of 6); both are shown with the unit each counts |

## 6. Success metrics

| Metric | Target | Result |
|---|---|---|
| P1 deadline compliance, fixed tickets | 100% | **10 of 10** |
| Mean time to remediate, per ticket | ≤ 7 days | **1.6 days** |
| Mean time to verified close | — | **2.4 days** |
| KEV CVEs open without signed exception | 0 | **0** |
| Risks outside appetite at closure | 0 | **0** |
| Claims in the repository without linked evidence | 0 | **0** |

**Read these with [METRICS.md](METRICS.md) and the caveat below, not instead of them.** Eight of nineteen risks closed under *Avoid* — the asset was retired. That treatment is available to a lab and almost never to a bank. These figures evidence method, not scale.

## 7. Milestones

| Phase | Dates | Delivered |
|---|---|---|
| **1 — Single host, non-credentialed** | 20–27 Nov 2026 | Ports 28 → 12. OpenVAS critical/high 11/8 → 2/3. Nessus 7/4 → 2/1. Qualys 74 confirmed (4 most severe) → 51 (0) |
| **2 — Three hosts, business units, credentialed** | 28 Nov – 11 Dec 2026 | Credentialed scanning. Three firewall control gaps found and closed (R-13, R-14, R-15). One host contained and accepted when it would not patch, then retired |
| **3 — Closure** | 12–20 Dec 2026 | Register reconciled. Platform outage investigated and written up. Run 9 retest. Every open item dispositioned rather than declared resolved |

## 8. Constraints

- **Host capacity.** The machine crashes above roughly 10 vCPU. Three power-offs on record. Scanners run one at a time, and targets do not change between runs on the same comparison.
- **Commercial licences.** Nessus and Qualys run on time-limited free tiers. Recorded as R-10. The Qualys account lapsed before closure and could not be renewed without a purchase.
- **One operator.** No segregation of duties. Every metric inherits this.
- **Simulated business units.** Owners, approvers and appetites are written, not consulted.

## 9. Data protection

No DPIA is required. The estate processes no personal data: the Payments host carries simulated customer financial records created for the lab, with no real data subject behind any record. This is recorded here so the absence is a stated finding rather than an omission. A successor programme scanning real repositories must revisit it.

## 10. Risks to the programme

Distinct from the security risks on the register.

| Risk | What happened |
|---|---|
| A measurement window closes when a control changes, and nobody notices | **Occurred twice.** ADR-007 removed the scanner's route to the firewall, so the firewall carries no assessment across the whole programme. The Windows non-credentialed baseline was lost when the host was retired before one was taken |
| The platform fails while reporting success | **Occurred.** Disk exhaustion stopped the database for up to a day. All four services reported `active` while the daemon crash-looped. ADR-009 followed |
| A record cites another record that closes without telling it | **Occurred.** Four register rows pointed at acceptances that had closed. Caught by reading two documents side by side nine days later, not by any control |
| A fault is diagnosed after the conditions that caused it are gone | **Occurred.** Run 5's authentication failure was retested on 20 December and the credentials were ruled out, but the cause cannot now be identified — the feed and the whole service stack changed in between |

## 11. What shipped against what a real PRD would have required

The honest delta, and the reason this document is worth writing late.

| An up-front PRD would have required | What happened without it |
|---|---|
| A baseline captured for every host in both credentialed and non-credentialed modes, before any control change | Two permanent gaps: the firewall was never scanned, and the Windows non-credentialed baseline was never taken. A third was caught in time — the Payments host had a credentialed assessment and no non-credentialed baseline when this document was written. [Run 10](scans/non-credentialed/README.md) took it that evening, hours before teardown. It should not have needed catching |
| A named exit criterion per phase | Phases closed on judgement. Defensible each time, but not pre-stated, so "complete" means something slightly different in each phase |
| A stated retention rule for scan artefacts before the first scan | POA&M-002's Run 5 medium count is permanently unrecorded. The number existed and was not captured |
| A dependency walk when any cited record closes | Reference rot in four register rows, found by hand |

**The pattern across all four is the same.** Each is a measurement or a record that was available at one moment and not taken, and could not be recovered later. None of them needed a bigger estate, more tooling or more time. They needed the requirement written down before the moment passed. That is what a PRD is for, and it is why this one is dated at closure and labelled as such rather than quietly dated 20 November.

---

*Governance function: NIST CSF 2.0 GV. Risk treatment taxonomy: NIST IR 8286. Control mapping: [NIST CSF 2.0 / 800-53 Rev 5 / CIS v8 / ISO 27001:2022 / NYDFS Part 500](governance/CONTROL-MAPPING.md).*
