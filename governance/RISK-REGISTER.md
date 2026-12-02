# Risk register

Lab risks after the first cycle, as of 27 Nov 2026. Likelihood and impact use High / Medium / Low, judged for a host holding no real data on an isolated network. Owner for all: Lanre Oluokun.

| ID | Risk | Likelihood | Impact | Treatment | Control or record | Review |
|---|---|---|---|---|---|---|
| R-01 | Target runs an operating system with no updates since 2013 | High | Medium | Mitigate, then avoid (retire) | POA&M-001; isolated network; egress blocked | Retire by 31 Dec 2026 |
| R-02 | PHP-CGI flaw on the KEV list stays exploitable | High | Medium | Accept | RA-001 amendment 1 | 22 Feb 2027 |
| R-03 | Training web apps (DVWA, Mutillidae, TWiki) are vulnerable by design | High | Low | Accept | RA-001 | 22 Feb 2027 |
| R-04 | Old SSH encryption kept so scanners can log in | Low | Low | Accept | RA-002 | 24 Feb 2027 |
| R-05 | Old TLS protocols and ciphers on email and database ports | Medium | Low | Mitigate | P2, due 24 Dec 2026 | 24 Dec 2026 |
| R-06 | Scan account `scansvc` has full sudo on the target | Low | High | Mitigate | Unique lab-only password; blocked from FTP; lab network only (RA-002 conditions) | With credentialed scans |
| R-07 | One person holds every role, so there is no separation of duties | High | Medium | Accept | Stated in RA-001, RA-002, POA&M-001 | Ongoing |
| R-08 | Host PC crashes above about 10 virtual CPUs, interrupting scans | Medium | Low | Mitigate | One scanner at a time; CPU budget per run | Each run |
| R-09 | `msfadmin` keeps its published default password | High | Low | Accept | RA-001 amendment 2; blocked from FTP | 22 Feb 2027 |
| R-10 | Nessus Essentials licence expires 26 Dec 2026 | High | Low | Mitigate | Finish credentialed runs first, or renew | 20 Dec 2026 |
| R-11 | Public repo shows lab addresses and the Qualys login name | Medium | Low | Accept | Private address range; no passwords published; decision 27 Nov 2026 | When repo changes |
| R-12 | A fix creates new findings (example: new certificate flagged for missing fields) | Medium | Low | Mitigate | Re-scan after every fix | Each fix |
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | High (it happened) | Medium | Mitigate | Add .50 and .51 to the block alias; build checklist step "add to alias and test"; found 2 Dec 2026 (F-1) | When fixed, then each new server |
| R-14 | pfSense admin password left at the factory default | Medium | High | Mitigate | Change password; capture warning banner gone; found 2 Dec 2026 (F-2) | Now |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.
