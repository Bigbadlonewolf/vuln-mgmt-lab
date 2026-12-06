# Risk register

Lab risks as of 6 Dec 2026. Owner for all: Lanre Oluokun. Business units are simulated; see [ownership](OWNERSHIP-AND-APPROVALS.md) and [risk appetite](RISK-APPETITE.md).

**Top three now:** R-16 (Windows server cannot be patched: 25 critical findings, four failed attempts), R-15 (accepted risks could be used to switch off the firewall they rely on, the admin-page test is still unrun), R-02 and R-09 (P1 acceptances running 90 days against a 30-day cap).

**Closed since 2 Dec:** R-13 and R-14, the two findings that put the shared firewall control in doubt. Both were fixed and verified within four days.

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
| R-05 | Old TLS protocols and ciphers on email and database ports | Security Training | Medium / Low | **Avoid** (was Mitigate; changed 6 Dec 2026) | Superseded by the retirement of the host on 31 Dec 2026 (POA&M-001 M3). Reasoning and the reversal condition: [remediation register](REMEDIATION-REGISTER.md#decision-6-dec-2026-the-p2-tls-items-are-superseded-not-missed) | Medium / Low until the host is removed, then closed | Inside | **1 Jan 2027**: if the host is still running, this reverts to an overdue P2 |
| R-06 | Scan account `scansvc` has full sudo on the target | Security Training | Medium / High | Mitigate | Unique lab-only password; blocked from FTP; lab network only (RA-002 conditions) | Low / High | Inside | With credentialed scans |
| R-07 | One person holds every role, so there is no separation of duties | All | High / Medium | Accept | Stated in RA-001, RA-002, POA&M-001 | High / Medium | Inside (stated limitation of a one-person lab) | Ongoing |
| R-08 | Host PC crashes above about 10 virtual CPUs, interrupting scans | Lab operations | Medium / Low | Mitigate | One scanner at a time; CPU budget per run | Low / Low | Inside | Each run |
| R-09 | `msfadmin` keeps its published default password | Security Training | High / Medium | Accept | RA-001 amendment 2; blocked from FTP | High / Low | **Outside**: P1 acceptance runs 90 days against a 30-day cap | 22 Feb 2027 as signed; 26 Dec 2026 proposed |
| R-10 | Nessus Essentials licence expires 26 Dec 2026 | Lab operations | High / Low | Mitigate | Finish credentialed runs first, or renew | High / Low (not yet done) | Inside | 20 Dec 2026 |
| R-11 | Public repo shows lab addresses and the Qualys login name | Lab operations | Medium / Low | Accept | Private address range; no passwords published; decision 27 Nov 2026 | Medium / Low | Inside | When repo changes |
| R-12 | A fix creates new findings (example: new certificate flagged for missing fields) | All | Medium / Low | Mitigate | Re-scan after every fix (ADR-005); caught 2 incomplete fixes | Low / Low | Inside | Each fix |
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | Payments, Retail Banking | High / High | Mitigate | **Fixed and verified 6 Dec 2026**: .50 and .51 added to the block, proven from the server by raw-address test to 8.8.8.8 (no DNS involved). Build checklist step "add to block and test" added; [FAIR estimate](FAIR-R13_payments-egress.md): ≈ $120k to ≈ $24k a year, illustrative | Low / High | Inside | Each new server |
| R-14 | pfSense admin password left at the factory default | All | High / High | Mitigate | **Changed 5 Dec 2026**; screenshot of the cleared warning banner due 13 Dec 2026 | Low / High | Inside once the evidence is filed | 13 Dec 2026 |
| R-15 | Accepted risks on Metasploitable (PHP-CGI, `msfadmin`) give a foothold on `lab-net`, from which the firewall admin page can be reached (likely) and the egress block removed. That would void RA-001, RA-002 and POA&M-001 together | All | High / High | Mitigate | [Control dependency review](CONTROL-DEPENDENCY.md). Action 1 (password) done 5 Dec; action 4 (egress) done 6 Dec. **Action 2, whether a target can reach the admin page, is still unrun**, so the chain is broken at the credential but not yet at the network | Medium / High (until test 2 passes) | **Outside** | 13 Dec 2026 |
| R-16 | Windows Server cannot take its updates: the cumulative update installs to 100% then rolls back. 25 critical and 48 high findings stay open | Retail Banking | High / High | Accept for 30 days, with compensating controls | [RA-003](RA-003_risk-acceptance_unpatched-windows-server.md): no internet, inbound limited to the admin box, isolated network, snapshots, all verified 6 Dec 2026. Fix tracked in [POA&M-002](POAM-002_patch-failure_winsrv-target.md) | Low / High | **Outside**: a P1 at the 30-day cap, accepted only because every route to the host is closed | 5 Jan 2027 |
| R-17 | Host-firewall scoping silently breaks future credentialed scans: inbound rules on winsrv-target now allow 10.10.10.101 only | Retail Banking | Medium / Medium | Mitigate | Any new scanner must be added to the rule scope; the scan login result is checked before any finding count is trusted | Low / Medium | Inside | Each new scanner |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.

## Change log

| Date | Change |
|---|---|
| 27 Nov 2026 | Created with R-01 to R-12. |
| 2 Dec 2026 | Added R-13 and R-14 (F-1, F-2). |
| 2 Dec 2026 | Added business unit, inherent and residual ratings, appetite column, and R-15. Re-rated R-14 from Medium / High to High / High because the accepted risks make a foothold on `lab-net` easy. Flagged R-02 and R-09 as past the 30-day P1 cap. |
| 6 Dec 2026 | R-05 treatment changed from Mitigate to Avoid: the P2 TLS items are superseded by the host's retirement on 31 Dec, with a condition that they revert if the host is still running on 1 Jan 2027. |
| 6 Dec 2026 | R-13 and R-14 closed: egress block fixed and verified, firewall password changed. Residual ratings lowered and both brought inside appetite. R-15 residual lowered to Medium / High: two of its six actions are done, but the admin-page test is still unrun. Added R-16 (Windows cannot be patched, accepted under RA-003) and R-17 (host-firewall scoping could break future credentialed scans). |
