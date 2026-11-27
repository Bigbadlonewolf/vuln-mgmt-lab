# Control mapping

What the lab does, and which control in each framework it supports. Indicative mapping for a lab, not an audit opinion.

| Lab activity | NIST CSF 2.0 | NIST SP 800-53 Rev. 5 | CIS Controls v8 | ISO/IEC 27001:2022 | NYDFS 23 NYCRR 500 |
|---|---|---|---|---|---|
| Keep a list of every system and its role ([SSP-lite](SSP-LITE.md)) | ID.AM-01 | CM-8 | 1.1 | A.5.9 | 500.13 |
| Scan for weaknesses with three tools | ID.RA-01 | RA-5 | 7.5, 7.6 | A.8.8 | 500.5 |
| Scan with a login (planned) | ID.RA-01 | RA-5(5) | 7.5 | A.8.8 | 500.5 |
| Rank by CVSS, EPSS and CISA KEV | ID.RA-05 | RA-3, RA-5 | 7.2 | A.8.8 | 500.5, 500.9 |
| Written priority and deadline rule ([POL-001](POL-001_vulnerability-remediation-standard.md)) | GV.PO-01, ID.RA-06 | RA-5, SI-2 | 7.1, 7.2 | A.5.1, A.8.8 | 500.3, 500.5 |
| Fix through tickets with before/after proof | ID.RA-06 | SI-2, CM-3 | 7.7 | A.8.8, A.8.32 | 500.5 |
| Close only after re-scan | ID.RA-06, ID.IM-02 | SI-2, CA-7 | 7.7 | A.8.8 | 500.5 |
| Signed risk acceptance with conditions | GV.RM-04, ID.RA-07 | RA-7, PM-9 | 7.2 | Clause 6.1.3 | 500.9 |
| Plan for what cannot be fixed now (POA&M) | ID.RA-06 | CA-5 | 7.2 | Clause 6.1.3 | 500.5 |
| Retire unsupported software | ID.AM-08 | SA-22 | 2.2 | A.8.8 | 500.5 |
| Isolated network, outbound traffic blocked | PR.IR-01 | SC-7 | 12.2 | A.8.22 | 500.2 |
| Scan account with limited use, unique password | PR.AA-05 | AC-6, IA-5 | 5.4, 6.1 | A.8.2, A.5.17 | 500.7 |
| Dated evidence and metrics (MTTR, deadline compliance) | GV.OV-03 | CA-7, PM-6 | 7.1 | A.5.36 | 500.4 |

Framework editions: NIST CSF 2.0 (2024), NIST SP 800-53 Rev. 5, CIS Controls v8, ISO/IEC 27001:2022, NYDFS Part 500 as amended in 2023.
