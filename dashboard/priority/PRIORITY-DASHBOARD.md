# Vulnerability prioritisation dashboard

**Generated 2026-11-27 by `tools/vmtriage` from:** `data/findings-enriched-baseline.csv`, `data/tickets.csv`

> Demonstration on the baseline scans taken before any fixes (OpenVAS Run 1, 24 Nov; Qualys Run 2b, 26 Nov), so most findings shown here have since been fixed. It will be regenerated from the credentialed scans of all three servers. The SLA and MTTR section uses the live ticket data.

Rules: [POL-001](../../governance/POL-001_vulnerability-remediation-standard.md). Owners: [asset register](../../config/assets.csv). Metrics method: [METRICS.md](../../METRICS.md).

## Key numbers

| P1 findings | P2 findings | KEV findings | MTTR | SLA compliance | Past due | Exceptions |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **22** | **176** | **7** | **1.6 days** | **100%** | **0** | **1** |

![Open findings by priority and business unit](./tier-by-bu.png)

![CVSS against EPSS, KEV highlighted](./epss-vs-cvss.png)

## Fix first: top 15

| # | Priority | Due | Business unit | Host | Port | Finding | CVSS | EPSS | KEV | Proven |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 8009/tcp | Apache Tomcat AJP RCE Vulnerability (Ghostcat) - Active Check | 9.8 | 0.99 | Y | Y |
| 2 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 80/tcp | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - Active Check | 7.5 | 1.00 | Y | Y |
| 3 | P1 | 2026-12-01 | Security Training | metasploitable.localdomain | 53/tcp | ISC BIND Denial of Service (DoS) Vulnerability (CVE-2015-5477) | 7.5 | 1.00 | Y | N |
| 4 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 6200/tcp | vsftpd Compromised Source Packages Backdoor Vulnerability - Active Che | 9.8 | 0.96 | N | Y |
| 5 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 21/tcp | vsftpd Compromised Source Packages Backdoor Vulnerability - Active Che | 9.8 | 0.96 | N | Y |
| 6 | P1 | 2026-12-01 | Security Training | metasploitable.localdomain | 3632/tcp | Distcc Daemon Command Execution Vulnerability | 9.5 | 0.87 | N | Y |
| 7 | P1 | 2026-12-01 | Security Training | metasploitable.localdomain | 8180/tcp | Apache Tomcat Web Application Manager Accessible Using Default Credent | 9.5 | 0.79 | N | Y |
| 8 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 1099/tcp | Java RMI Server Insecure Default Configuration RCE Vulnerability - Act | 7.5 | 0.76 | N | Y |
| 9 | P1 | 2026-12-01 | Security Training | metasploitable.localdomain | 80/tcp | TWiki TWikiUsers Remote Arbitrary Command Execution Vulnerability | 7.5 | 0.71 | N | Y |
| 10 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 2121/tcp | FTP Brute Force Logins With Default Credentials Reporting | 7.5 | 0.53 | N | Y |
| 11 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 21/tcp | FTP Brute Force Logins With Default Credentials Reporting | 7.5 | 0.53 | N | Y |
| 12 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 445/tcp | Samba 3.0.0 <= 3.0.25rc3 MS-RPC Remote Shell Command Execution Vulnera | 6.0 | 0.50 | N | Y |
| 13 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 8787/tcp | Distributed Ruby (dRuby/DRb) Multiple RCE Vulnerabilities | 10.0 | 0.00 | N | Y |
| 14 | P1 | 2026-12-01 | Security Training | 10.10.10.100 | 1524/tcp | Possible Backdoor: Ingreslock | 10.0 | 0.00 | N | Y |
| 15 | P1 | 2026-12-01 | Security Training | metasploitable.localdomain | 1524/tcp | Remote Shell Present Vulnerability | 9.5 | 0.00 | N | Y |

## SLA and MTTR by business unit

![SLA status by business unit](./sla-by-bu.png)

| Business unit | Tickets | Fixed | MTTR (days) | On time | Past due | Exceptions | Reopened |
|---|---|---|---|---|---|---|---|
| Security Training | 11 | 10 | 1.6 | 10 of 10 | 0 | 1 | 1 |

## How a finding is prioritised

1. **P1** if a CVE is on the CISA KEV list and the scanner confirmed it (not a version guess), or the scanner proved it works.
2. **P2** if CVSS is 7.0 or more, or EPSS is 0.10 or more.
3. **P3** if CVSS is 4.0 to 6.9. **P4** otherwise.
4. **Business criticality:** a High-criticality asset moves up one tier.
5. **Within a tier**, rank by: KEV, then EPSS, then CVSS, then asset criticality.
6. **Duplicates** (same host, port and CVE from two scanners) count once.

Qualys rows with no CVSS score in the export use a value from their severity band (3.5, 5.5, 7.5 or 9.5), which is why the scatter shows vertical columns. Proof of exploitation is detected from scanner wording, so an analyst confirms every P1 before a ticket is raised.
