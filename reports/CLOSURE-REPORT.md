# Programme closure report

**DRAFT — pending the closure actions of 19–20 December 2026.** Items marked `[TBC]` are filled from those results.

| | |
|---|---|
| Programme | Vulnerability Management, simulated three-business-unit estate |
| Ran | 20 November 2026 – closure in progress |
| Closed | `[TEARDOWN DATE]` |
| Closure type | **Complete, with residual items dispositioned** — not "all resolved" |
| Successor | Container and pipeline scanning, separate charter |

---

## Bottom line

The programme ran a full vulnerability management lifecycle end to end and produced the artifacts of one: a written remediation standard, a risk register with signed acceptances, a POA&M, control mappings against five frameworks, nine architecture decision records and a dated evidence log behind every claim.

It closes with **nothing outside risk appetite, no KEV-listed vulnerability open without a signed exception, and every P1 ticket remediated and verified by a re-scan from the scanner that raised it.**

It also closes with eight of nineteen risks resolved by deleting the asset, one scope area never scanned, and one scanner capability never proven. Those are stated below rather than omitted.

---

## What the programme did

| | |
|---|---|
| Scanners | OpenVAS, Nessus Essentials, Qualys Community Edition |
| Scan runs | 7 numbered runs with sub-runs, 24 Nov – 18 Dec |
| Hosts in scope | 3 targets, 3 infrastructure systems |
| Findings worked | 14 issues from the first scan, 12 tickets raised |
| Risks managed | 19 |
| Risk acceptances signed | 3 (RA-001, RA-002, RA-003) |
| POA&Ms | 2 |
| Architecture decisions | 9 |

### Metrics

Counted per ticket, per the standard in [METRICS.md](../METRICS.md).

| Metric | Value |
|---|---|
| Mean time to remediate | **1.6 days** (10 tickets) |
| Mean time to verified close | **2.4 days** |
| P1 deadline compliance, fixed tickets | **10 of 10** |
| Open past due at closure | **0** |
| Reopened after failed re-scan | **1** (VT-003) |
| Closed by exception rather than fix | 1 accepted, 1 POA&M |
| KEV CVEs open without signed exception | **0** |

**Read these against the register, not instead of it.** "10 of 10 on time" describes the tickets that were fixed. Issues 1 and 5 were P1 items that passed their 1 December deadline unfixed and were closed nine days later by retiring the host. The [remediation register](../governance/REMEDIATION-REGISTER.md) carries the full picture.

---

## The three things worth reading the repo for

**1. A control that was reachable from what it contained.** Every risk acceptance in the register rested on a firewall egress block. The firewall's administration page answered to any host on the network it policed — so any accepted risk could have been used to switch off the control that made it acceptable. Rated High/High, the only risk ever recorded outside appetite, closed six days early by moving administration to an out-of-band interface. [ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md), R-15.

**2. A server that could not be patched.** Four failed attempts on the Retail Banking file server. Contained at the network layer, formally accepted for 30 days under RA-003 with conditions and a re-check trigger, then retired at expiry and recorded as **Avoid** — not as a remediation. [ADR-006](../architecture/adr/ADR-006-contain-a-server-that-cannot-be-patched.md).

**3. Three scans that reported success while doing nothing.** The same failure in three forms:

| When | What reported success | What was happening |
|---|---|---|
| Run 4, 27 Nov | A credentialed scan completing normally | The login had silently failed. A clean-looking server was an unauthenticated scan |
| Run 6, 12 Dec | A scan named "non-credentialed" finishing in 8 minutes | It had authenticated, and the network port scan never ran |
| 18 Dec | Four services `active`, `gvm-start` reporting "already running" | The database behind all of them had been dead for up to a day |

The rule that came out of all three: **the thing reporting success is not the thing doing the work.** [ADR-009](../architecture/adr/ADR-009-check-that-the-scanner-works-not-that-its-processes-exist.md).

---

## The caveat that governs every metric above

Of nineteen risks, **eight close under Avoid — the asset was retired.** Metasploitable 2 and the Windows file server went on 10 December; the remaining estate goes at closure.

The remediation register already states it: *"Nine of the fourteen rows end in a retired asset. A remediation statistic that counted those as successes would be measuring the delete key."*

Deletion is a legitimate treatment under NIST IR 8286 and real programmes use it. But a lab can retire anything, and a bank can retire almost nothing. **The method demonstrated here is transferable; the completion rate is not.** A reader should weight the ADRs, the register and the evidence log above the headline percentages.

---

## Open items at closure, and how each is dispositioned

| Item | Disposition |
|---|---|
| **R-06** — service account holds unrestricted privilege on the Payments host; compensating controls cite a closed acceptance | `[TBC — resolve or close as Avoid on teardown]` |
| **R-10** — scanner licence expiry, 26 Dec | **Moot.** The estate ceases to exist before the licence does |
| **R-18** — platform can fail silently | **Carried forward** to the successor programme. The failure mode is tooling-independent |
| **R-19** — appliance neither patchable nor inspectable | Closed as **Avoid** on teardown. The finding and the reasoning stand as a documented blind-spot class |
| **VT-012** — ICMP timestamp on the scanner appliance, P4, due Jun 2027 | Closed as **Avoid** on teardown. Opened 18 Dec, closed by deletion — an honest illustration of the caveat above |
| **CONTROL-DEPENDENCY action 4** — egress block is a host list, not a default-deny subnet rule | `[TBC]` |
| **CONTROL-DEPENDENCY action 5** — overtaken | **Carried forward** as a design principle |
| **CONTROL-DEPENDENCY action 6** — no live acceptance carried a re-check trigger | **Addressed in part.** R-18 and R-19 were written with triggers. Earlier acceptances were not |
| **pfSense never scanned** — POL-001 names it in scope | **Permanent scope gap.** Recorded 19 Dec 2026, see below. Not scanned before retirement and now unrecoverable |
| **OpenVAS credentialed never proven** — Run 5 failed on all three hosts, cause never found | `[TBC — test against the Payments host on 19 Dec, or record as permanently unanswered]` |
| **Run 8 credentialed infrastructure scan** | **Not applicable.** Would have required weakening the scanner host to measure it. [ADR-008](../architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md) |
| **Windows non-credentialed baseline** | **Permanent gap.** The host was retired before one was taken. Recorded, not recoverable |
| **POA&M-002 Run 5 medium count** | Not recorded. Remains not recorded; no number is invented to close it |
| `config/assets.csv` **lists only the three targets**, not the scanner or firewall systems that were later brought into scope | `[TBC — reconcile or note as a known inventory gap]` |

Three of these — the pfSense scope gap, the Windows baseline and the Run 5 question — are the ones a careful reader will find. All three are stated here before they are found.

### Permanent scope gap: the firewall was never scanned

POL-001 puts the firewall in scope. It was never scanned, and on retirement it never will be.

The reason is a consequence of fixing something else. Until 11 December the firewall's administration interface answered to any host on lab-net, which is the condition R-15 recorded as the only risk outside appetite. [ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md) closed it by moving administration to an out-of-band management network reachable only from the host workstation.

That closure also removed the scanner's path to the target. From 11 December a scan launched from lab-net measured a blocked route rather than the firewall, and scanning it properly would have needed a scanner interface on the management network — which would have partly undone what R-15 bought. The design question was opened and never resolved before the estate was retired.

**So the firewall carries no vulnerability assessment of any kind across the programme's life.** Anything it was running, patched or unpatched, is unknown and stays unknown.

This is the second permanent gap created the same way as the first. The Windows non-credentialed baseline was lost because the host was retired before anyone took one. Both follow the same pattern: a decision that was correct on its own terms closed a measurement window that nobody noticed was closing.

The transferable lesson, and the one a successor programme should carry: **when a control change alters what can be scanned, the baseline is taken before the change, not after.** Neither of these gaps needed to exist.

---

## What a successor picks up

**Carries over:** the remediation standard and its P1–P4 tiers, the metric definitions, the control mapping across five frameworks, the KEV-and-EPSS prioritisation method, the rule that a ticket closes only on a re-scan by the scanner that raised it, and the three health checks from ADR-009.

**Does not carry over:** the estate, the tooling, the threat model, and any statistic computed on a lab that could delete its own problems.

**The gap the successor addresses:** this programme scanned running hosts after deployment. Container and image scanning moves the same discipline into the build, against the lab's own repositories — a real estate rather than a simulated one.

---

## Teardown record

| System | Address | Retired | Confirmed |
|---|---|---|---|
| metasploitable | 10.10.10.100 | 10 Dec 2026 | [nmap, host down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png) |
| winsrv-target | 10.10.10.51 | 10 Dec 2026 | As above |
| ubuntu-target | 10.10.10.50 | `[TBC]` | `[TBC]` |
| lab-qualys-scanner | 10.10.10.102 | `[TBC]` | `[TBC]` |
| kali (scanner host) | 10.10.10.101 | `[TBC]` | `[TBC]` |
| pfSense | 10.10.10.1 / 192.168.56.10 | `[TBC]` | `[TBC]` |

---

*Closure governed under NIST IR 8286 risk treatment taxonomy and NIST CSF 2.0 Govern. Board report: [CISO-BOARD-REPORT.md](../governance/CISO-BOARD-REPORT.md).*
