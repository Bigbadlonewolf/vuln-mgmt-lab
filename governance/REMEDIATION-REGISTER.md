# Remediation register

Exported from the live tracker on 27 Nov 2026. Issue numbers come from the first OpenVAS scan (24 Nov). Due date = scan date + the days allowed for the tier ([POL-001](POL-001_vulnerability-remediation-standard.md)). CSV copy: [data/remediation-register.csv](../data/remediation-register.csv).

This is the **inventory view**: every issue from the first scan, any priority. Issue-level figures: 6 issues fully fixed, all on time, average 2.2 days (clock from 24 Nov).

**Headline metrics are counted per ticket, not per issue.** Ticket view: MTTR 1.6 days, 10 of 10 on time. Why the two differ, and the standard used: [METRICS.md](../METRICS.md).

| # | Issue | Tier | Due | Fixed | Days to fix | Met deadline | Why this tier | KEV | Max EPSS | Scan confirmed | Fix | Status / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | End-of-life OS (Ubuntu 8.04) | P1 | 2026-12-01 |  |  |  | No vendor fixes since 2013 | - | - | Yes | Retire or replace | Contained 23 Nov (isolated network, egress blocked). Retirement under POA&M-001 by 31 Dec 2026 |
| 2 | Backdoors (vsftpd, Ingreslock, UnrealIRCd) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan got a root shell | N | 0.96184 | Yes, root shell | Disable services | VT-001. Verified by Nessus 3b, OpenVAS 1b, Qualys 2c |
| 3 | Remote code execution, no login (DistCC, dRuby, Java RMI, r-services) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan ran commands | N | 0.87359 | Yes | Disable services | VT-002. Verified by OpenVAS 1b, Qualys 2c |
| 4 | Default or weak logins | P1 | 2026-12-01 | 2026-11-27 | 3 | Y | Scan logged in | N | 0.53338 | Yes, logged in | Change passwords, lock accounts | VT-003. Reopened after OpenVAS 1b (OS accounts), re-fixed same day, verified by OpenVAS 1c. msfadmin default kept (RA-001 amendment 2) |
| 5 | Outdated web software (Ghostcat, PHP-CGI and others) | P1 | 2026-12-01 |  |  |  | 2 CVEs in KEV; PHP-CGI exploited by scan | Y | 0.99998 | Yes | Mitigate / accept | Ghostcat mitigated (VT-004, verified). PHP-CGI accepted (VT-010, RA-001 amendment 1). Version findings under POA&M-001 |
| 6 | Web server misconfiguration (PUT upload, TRACE) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | PUT upload worked | N | 0.37022 | Yes | Harden Apache | VT-005. Verified by Nessus 3b, OpenVAS 1b. /doc listing and phpinfo remain |
| 7 | Deliberately vulnerable apps (DVWA, Mutillidae) | Accepted | 2027-02-22 |  |  |  | Kept as training targets | N | 0.0307 | Yes | None | RA-001, review 22 Feb 2027 |
| 8 | Samba command execution, null session | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan ran a command | N | 0.49759 | Yes | Reconfigure | VT-006. Verified by Nessus 3b, OpenVAS 1b, Qualys 2c. SMB signing not enforced (P3) |
| 9 | UnrealIRCd | P2 | 2026-12-24 | 2026-11-26 | 2 | Y | CVSS 8.1, not proven | N | 0.0127 | Version only | Disable | Closed with VT-001 |
| 10 | Cleartext protocols (Telnet, FTP, VNC) | P3 | 2027-02-22 |  |  |  | Configuration weakness | - | - | Config check | Replace with encrypted versions | Open |
| 11 | PostgreSQL TLS (5432) | P2 | 2026-12-24 |  |  | Superseded | EPSS 0.99999 (POODLE), not proven | N | 0.99999 | Config check | TLS config + new cert | Weak-key cert replaced (VT-011, verified). Old protocols and ciphers **superseded by retirement — PERMANENT from 10 Dec 2026**. The host was decommissioned 14 days before this deadline, so the reversion condition can never fire |
| 12 | SSH crypto (22) | P3 | 2027-02-22 |  |  |  | Configuration weakness | - | - | Config check | Replace host key; accept algorithms | Weak host key replaced (VT-009, verified). Legacy algorithms accepted (RA-002) |
| 13 | SMTP (25) | P2 | 2026-12-24 |  |  | Superseded | EPSS 0.33, not proven | N | 0.33341 | Version/config check | Patch and reconfigure | Weak-key cert replaced (VT-011, verified). STARTTLS injection and VRFY **superseded by retirement — PERMANENT from 10 Dec 2026**, 14 days before this deadline |
| 14 | Network information leaks | P4 | 2027-05-23 |  |  |  | Low impact | N | 0.32154 | Yes | sysctl / firewall, or accept | Open |

## Decision, 6 Dec 2026: the P2 TLS items are superseded, not missed

**Issues 11 and 13 will not be fixed.** Both are due 24 Dec 2026. Metasploitable is removed on 31 Dec 2026 under [POA&M-001](POAM-001_eol-os_metasploitable2.md) M3. Hardening TLS on a host that is deleted seven days later buys seven days of protection on a system that holds no data, cannot reach the internet, and exists only as a scanner target.

**Why this is a decision and not a slipped deadline.** The difference matters. A slipped deadline is a fix that did not happen. This is a treatment change recorded before the due date, with a reason, an owner and a condition, which is what NIST IR 8286 expects when circumstances change between the decision and the deadline. The treatment moves from **mitigate** to **avoid**: the weakness goes away with the host.

**What was already fixed.** Both issues were partly remediated on 27 Nov. VT-011 replaced the Debian weak-key certificate they shared, verified by Nessus Run 3c. What remains is the old protocol and cipher configuration, plus STARTTLS command injection and VRFY on port 25. None of these was proven exploitable by any scanner; all three were raised on version or configuration checks.

**The condition.** This holds only while the retirement holds.

> If Metasploitable is still running on **1 Jan 2027**, issues 11 and 13 return as open P2 items, already past their deadline, and must be fixed or formally accepted within seven days.

That condition is the point. Superseding work because a host is going away is sound; superseding it because a host is *supposed* to be going away, and then not checking, is how findings quietly disappear.

**Recorded in:** risk register R-05 (treatment changed to Avoid), POA&M-001 (M2 decision), this register.

**Decided by:** Lanre Oluokun, as risk manager. Approver for a P2 treatment change under the [approval matrix](OWNERSHIP-AND-APPROVALS.md) is the business-unit head: Head of Security Training (simulated). Same person; see R-07.

## Update, 10 December 2026 — the supersession is now permanent

The 6 December decision made issues 11 and 13 superseded *conditionally*: if Metasploitable were still running on 1 January 2027, both would revert to overdue P2 items needing a fix or a formal acceptance within seven days.

**The host was decommissioned on 10 December 2026**, fourteen days before the 24 December deadline and three weeks before the reversion date. The condition can no longer fire. Both issues close as superseded by **Avoid**.

Neither was fixed. That is the honest record: the deadline would have been missed, and the asset was retired before it arrived. Retiring an asset is a legitimate treatment, but it is not remediation, and these two rows are not counted toward the remediation statistics.
