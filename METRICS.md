# How the metrics are counted

## Why two numbers appeared: 10 of 10 and 6 of 6

Both were correct. They counted different things.

| | "10 of 10 on time" | "6 of 6 on time, MTTR 2.2 days" |
|---|---|---|
| Unit counted | **Tickets.** One ticket = one fix action | **Issues.** One issue = a group of findings from the first OpenVAS scan |
| Source | [Tickets](governance/TICKETS-P1_metasploitable2.md) | [Remediation register](governance/REMEDIATION-REGISTER.md) (exported from the tracker) |
| Clock starts | When any scanner first found the problem (24, 25 or 26 Nov) | 24 Nov for every issue (first OpenVAS scan) |
| Scope | P1 tickets only, including problems found later by Qualys and Nessus | The 14 issues from the first scan, any priority |
| Excludes | VT-010 (accepted) | Issues not fully fixed: #1 (POA&M), #5 (partly fixed, partly accepted), #7 (accepted), open P2 to P4 items |
| Result | 10 fixed, 10 on time, MTTR 1.6 days | 6 fully fixed, 6 on time, MTTR 2.2 days |

Why they differ:

- **Different units.** One issue can need several tickets. Issue #5 (outdated web software) produced VT-004 (Ghostcat, fixed) and VT-010 (PHP-CGI, accepted), so it is not "fully fixed".
- **Problems found later.** BIND and TFTP (found by Qualys on 25 Nov) and the weak Debian keys (found by Nessus on 26 Nov) have tickets but no issue line from the first scan.
- **Different start dates.** The issue view starts every clock on 24 Nov. The ticket view starts each clock when that problem was first seen. That is why ticket MTTR (1.6) is lower than issue MTTR (2.2).

## The standard from now on

**Headline metrics are counted per ticket.** A ticket is the unit of work, so it is what deadlines and time-to-fix measure. The issue register stays as the inventory of everything found, including P2 to P4 items.

| Metric | Definition | Current value |
|---|---|---|
| **MTTR (mean time to remediate)** | Average days from first detection by any scanner to the fix being applied, for fixed tickets | **1.6 days** (10 tickets) |
| **Mean time to verified close** | Average days from first detection to the re-scan that closed the ticket | **2.4 days** (10 tickets) |
| **Deadline compliance** | Fixed tickets fixed by their deadline, divided by all fixed tickets | **10 of 10 (100%)** |
| **Open past due** | Tickets past their deadline and not fixed | **0** |
| **Exceptions** | Tickets closed by risk acceptance or POA&M instead of a fix. Counted separately, never in MTTR | **1 accepted (VT-010), 1 POA&M (end-of-life OS)** |
| **Reopened** | Tickets that failed re-scan after being marked fixed | **1 (VT-003)** |
| **KEV exposure** | KEV CVEs confirmed by a scan and still open without a signed exception | **0** |

Rules:

1. **Clock starts** on the date of the first scan, from any scanner, that reported the problem.
2. **Clock stops for MTTR** on the date the fix was applied. A separate clock stops on the verified-close date.
3. **A reopened ticket** keeps its original start date. Its fix date becomes the date of the fix that passed re-scan.
4. **Accepted and POA&M items** are reported as exceptions, never as fixed and never in MTTR. Including them would make MTTR look better than the work was.
5. **Days** are calendar days. A fix applied the same day as detection counts as 0.

## Per ticket

| Ticket | Problem | First detected | By | Fixed | Days to fix | Verified closed | Days to close | Deadline | On time |
|---|---|---|---|---|---|---|---|---|---|
| VT-001 | Backdoors | 24 Nov | OpenVAS | 26 Nov | 2 | 27 Nov | 3 | 1 Dec | Yes |
| VT-002 | Remote services, no login | 24 Nov | OpenVAS | 26 Nov | 2 | 27 Nov | 3 | 1 Dec | Yes |
| VT-003 | Default logins (reopened once) | 24 Nov | OpenVAS | 27 Nov | 3 | 27 Nov | 3 | 1 Dec | Yes |
| VT-004 | Ghostcat (KEV) | 24 Nov | OpenVAS | 26 Nov | 2 | 27 Nov | 3 | 1 Dec | Yes |
| VT-005 | WebDAV upload, TRACE | 24 Nov | OpenVAS | 26 Nov | 2 | 27 Nov | 3 | 1 Dec | Yes |
| VT-006 | Samba | 24 Nov | OpenVAS | 26 Nov | 2 | 27 Nov | 3 | 1 Dec | Yes |
| VT-007 | ISC BIND (KEV) | 25 Nov | Qualys | 26 Nov | 1 | 27 Nov | 2 | 2 Dec | Yes |
| VT-008 | NFS, TFTP | 25 Nov | Qualys | 26 Nov | 1 | 27 Nov | 2 | 2 Dec | Yes |
| VT-009 | Weak SSH host key | 26 Nov | Nessus | 26 Nov | 0 | 27 Nov | 1 | 3 Dec | Yes |
| VT-011 | Weak TLS certificate keys | 26 Nov | Nessus | 27 Nov | 1 | 27 Nov | 1 | 3 Dec | Yes |
| VT-010 | PHP-CGI (KEV) | 24 Nov | OpenVAS | Not fixed | n/a | Accepted 26 Nov | n/a | 1 Dec | Exception |

Totals: days to fix 16 / 10 tickets = **1.6**. Days to verified close 24 / 10 = **2.4**.

"Verified closed" is the date the last needed re-scan was reviewed. Most tickets were re-scanned by Nessus on 26 Nov and confirmed by OpenVAS and Qualys on 27 Nov.
