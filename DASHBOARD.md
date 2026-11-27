# Executive dashboard

**As of 27 Nov 2026 · Metasploitable 2 · non-credentialed scans · method: [METRICS.md](METRICS.md)**

**Bottom line:** every urgent problem was fixed or formally accepted inside its 7-day deadline. No KEV weakness that a scan could actually exploit is left open without a signed decision. What remains is an outdated operating system with a retirement date, and old encryption due by 24 Dec.

## Key numbers

| MTTR | Deadline compliance | Open past due | Confirmed KEV open, unmanaged | Critical findings |
|:---:|:---:|:---:|:---:|:---:|
| **1.6 days** | **100%** | **0** | **0** | **11 → 2** |
| first detection to fix, 10 P1 tickets | 10 of 10 fixed on time | P1 tickets late | 3 found: 2 fixed, 1 accepted | OpenVAS, before → after |

| Mean time to verified close | Reopened after re-scan | Exceptions | Open ports |
|:---:|:---:|:---:|:---:|
| **2.4 days** | **1** (VT-003) | **2** (1 accepted, 1 POA&M) | **28 → 12** |

## 1. Vulnerabilities by severity

![Findings by severity before and after, for OpenVAS, Nessus and Qualys](dashboard/severity-before-after.png)

Critical and high findings fell sharply on all three scanners. Medium and low counts barely moved: they are mostly old encryption settings (P2 and P3), which were not in the 7-day plan. Nessus shows one more medium after the fixes: its encryption checks finished on a second port and reported old weaknesses there (DROWN, FREAK). The fixes did not cause them.

| Scanner | Critical / Sev 5 | High / Sev 4 | Medium / Sev 3 | Low / Sev 2–1 |
|---|---|---|---|---|
| OpenVAS | 11 → 2 | 8 → 3 | 31 → 26 | 4 → 4 |
| Nessus | 7 → 2 | 4 → 1 | 12 → 13 | 5 → 6 |
| Qualys (confirmed) | 4 → 0 | 11 → 5 | 35 → 28 | 24 → 18 |

## 2. KEV exposure

![KEV CVEs by status](dashboard/kev-exposure.png)

| CVE | What | Proof | Status |
|---|---|---|---|
| CVE-2020-1938 | Tomcat Ghostcat | Exploited by OpenVAS; confirmed by Qualys | Fixed (VT-004), verified |
| CVE-2015-5477 | ISC BIND crash | Confirmed by Qualys | Fixed (VT-007), verified |
| CVE-2012-1823 | PHP-CGI code execution | Exploited by OpenVAS | Accepted (RA-001 amendment 1): the fix broke the training apps |
| 5 more (Apache, PHP, phpMyAdmin) | Matched by version number only | Qualys "Potential", never proven | Open; covered by retiring the host (POA&M-001, 31 Dec 2026) |

## 3. EPSS risk

![Highest EPSS score per issue, coloured by status](dashboard/epss-by-issue.png)

Of the issues above the 0.50 line (more likely than not to be used), four of five are fixed or contained. The exception is PostgreSQL TLS (#11, EPSS 1.00 from POODLE), due 24 Dec 2026. Across the 77 CVEs in the first scan, 18 scored 0.50 or more, 10 scored 0.10 to 0.50, and 49 scored under 0.10.

## 4. Remediation SLA compliance and MTTR

![Days to fix per P1 ticket against the 7-day deadline](dashboard/p1-time-to-fix.png)

| Priority | Deadline | Tickets / issues | Fixed on time | Open | Next due |
|---|---|---|---|---|---|
| P1 | 7 days | 11 tickets | 10 of 10 | 0 (1 accepted) | — |
| P2 | 30 days | 3 issues (#11, #13, plus #9 closed early) | 1 closed early | 2 | 24 Dec 2026 |
| P3 | 90 days | 2 issues (#10, #12) | — | 2 (#12 partly fixed) | 22 Feb 2027 |
| P4 | 180 days | 1 issue (#14) | — | 1 | 23 May 2027 |
| End-of-life OS | POA&M | 1 | Contained 23 Nov | 1 | Retire 31 Dec 2026 |

## Decisions for leadership

1. **Approve retirement** of Metasploitable 2 by 31 Dec 2026 (POA&M-001).
2. **Confirm the 24 Dec deadline** for the old encryption on ports 25 and 5432.
3. **Approve credentialed scanning** with a dedicated admin account, lab network only.

## Data sources

Scan exports and screenshots in [scans/](scans/). Issue list: [remediation register](governance/REMEDIATION-REGISTER.md). Tickets: [tickets](governance/TICKETS-P1_metasploitable2.md). KEV: CISA catalogue, 26 Nov 2026. EPSS: FIRST scores via a public mirror, 24 Nov 2026.
