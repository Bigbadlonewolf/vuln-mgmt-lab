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
| R-02 | PHP-CGI flaw on the KEV list stays exploitable | Security Training | High / High | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** RA-001 amendment 1 closes with it. The acceptance ran 14 days of its 90, against a 30-day cap it would have breached on 26 Dec | None — asset removed | Inside (closed) | Closed |
| R-03 | Training web apps (DVWA, Mutillidae, TWiki) are vulnerable by design | Security Training | High / Medium | Accept | RA-001 | High / Low | Conditional | 22 Feb 2027 |
| R-04 | Old SSH encryption kept so scanners can log in | Security Training | Medium / Low | Accept | RA-002 | Low / Low | Conditional | 24 Feb 2027 |
| R-05 | Old TLS protocols and ciphers on email and database ports | Security Training | Medium / Low | **Avoid** (was Mitigate; changed 6 Dec 2026) | Superseded by the retirement of the host on 31 Dec 2026 (POA&M-001 M3). Reasoning and the reversal condition: [remediation register](REMEDIATION-REGISTER.md#decision-6-dec-2026-the-p2-tls-items-are-superseded-not-missed) | None — asset removed 10 Dec 2026 | Inside (closed) | Closed. The 1 Jan 2027 reversion condition can no longer fire |
| R-06 | Scan account `scansvc` has full sudo on the target | Security Training | Medium / High | Mitigate | Unique lab-only password; blocked from FTP; lab network only (RA-002 conditions) | Low / High | Inside | With credentialed scans |
| R-07 | One person holds every role, so there is no separation of duties | All | High / Medium | Accept | Stated in RA-001, RA-002, POA&M-001 | High / Medium | Inside (stated limitation of a one-person lab) | Ongoing |
| R-08 | Host PC crashes above about 10 virtual CPUs, interrupting scans | Lab operations | Medium / Low | Mitigate | One scanner at a time; CPU budget per run | Low / Low | Inside | Each run |
| R-09 | `msfadmin` keeps its published default password | Security Training | High / Medium | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** RA-001 amendment 2 closes with it, on the same 30-day-cap breach as R-02 | None — asset removed | Inside (closed) | Closed |
| R-10 | Nessus Essentials licence expires 26 Dec 2026 | Lab operations | High / Low | Mitigate | Finish credentialed runs first, or renew | High / Low (not yet done) | Inside | 20 Dec 2026 |
| R-11 | Public repo shows lab addresses and the Qualys login name | Lab operations | Medium / Low | Accept | Private address range; no passwords published; decision 27 Nov 2026 | Medium / Low | Inside | When repo changes |
| R-12 | A fix creates new findings (example: new certificate flagged for missing fields) | All | Medium / Low | Mitigate | Re-scan after every fix (ADR-005); caught 2 incomplete fixes | Low / Low | Inside | Each fix |
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | Payments, Retail Banking | High / High | Mitigate | **Fixed and verified 6 Dec 2026**: .50 and .51 added to the block, proven from the server by raw-address test to 8.8.8.8 (no DNS involved). Build checklist step "add to block and test" added; [FAIR estimate](FAIR-R13_payments-egress.md): ≈ $120k to ≈ $24k a year, illustrative | Low / High | Inside | Each new server |
| R-14 | pfSense admin password left at the factory default | All | High / High | Mitigate | **Changed 5 Dec 2026**; screenshot of the cleared warning banner due 13 Dec 2026 | Low / High | Inside once the evidence is filed | 13 Dec 2026 |
| R-15 | A host on `lab-net` can reach the pfSense management interface on ports 443 and 80. The firewall enforcing the egress block is administratively reachable from the hosts it contains | All | High / High | Mitigate | [Control dependency review](CONTROL-DEPENDENCY.md). Action 1 (password) done 5 Dec, verified 6 Dec; action 4 (egress) done 6 Dec. **Action 2 run 10 Dec 2026 and CONFIRMED the gap** — see the finding below. Network path still open from 10.10.10.50 | Medium / High | **Outside** | **17 Dec 2026** |
| R-16 | Windows Server cannot take its updates: the cumulative update installs to 100% then rolls back. 25 critical and 48 high findings stay open | Retail Banking | High / High | Accept for 30 days, with compensating controls | [RA-003](RA-003_risk-acceptance_unpatched-windows-server.md): no internet, inbound limited to the admin box, isolated network, snapshots, all verified 6 Dec 2026. Fix tracked in [POA&M-002](POAM-002_patch-failure_winsrv-target.md) | None — asset removed 10 Dec 2026 | Inside (closed) | Closed. RA-003 closed by decommissioning on 10 Dec, 26 days before its 5 Jan review |
| R-17 | Host-firewall scoping silently breaks future credentialed scans: inbound rules on winsrv-target allowed 10.10.10.101 only | Retail Banking | Medium / Medium | Mitigate | **Moot from 10 Dec 2026** — the host it applied to is decommissioned. The practice it established stands: check the scan login result before trusting any finding count | None on this asset | Inside (closed) | Retained as a lesson, not a live risk |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.

## Change log

| Date | Change |
|---|---|
| 27 Nov 2026 | Created with R-01 to R-12. |
| 2 Dec 2026 | Added R-13 and R-14 (F-1, F-2). |
| 2 Dec 2026 | Added business unit, inherent and residual ratings, appetite column, and R-15. Re-rated R-14 from Medium / High to High / High because the accepted risks make a foothold on `lab-net` easy. Flagged R-02 and R-09 as past the 30-day P1 cap. |
| 6 Dec 2026 | R-05 treatment changed from Mitigate to Avoid: the P2 TLS items are superseded by the host's retirement on 31 Dec, with a condition that they revert if the host is still running on 1 Jan 2027. |
| 6 Dec 2026 | R-13 and R-14 closed: egress block fixed and verified, firewall password changed. Residual ratings lowered and both brought inside appetite. R-15 residual lowered to Medium / High: two of its six actions are done, but the admin-page test is still unrun. Added R-16 (Windows cannot be patched, accepted under RA-003) and R-17 (host-firewall scoping could break future credentialed scans). |

---

## Finding, 10 December 2026 — R-15 action 2 confirmed the control gap

Action 2 of the [control dependency review](CONTROL-DEPENDENCY.md) had been open since 5 December. It asked a single question: can a target on `lab-net` reach the pfSense management interface? It required a target to be running, so it was run from Metasploitable immediately before that host was decommissioned.

```
msfadmin@metasploitable:~$ nc -zv -w 3 10.10.10.1 443
UNKNOWN) [10.10.10.1] 443 (https) open

msfadmin@metasploitable:~$ nc -zv -w 3 10.10.10.1 80
UNKNOWN) [10.10.10.1] 80 (www) open
```

[Evidence](../evidence/2026-12-10_metasploitable-reaches-pfsense-admin-443-80.png)

**Both ports open. The action closes as confirmed, not cleared.**

### Why this matters

The egress block is enforced by pfSense. pfSense's own management interface is reachable from the hosts that block contains. An attacker with a foothold on a target can reach the control that is containing them.

The historical version is worse. Until 5 December the pfSense admin account still had its factory default password, and it was reachable from a deliberately vulnerable host. That is a complete path — compromise a target, open the firewall login, disable your own containment — and it was open for the whole of Phase 1. The password change on 5 December (verified 6 December) broke the credential half of that chain. The network half is still open.

### This survives the decommissioning

Metasploitable and the Windows server are gone. **Ubuntu remains at 10.10.10.50**, and the same path exists from it. R-15 stays open and outside appetite.

### Cause

pfSense ships an anti-lockout rule on LAN that permits the webConfigurator from any LAN host. It is on by default and nobody turned it off.

### Fix, not yet applied

1. Add a LAN rule permitting **only** 10.10.10.101 to reach 10.10.10.1 on 443 and 80.
2. Verify the admin interface is still reachable from Kali.
3. Only then disable the anti-lockout rule (System → Advanced → Firewall & NAT).
4. Re-test from 10.10.10.50 — both ports must be refused.

**Order matters.** Disabling anti-lockout before the permit rule is verified locks the administrator out of the firewall. Target date 17 December 2026.
