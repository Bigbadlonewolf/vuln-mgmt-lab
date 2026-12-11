# Vulnerability Management Lab

![Vulnerability Management Lab: MTTR 1.6 days, 10 of 10 P1 fixed on time, OpenVAS critical findings 11 to 2, no KEV left unmanaged](dashboard/social-preview.png)

**Status:** Phase 1 (one server, non-credentialed) finished 27 Nov 2026. **Phase 2 (enterprise) in progress:** three servers owned by simulated business units, credentialed scans done, Windows patching next.

**Start here:** [Executive dashboard](DASHBOARD.md) · [Prioritisation dashboard](dashboard/priority/PRIORITY-DASHBOARD.md) · [One-page brief](business/BISO-BRIEF.md) · [How metrics are counted](METRICS.md) · [Evidence index](EVIDENCE.md)

## In one paragraph

I built a small, isolated lab network and pointed three security scanners at one deliberately weak Linux server. The scanners found 11 urgent problems. I fixed 10 of them within 0 to 3 days, against a 7-day target. The eleventh could not be fixed without breaking the server's purpose, so I accepted that risk in writing. I then re-scanned with all three scanners to prove each fix worked. The re-scans caught two fixes that were incomplete. Both were corrected.

## Results

| Measure | Before | After |
|---|---|---|
| Open network ports | 28 | 12 |
| OpenVAS: critical / high findings | 11 / 8 | 2 / 3 |
| Nessus: critical / high findings | 7 / 4 | 2 / 1 |
| Qualys: confirmed findings (most severe level) | 74 (4) | 51 (0) |
| Urgent (P1) tickets fixed on time | | 10 of 10 |
| Average time to fix (MTTR) | | 1.6 days |
| Urgent problems accepted as risk | | 1 |

Metrics are counted per ticket. See [METRICS.md](METRICS.md) for the method and why the issue register shows different figures.

**How the problems were fixed:** turned off 4 unsafe services, changed the settings of 4, replaced 2 weak keys or certificates. Nothing was patched, because the server's operating system stopped getting updates in 2013.

## Words used in this repo

| Term | Meaning |
|---|---|
| Vulnerability | A weakness an attacker could use |
| Scanner | A tool that checks a computer for known weaknesses |
| CVSS | A 0 to 10 score for how bad a weakness is |
| EPSS | The chance (0 to 1) that attackers will use a weakness in the next 30 days |
| CISA KEV | A US government list of weaknesses attackers are already using |
| P1, P2, P3, P4 | Priority. P1 is the most urgent |
| Ticket | A work order: what to fix, by when, and how to prove it |
| Risk acceptance | A signed decision to live with a risk, with a reason and conditions |
| POA&M | Plan of action and milestones: a dated plan for a problem that cannot be fixed now |
| Non-credentialed scan | The scanner looks from outside, without logging in |
| Credentialed scan | The scanner logs in and checks from inside |

## The situation

The target is Metasploitable 2, a Linux server built to be insecure for training. It runs Ubuntu 8.04 from 2008. It sits on a private lab network. A firewall stops it from reaching the internet. It holds no real data.

## The problem

Each scanner saw a different picture. None saw everything.

| | OpenVAS | Qualys | Nessus |
|---|---|---|---|
| Findings | 54 | 308 (74 confirmed, 234 guesses from version numbers; all-ports scan) | 28 |
| Found that the others missed | A web exploit that worked, a file upload that worked, weak database and remote-desktop passwords | A DNS flaw on the KEV list, a file-transfer service leaking the password file, a default admin login | Encryption keys that can be guessed |
| Main blind spot | Its default port list missed one service | Most results are guesses | Hides version-based findings, so it missed backdoors and default logins |

## How I worked through it

1. **Scan** with three tools, then scan all 65,535 ports to see what the defaults missed.
2. **Check each weakness** against CVSS, EPSS and the KEV list.
3. **Group** hundreds of findings into 17 problems, one fix each.
4. **Set a priority and a deadline** using a written rule:

   | Priority | Rule | Fix within |
   |---|---|---|
   | P1 | On the KEV list, or the scanner proved it works | 7 days |
   | P2 | High score (CVSS 7+) or likely to be used (EPSS 0.10+) | 30 days |
   | P3 | Weak settings | 90 days |
   | P4 | Low impact | 180 days |

5. **Write a ticket** for each P1. In a company, the security team writes the ticket and the system administrator fixes it. Here I did both jobs, so the hand-off is written down.
6. **Fix and test** each one from the attacker's side. Example: after closing a port, try to connect and show it is refused.
7. **Re-scan.** A ticket closes only when a re-scan shows the problem gone.

## What the re-scans caught

- **Half a fix.** One problem was weak keys in two places: the remote login service and the email and database encryption. The first fix covered only the remote login. Nessus still flagged the rest. Fixed the next day.
- **The wrong passwords.** I changed the passwords for the database and admin web page. OpenVAS showed the server's own user accounts still had default passwords. Fixed the same day. Nessus never tested those logins, so trusting one scanner would have closed this too early.
- **A fix that broke things.** Turning off one service stopped an attack on the KEV list, and also took down the training websites on the server. I undid the change within minutes and accepted the risk in writing, because the server exists to run those websites.

## Phase 2: enterprise vulnerability management

| Goal | Status | Where |
|---|---|---|
| Add Ubuntu Server and Windows Server | **Done**: Ubuntu 26.04 (Payments) and Windows Server 2022 (Retail Banking), fixed addresses, scan accounts | [assets](config/assets.csv) |
| Credentialed scans | **Done with Nessus**: all three servers logged in. Windows: 25 critical, 48 high. OpenVAS logins failed and are recorded as a gap | [scans/credentialed](scans/credentialed/) |
| Automate CVE, KEV and EPSS enrichment in Python | **Done**: `vmtriage`, 10 tests passing in GitHub Actions; weekly KEV/EPSS refresh runs every Monday (first run 30 Nov passed) | [tools/](tools/) |
| Prioritisation dashboard | **Done** (generated by the tool; shown on baseline data until credentialed scans arrive) | [dashboard](dashboard/priority/PRIORITY-DASHBOARD.md) |
| SLA and MTTR reporting | **Done**: computed by the tool from the ticket log, per business unit | [tickets](data/tickets.csv), [method](METRICS.md) |
| Business-unit ownership and risk approval | **Done** (simulated): owners, RACI, who may accept which risk, escalation, approval log | [ownership](governance/OWNERSHIP-AND-APPROVALS.md), [log](data/risk-approvals.csv) |

**Credentialed headline:** the Windows server looked clean from outside. With a login, Nessus found 25 critical missing updates on it. A credentialed scan that quietly fails looks exactly like a clean server, so every login result was checked before the numbers were trusted. [Read the write-up](scans/credentialed/README.md).

**Control gap found 2 Dec:** preparing the Windows patch revealed that the firewall's internet block covered only the original server, and the firewall still had its factory admin password. Both are logged as P1 findings and are being fixed. [Details](scans/credentialed/README.md#a-control-gap-found-while-preparing-the-patch).

**The tool in one line:** scanner CSV in, ranked and owned work list out, with KEV, EPSS, due date and approver on every row.

```bash
PYTHONPATH=tools python -m vmtriage enrich <scanner exports...> --out findings.csv
PYTHONPATH=tools python -m vmtriage metrics data/tickets.csv
PYTHONPATH=tools python -m vmtriage dashboard findings.csv data/tickets.csv --out dashboard/priority
```

## Lab network

![Lab network: pfSense joins Kali, the Qualys scanner and the targets on an internal network; outbound traffic from the target is blocked](architecture/lab-network.png)

Rules and details: [architecture/NETWORK.md](architecture/NETWORK.md).

## Screenshots

| Before: Nessus finds 7 critical problems | After: backdoor ports refused from the attacker's machine |
|---|---|
| ![Nessus Run 3 before fixes: 7 critical findings](scans/non-credentialed/nessus/2026-11-26_nessus-run3-ungrouped-1.png) | ![Kali: ports 21 and 1524 refused](evidence/2026-11-26_kali-vt001-ports-21-1524-refused.png) |
| **After: Nessus final re-scan, 2 critical left** | **A fix that broke the training site (rolled back)** |
| ![Nessus Run 3c after fixes](scans/non-credentialed/nessus/2026-11-27_nessus-run3c-ungrouped-1.png) | ![DVWA returning HTTP 500 after PHP-CGI was disabled](evidence/2026-11-26_kali-vt010-dvwa-broken-500.png) |
| **Listening ports after the fixes** | **New certificate on mail and database ports** |
| ![netstat after fixes](evidence/2026-11-26_ms2-netstat-after-1.png) | ![New TLS certificate on ports 25 and 5432](evidence/2026-11-27_kali-vt011-smtp-postgres-new-cert.png) |

More: [evidence index](EVIDENCE.md).

## Program documents

Each role in a security program leaves a record. These are the records for this lab.

| Role | Document | What it answers |
|---|---|---|
| Business leader | [Executive dashboard](DASHBOARD.md), [one-page brief](business/BISO-BRIEF.md) | What changed, what it cost, what decisions are needed |
| Security architect | [Network](architecture/NETWORK.md), [threat model](architecture/THREAT-MODEL-STRIDE.md), [decision records](architecture/adr/) | How the lab is built, what could go wrong, why each choice was made |
| Policy owner | [POL-001 remediation standard](governance/POL-001_vulnerability-remediation-standard.md) | How fast each priority must be fixed, and how a fix is proved |
| Vulnerability manager | [Remediation register](governance/REMEDIATION-REGISTER.md), [tickets](governance/TICKETS-P1_metasploitable2.md), [prioritisation tool](tools/) | Every issue, deadline, fix date, and the time-to-fix metrics |
| Risk manager | [Ownership and approvals](governance/OWNERSHIP-AND-APPROVALS.md), [risk register](governance/RISK-REGISTER.md), [RA-001](governance/RA-001_risk-acceptance_training-apps.md), [RA-002](governance/RA-002_risk-acceptance_ssh-legacy-algorithms.md), [risk appetite and KRIs](governance/RISK-APPETITE.md), [control dependency review](governance/CONTROL-DEPENDENCY.md), [FAIR estimate for R-13](governance/FAIR-R13_payments-egress.md) | Which risks remain, who owns them, why they are accepted, which are outside appetite, and what the accepted risks all depend on |
| System security officer | [System security plan](governance/SSP-LITE.md), [POA&M-001](governance/POAM-001_eol-os_metasploitable2.md) | What is in scope, how it is monitored, the plan for what cannot be fixed now |
| Compliance | [Control mapping](governance/CONTROL-MAPPING.md) | Which NIST, CIS, ISO 27001 and NYDFS controls the work supports |

## Records

| File | What it is |
|---|---|
| [Scan results](scans/) | Every scan report, split into non-credentialed and credentialed |
| [Build report](reports/BUILD-REPORT.md) | Step-by-step record with screenshots (also as [Word](reports/2026-11-25_VM-Lab-Build-Report.docx)) |
| [Evidence index](EVIDENCE.md) | Every screenshot, by date, tied to its ticket |
| [Data](data/) | CVE, KEV and EPSS lists, workbooks, remediation register CSV |

The work follows NIST CSF 2.0 (ID.RA-06, GV.RM), NIST SP 800-53 (RA-5, RA-7, SI-2, CA-5, SC-7) and NIST IR 8286.

## What is still open

| Problem | Plan |
|---|---|
| Outdated operating system (critical) | **Retired 10 Dec 2026**, 21 days early (POA&M-001 M3) |
| Old encryption on email and database ports | **Permanently superseded 10 Dec 2026** — the host was retired 14 days before the P2 deadline, so the reversion condition can no longer fire. Not fixed; treated by Avoid |
| PHP web exploit on the KEV list | Accepted (RA-001) |
| Training websites | Accepted (RA-001) |
| Old remote-login encryption | Accepted (RA-002) |

## Limits

- One person played every role: security, system admin, risk owner and approver. The signed documents say so.
- Passwords set during the fixes are for this lab only.
- EPSS scores came from a public copy of the official data, so they are close but not exact.
- The free Nessus version cannot export reports, so Nessus results are screenshots.
- No dollar value is given for the risk. The server holds no data, so the loss would be zero.

## Lab setup

| Machine | Job | Address |
|---|---|---|
| pfSense | Firewall; blocks the target from the internet | 10.10.10.1 |
| Kali Linux | Runs OpenVAS and Nessus | 10.10.10.101 |
| Qualys scanner | Runs Qualys | 10.10.10.102 |
| ~~Metasploitable 2~~ | The target | 10.10.10.100 — **decommissioned 10 Dec 2026** |

All machines run in VirtualBox on one PC (Intel i7-8700, 64 GB memory).

## Licence

Text and images: [CC BY 4.0](LICENSE). Scanner reports belong to their tools' output formats and are shared as evidence.

## Next

1. Install Ubuntu Server (Payments) and Windows Server (Retail Banking).
2. Credentialed scans with all three scanners against all three servers, fed through `vmtriage`.
3. ~~Retire Metasploitable 2 by 31 Dec 2026.~~ **Done 10 Dec 2026**, along with the Windows Server target. Both assets decommissioned; see the status note below.

---

## Status, 10 December 2026 — both targets decommissioned

The Windows Server and Metasploitable targets have been removed from the lab.

**Windows Server 2022 (10.10.10.51)** would not take its updates. Six attempts between 27 November and 10 December all failed the same way: the servicing operation stalls partway and never completes, while the operating system stays responsive. Memory, CPU and disk were each ruled out with evidence. The final attempt used the offline route — the package copied in from the admin host so the egress block was never lifted — and failed too. The build number never moved off 20348.587, which dates from February 2022.

**Metasploitable 2 (10.10.10.100)** was retired as planned, 21 days early. It had done its job: the Phase 1 baseline, the credentialed-versus-non-credentialed comparison, and eleven P1 findings that drove the remediation cycle. It was also carrying two P1 risk acceptances running on a 90-day clock against a 30-day policy cap. Both close with the asset.

Decommissioning is the risk treatment **Avoid**. It is not remediation, and nothing fixed by removing the asset is counted as fixed.

### What was harvested before deletion

A host that is gone cannot be tested, so three things were done while the VMs still existed:

- **A final credentialed re-scan of the Windows server**, closing POA&M-002 M4 fourteen days early and before the Nessus licence expires on 26 December.
- **The last open control test**, R-15 action 2, which required a live target on the lab network.
- **Final state evidence** for both hosts.

### The one thing that got worse

R-15 action 2 asked whether a host on the lab network can reach the pfSense management interface. It can — ports 443 and 80 both open. The firewall enforcing the egress block is administratively reachable from the hosts it contains, and until 5 December that admin page still had its factory default password.

That finding **survives the decommissioning**, because Ubuntu remains on the same network and the same path exists from it. It is the top open item in the [risk register](governance/RISK-REGISTER.md), with a fix dated 17 December.

### The one thing that got better

**pfSense was upgraded 2.8.1 → 2.9.2** the same evening, taking the base system from FreeBSD 15 to FreeBSD 16. Ten minutes, no rollback needed. It is the first item in the [remediation register](governance/REMEDIATION-REGISTER.md#infrastructure-remediation-10-december-2026--pfsense-upgraded-to-292) closed by patching rather than by retiring the asset — everything else closed tonight closed by deletion.

It also sharpens R-15 rather than softening it. The only enforcement point left in the lab is now fully current and still administratively reachable from the network it contains. There is no version gap standing beside that finding any more.

Two checks remain before the upgrade is called verified: confirming the package set with `pkg-static info` rather than the dashboard's version string, and confirming the LAN egress-block rule survived.

### What the lab is now

Kali, pfSense 2.9.2 and the Qualys appliance, plus one clean Ubuntu target with no findings. There is nothing left to scan. The next decision is whether Phase 3 introduces new targets or takes a different direction, and it is worth making deliberately rather than by default.
