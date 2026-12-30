# Vulnerability Management Lab

![Vulnerability Management Lab: MTTR 1.6 days per ticket, 10 of 11 P1 tickets fixed and 1 accepted, OpenVAS critical findings 11 to 2, no KEV left unmanaged](dashboard/social-preview.png)

**Status: Programme closed 20 Dec 2026. The lab has been torn down.** One month (20 Nov – 20 Dec 2026), three scanners (OpenVAS, Nessus, Qualys), three simulated business units. 10 of 11 urgent (P1) tickets fixed on time, one accepted in writing, mean time to fix 1.6 days, every fix proved by a re-scan. 10 of 19 risks closed by retiring the machine, not by fixing it, so read the numbers as evidence of method, not scale.

This is a home lab, not production. One person played every role, and every finding is from deliberately vulnerable lab machines. Every claim links to dated evidence.

**Start here:** [Executive summary](reports/EXECUTIVE-SUMMARY.md) · [Closure report](reports/CLOSURE-REPORT.md) · [Risk register](governance/RISK-REGISTER.md) · [Executive dashboard](DASHBOARD.md) · [Evidence index](EVIDENCE.md)

## In one paragraph

I built an isolated lab network and ran a vulnerability management program on it, end to end. I scanned it with three tools, ranked findings by what attackers actually use (CISA KEV, EPSS), not by CVSS alone, fixed the urgent ones on a deadline, and closed tickets only when a re-scan proved the fix. In Phase 1 I fixed 10 of 11 urgent tickets in 0 to 3 days and accepted the other in writing. In Phase 2 I added two servers owned by simulated business units and switched to credentialed scans. That exposed problems the outside scans missed, and it uncovered three firewall control gaps (R-13, R-14, R-15), all closed. When a server could not be patched, I contained it, accepted the risk in writing for 30 days, and then retired it.

## What got fixed

![10 of 11 urgent tickets were fixed within 3 days, against a 7-day limit. One was accepted in writing. 8 of 14 issues ended because the server was deleted](dashboard/outcomes.png)

**[Open the live page](https://bigbadlonewolf.github.io/vuln-mgmt-lab/dashboard/outcomes.html)**: one tab each for executives, system owners and analysts. It is built from [the tickets](data/tickets.csv), [how each issue ended](data/issue-outcomes.csv) and [the first scans](data/findings-enriched-baseline.csv) by [this script](tools/outcome_page.py).

## Results

### Phase 1: one server, non-credentialed scans (finished 27 Nov 2026)

| Measure | Before | After |
|---|---|---|
| Open network ports | 28 | 12 |
| OpenVAS: critical / high | 11 / 8 | 2 / 3 |
| Nessus: critical / high | 7 / 4 | 2 / 1 |
| Qualys: confirmed findings (most severe level) | 74 (4) | 51 (0) |
| Urgent (P1) tickets fixed on time | | 10 of 11 |
| Mean time to fix (MTTR) | | 1.6 days per ticket |
| Urgent problems accepted as risk | | 1 ([RA-001](governance/RA-001_risk-acceptance_training-apps.md)) |

Read those two figures with the register, not instead of it. They count tickets, which is the standard set in [METRICS.md](METRICS.md). Counted by issue instead, the [remediation register](governance/REMEDIATION-REGISTER.md) shows 6 issues fully fixed at an average of 2.2 days, and two P1 issues — end-of-life OS, and the remainder of a partial fix — that passed their 1 December deadline unfixed and were closed on 10 December by retiring the host. That is the risk treatment Avoid, not a fix, and the register says so on the row.

### Phase 2: three servers, three simulated business units (finished 11 Dec 2026)

| What happened | Result | Record |
|---|---|---|
| Added Ubuntu 26.04 (Payments) and Windows Server 2022 (Retail Banking) | Fixed addresses, scan accounts, owners and approvers per business unit | [assets](config/assets.csv), [ownership](governance/OWNERSHIP-AND-APPROVALS.md) |
| Credentialed Nessus scans of all three servers | Windows looked clean from outside; logged in, the first credentialed scan found **25 critical and 48 high** missing updates. On Metasploitable the login revealed Shellshock | [write-up](scans/credentialed/README.md) |
| OpenVAS credentialed logins | Failed on all three servers; cause not found after about 3 hours. Recorded as a gap, not hidden | [scans/credentialed](scans/credentialed/) |
| Control gap found while preparing a patch | The internet block covered only the first server, and the firewall still had its factory admin password. Both rated P1 and **closed within four days** (R-13, R-14) | [risk register](governance/RISK-REGISTER.md) |
| Windows would not patch | Repeated update attempts failed. **Contained** (no internet, inbound from the admin box only), **accepted for 30 days**, given a dated fix plan | [RA-003](governance/RA-003_risk-acceptance_unpatched-windows-server.md), [POA&M-002](governance/POAM-002_patch-failure_winsrv-target.md), [ADR-006](architecture/adr/ADR-006-contain-a-server-that-cannot-be-patched.md) |
| Firewall admin page reachable from the network it protects (R-15) | Admin interface moved to a separate management network; lab hosts blocked from it. **Closed 11 Dec, six days early**, verified from the lab hosts | [ADR-007](architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md), [evidence](evidence/2026-12-11_ubuntu-target-blocked-from-pfsense-admin.png) |
| Both vulnerable targets retired 10 Dec | Recorded as the risk treatment **Avoid**, not counted as fixes | [remediation register](governance/REMEDIATION-REGISTER.md) |
| Loss estimate | A FAIR model for the egress gap: about $120,000 → $24,000 expected annual loss after one firewall rule. **All inputs simulated**; the method is the point | [FAIR R-13](governance/FAIR-R13_payments-egress.md) |
| Where the risk stands now | No risk in the register is outside appetite. R-06, the scan account with full admin rights, was never fixed. It ended when the server was deleted | [risk register](governance/RISK-REGISTER.md) |

## How I worked

1. **Scan** with OpenVAS, Nessus and Qualys, then all 65,535 ports to see what the default port lists missed.
2. **Enrich** every weakness with CVSS, EPSS and CISA KEV status.
3. **Group** hundreds of findings into problems that need one fix each.
4. **Set priority and deadline** by a written rule ([POL-001](governance/POL-001_vulnerability-remediation-standard.md)):

   | Priority | Rule | Fix within |
   |---|---|---|
   | P1 | On the KEV list, or the scanner proved it works | 7 days |
   | P2 | CVSS 7+ or EPSS 0.10+ | 30 days |
   | P3 | Weak settings | 90 days |
   | P4 | Low impact | 180 days |

5. **Ticket** each P1, as a hand-off from vulnerability manager to system owner. Here one person did both jobs, so the hand-off is written down.
6. **Fix and test from the attacker's side**, for example by showing a closed port refuses a connection.
7. **Close only on a re-scan** by the scanner that found the problem.

## What the re-scans and credentialed scans caught

- **Half a fix.** Weak keys existed in two places. The first fix covered one. Nessus flagged the rest.
- **The wrong passwords.** Changing the database and admin passwords wasn't enough. OpenVAS found the server's own user accounts still on defaults. Nessus never tested those logins.
- **A fix that broke the business.** Disabling PHP-CGI stopped a KEV-listed exploit and took down the training sites. I rolled it back within minutes and accepted the risk in writing.
- **A failed login looks like a clean server.** Only one of three credentialed logins worked first time, so every login result was checked before any finding count was trusted.

## The tool: `vmtriage`

Scanner CSV in, ranked and owned work list out, with KEV, EPSS, due date, owner and approver on every row. Twenty tests run in GitHub Actions; KEV and EPSS data refresh every Monday. [Docs](tools/README.md).

```bash
PYTHONPATH=tools python -m vmtriage enrich <scanner exports...> --out findings.csv
PYTHONPATH=tools python -m vmtriage metrics data/tickets.csv
PYTHONPATH=tools python -m vmtriage dashboard findings.csv data/tickets.csv --out dashboard/priority
```

The [prioritisation dashboard](dashboard/priority/PRIORITY-DASHBOARD.md) shows the Phase 1 baseline. It can't be regenerated from the Phase 2 credentialed scans, because the free edition of Nessus can't export CSV and the OpenVAS logins failed.

## Lab network

![Lab network: pfSense sits on the internal lab network with Kali, the Qualys appliance and the Ubuntu target, while its admin interface sits on a separate management network reachable only from the Windows host; outbound traffic from the target and firewall admin access from lab-net are both blocked](architecture/lab-network.png)

Rules and details: [architecture/NETWORK.md](architecture/NETWORK.md). The firewall's admin interface sits on a separate management network as of 11 Dec 2026, so no lab host can reach it. The diagram is generated from the mermaid source in `NETWORK.md` and was redrawn on 12 Dec 2026 to show that change and to drop the two targets retired on 10 Dec.

## Screenshots

| Before: Nessus finds 7 critical problems | After: backdoor ports refused from the attacker's machine |
|---|---|
| ![Nessus Run 3 before fixes](scans/non-credentialed/nessus/2026-11-26_nessus-run3-ungrouped-1.png) | ![Kali: ports 21 and 1524 refused](evidence/2026-11-26_kali-vt001-ports-21-1524-refused.png) |
| **Credentialed scan of the "clean" Windows server** | **Lab host blocked from the firewall admin page (R-15 closed)** |
| ![Nessus credentialed comparison, Windows](evidence/2026-12-10_run4-nessus-cred-comparison-25crit-48high.png) | ![Ubuntu target blocked from pfSense admin](evidence/2026-12-11_ubuntu-target-blocked-from-pfsense-admin.png) |

More: [evidence index](EVIDENCE.md).

## Program records

| Role | Records |
|---|---|
| Business leader | [Executive dashboard](DASHBOARD.md), [one-page brief](business/BISO-BRIEF.md) |
| Security architect | [Network](architecture/NETWORK.md), [threat model](architecture/THREAT-MODEL-STRIDE.md), [decision records ADR-001 to 007](architecture/adr/) |
| Policy owner | [POL-001 remediation standard](governance/POL-001_vulnerability-remediation-standard.md) |
| Vulnerability manager | [Remediation register](governance/REMEDIATION-REGISTER.md), [P1 tickets](governance/TICKETS-P1_metasploitable2.md), [`vmtriage`](tools/) |
| Risk manager | [Risk register](governance/RISK-REGISTER.md), [risk appetite and KRIs](governance/RISK-APPETITE.md), [RA-001](governance/RA-001_risk-acceptance_training-apps.md), [RA-002](governance/RA-002_risk-acceptance_ssh-legacy-algorithms.md), [RA-003](governance/RA-003_risk-acceptance_unpatched-windows-server.md), [ownership and approvals](governance/OWNERSHIP-AND-APPROVALS.md), [control dependency review](governance/CONTROL-DEPENDENCY.md), [FAIR estimate](governance/FAIR-R13_payments-egress.md) |
| System security officer | [System security plan](governance/SSP-LITE.md), [POA&M-001](governance/POAM-001_eol-os_metasploitable2.md), [POA&M-002](governance/POAM-002_patch-failure_winsrv-target.md) |
| Compliance | [Control mapping](governance/CONTROL-MAPPING.md): NIST CSF 2.0, NIST SP 800-53, CIS Controls v8, ISO 27001, NYDFS Part 500 (indicative, not an audit opinion) |
| CISO | [Board risk report](governance/CISO-BOARD-REPORT.md), [executive summary](reports/EXECUTIVE-SUMMARY.md) |
| Security programme manager | [Requirements (PRD)](PRD.md), [closure report](reports/CLOSURE-REPORT.md) |

Also: [all scan reports](scans/), [step-by-step build report](reports/BUILD-REPORT.md), [data files](data/).

## Limits

- One person played every role: security, system admin, risk owner and approver. The signed documents say so.
- All findings come from lab machines, some built to be vulnerable. None are real-world or production findings.
- Phase 1 scans were non-credentialed. Phase 2 credentialed results come from Nessus only.
- EPSS scores came from a public copy of the official data, so they are close but not exact.
- Free Nessus can't export reports, so Nessus results are screenshots.
- The one dollar figure (FAIR, R-13) uses simulated inputs.

## Status at closure

The programme is closed. Open items were dispositioned at closure, not left running. The full list is in the [closure report](reports/CLOSURE-REPORT.md). The main ones:

- The firewall was never scanned. Moving its admin page off the lab network ([ADR-007](architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md)) also removed the scanner's path to it. Recorded as a permanent scope gap.
- Kali and pfSense retirement is shown by hypervisor state only, because Kali was the machine that ran every other host-down check.
- Phase 3 (container and pipeline scanning) would be a separate project. Not started.

## Lab setup

The lab was retired on 20 Dec 2026. This is what it ran on.

| Machine | Job | Address |
|---|---|---|
| pfSense 2.9.2 | Firewall; blocks targets from the internet; admin on a separate management network. Retired 20 Dec 2026 | 10.10.10.1 (admin on 192.168.56.10) |
| Kali Linux | Runs OpenVAS and Nessus. Retired 20 Dec 2026 | 10.10.10.101 |
| Qualys scanner | Runs Qualys. Retired 20 Dec 2026 | 10.10.10.102 |
| Ubuntu 26.04 (Payments) | Target. 0 critical and 0 high, one minor finding, at the last credentialed scan on 30 Nov 2026. Retired 20 Dec 2026 | 10.10.10.50 |
| Metasploitable 2, Windows Server 2022 | Targets, retired 10 Dec 2026 | 10.10.10.100, 10.10.10.51 |

All machines run in VirtualBox on one PC.

## Licence

Text and images: [CC BY 4.0](LICENSE). Scanner reports are shared as evidence.
