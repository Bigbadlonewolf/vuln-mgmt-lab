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
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | High (it happened) | Medium | Mitigate | **Fixed and verified 6 Dec 2026**: .50 and .51 added to the block alias; proven by a connection test to 8.8.8.8 by raw address. Build checklist now includes "add to alias and test" | Each new server |
| R-14 | pfSense admin password left at the factory default | Medium | High | Mitigate | **Changed 5 Dec 2026**; screenshot of the cleared warning banner still to be captured by 13 Dec 2026 | 13 Dec 2026 |
| R-15 | Windows Server cannot take its updates: the cumulative update rolls back on restart | High (it happened) | High | Accept for 30 days, with compensating controls | RA-003 (no internet, inbound limited to the admin box, isolated network, snapshots); fix tracked in POA&M-002 | 5 Jan 2027 |
| R-16 | Host-firewall scoping silently breaks future credentialed scans: inbound rules now allow 10.10.10.101 only | Medium | Medium | Mitigate | Any new scanner must be added to the rule scope; scan login result checked before trusting any finding count | Each new scanner |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.
