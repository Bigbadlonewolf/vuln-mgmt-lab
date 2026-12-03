# Risk register

Lab risks as of 2 Dec 2026. Owner for all: Lanre Oluokun. Business units are simulated; see [ownership](OWNERSHIP-AND-APPROVALS.md) and [risk appetite](RISK-APPETITE.md).

**Top three now:** R-15 (accepted risks could be used to switch off the firewall they rely on), R-14 (firewall default password), R-13 (Payments host could reach the internet). All three are outside appetite. All three are fixed by the same firewall work.

## How the ratings work

- **Likelihood and impact** use High / Medium / Low. Impact is judged by the data and business unit the system holds, using the criticality in [assets.csv](../config/assets.csv).
- **Inherent** is the risk before the treatment in the row. **Residual** is the risk with the treatment in place, as verified.
- **A mitigation counts only once it is proven.** Until the proof is in the repo, residual equals inherent.
- **Appetite** is the business unit's statement in [RISK-APPETITE.md](RISK-APPETITE.md). "Conditional" means inside appetite only while the shared firewall control holds ([control dependency review](CONTROL-DEPENDENCY.md)).

| ID | Risk | Business unit | Inherent L / I | Treatment | Control or record | Residual L / I | Appetite | Review |
|---|---|---|---|---|---|---|---|---|
| R-01 | Target runs an operating system with no updates since 2013 | Security Training | High / High | Mitigate, then avoid (retire) | POA&M-001; isolated network; egress blocked | High / Medium | Conditional | Retire by 31 Dec 2026 |
| R-02 | PHP-CGI flaw on the KEV list stays exploitable | Security Training | High / High | Accept | RA-001 amendment 1 | High / Medium | **Outside**: P1 acceptance runs 90 days against a 30-day cap | 22 Feb 2027 as signed; 26 Dec 2026 proposed |
| R-03 | Training web apps (DVWA, Mutillidae, TWiki) are vulnerable by design | Security Training | High / Medium | Accept | RA-001 | High / Low | Conditional | 22 Feb 2027 |
| R-04 | Old SSH encryption kept so scanners can log in | Security Training | Medium / Low | Accept | RA-002 | Low / Low | Conditional | 24 Feb 2027 |
| R-05 | Old TLS protocols and ciphers on email and database ports | Security Training | Medium / Low | Mitigate | P2, due 24 Dec 2026 | Medium / Low (not yet fixed) | Inside | 24 Dec 2026 |
| R-06 | Scan account `scansvc` has full sudo on the target | Security Training | Medium / High | Mitigate | Unique lab-only password; blocked from FTP; lab network only (RA-002 conditions) | Low / High | Inside | With credentialed scans |
| R-07 | One person holds every role, so there is no separation of duties | All | High / Medium | Accept | Stated in RA-001, RA-002, POA&M-001 | High / Medium | Inside (stated limitation of a one-person lab) | Ongoing |
| R-08 | Host PC crashes above about 10 virtual CPUs, interrupting scans | Lab operations | Medium / Low | Mitigate | One scanner at a time; CPU budget per run | Low / Low | Inside | Each run |
| R-09 | `msfadmin` keeps its published default password | Security Training | High / Medium | Accept | RA-001 amendment 2; blocked from FTP | High / Low | **Outside**: P1 acceptance runs 90 days against a 30-day cap | 22 Feb 2027 as signed; 26 Dec 2026 proposed |
| R-10 | Nessus Essentials licence expires 26 Dec 2026 | Lab operations | High / Low | Mitigate | Finish credentialed runs first, or renew | High / Low (not yet done) | Inside | 20 Dec 2026 |
| R-11 | Public repo shows lab addresses and the Qualys login name | Lab operations | Medium / Low | Accept | Private address range; no passwords published; decision 27 Nov 2026 | Medium / Low | Inside | When repo changes |
| R-12 | A fix creates new findings (example: new certificate flagged for missing fields) | All | Medium / Low | Mitigate | Re-scan after every fix (ADR-005); caught 2 incomplete fixes | Low / Low | Inside | Each fix |
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | Payments, Retail Banking | High / High | Mitigate | One default-deny rule for the target subnet; build checklist step "add to block and test"; found 2 Dec 2026 (F-1); [FAIR estimate](FAIR-R13_payments-egress.md): ≈ $120k to ≈ $24k a year, illustrative | High / High (until retest passes) | **Outside**: Payments appetite is minimal | When fixed, then each new server |
| R-14 | pfSense admin password left at the factory default | All | High / High | Mitigate | Change password; capture warning banner gone; found 2 Dec 2026 (F-2) | High / High (until changed) | **Outside**: zero tolerance for default credentials on security controls | Now |
| R-15 | Accepted risks on Metasploitable (PHP-CGI, `msfadmin`) give a foothold on `lab-net`, from which the firewall admin page can be reached (likely) and the egress block removed. That would void RA-001, RA-002 and POA&M-001 together | All | High / High | Mitigate | [Control dependency review](CONTROL-DEPENDENCY.md), actions 1–6; found 2 Dec 2026 | High / High (until test 2 passes) | **Outside** | With R-14 |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.

## Change log

| Date | Change |
|---|---|
| 27 Nov 2026 | Created with R-01 to R-12. |
| 2 Dec 2026 | Added R-13 and R-14 (F-1, F-2). |
| 2 Dec 2026 | Added business unit, inherent and residual ratings, appetite column, and R-15. Re-rated R-14 from Medium / High to High / High because the accepted risks make a foothold on `lab-net` easy. Flagged R-02 and R-09 as past the 30-day P1 cap. |
