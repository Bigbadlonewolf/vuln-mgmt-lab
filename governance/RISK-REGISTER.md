# Risk register

**The lab was deleted on 20 Dec 2026, so no lab risk below is still live.** R-06 and R-19 ended with it. The rows and notes keep their original dates. Owner for all: Lanre Oluokun. Business units are simulated; see [ownership](OWNERSHIP-AND-APPROVALS.md) and [risk appetite](RISK-APPETITE.md).

**Top three now:** R-16 (Windows server cannot be patched: 25 critical findings, four failed attempts), R-15 (accepted risks could be used to switch off the firewall they rely on, the admin-page test is still unrun), R-02 and R-09 (P1 acceptances running 90 days against a 30-day cap).

**Closed since 2 Dec:** R-13 and R-14, the two findings that put the shared firewall control in doubt. Both were fixed and verified within four days.

## How the ratings work

- **Likelihood and impact** use High / Medium / Low. Impact is judged by the data and business unit the system holds, using the criticality in [assets.csv](../config/assets.csv).
- **Inherent** is the risk before the treatment in the row. **Residual** is the risk with the treatment in place, as verified.
- **A mitigation counts only once it is proven.** Until the proof is in the repo, residual equals inherent.
- **Appetite** is the business unit's statement in [RISK-APPETITE.md](RISK-APPETITE.md). "Conditional" means inside appetite only while the shared firewall control holds ([control dependency review](CONTROL-DEPENDENCY.md)).

| ID | Risk | Business unit | Inherent L / I | Treatment | Control or record | Residual L / I | Appetite | Review |
|---|---|---|---|---|---|---|---|---|
| R-01 | Target runs an operating system with no updates since 2013 | Security Training | High / High | **Avoid** (was Mitigate, then avoid; completed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned**, 21 days before the 31 Dec deadline. POA&M-001 M3 met early; isolated network and egress block held throughout | None — asset removed | Inside (closed) | Closed |
| R-02 | PHP-CGI flaw on the KEV list stays exploitable | Security Training | High / High | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** RA-001 amendment 1 closes with it. The acceptance ran 14 days of its 90, against a 30-day cap it would have breached on 26 Dec | None — asset removed | Inside (closed) | Closed |
| R-03 | Training web apps (DVWA, Mutillidae, TWiki) are vulnerable by design | Security Training | High / Medium | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** [RA-001](RA-001_risk-acceptance_training-apps.md) closed with it, 74 days before its 22 Feb 2027 review | None — asset removed | Inside (closed) | Closed |
| R-04 | Old SSH encryption kept so scanners can log in | Security Training | Medium / Low | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** [RA-002](RA-002_risk-acceptance_ssh-legacy-algorithms.md) named one asset only, Metasploitable `10.10.10.100` port 22, so it closes with the host, 76 days before its 24 Feb 2027 review. Ubuntu's SSH was never in scope of this acceptance and has not been assessed for it | None — asset removed | Inside (closed) | Closed |
| R-05 | Old TLS protocols and ciphers on email and database ports | Security Training | Medium / Low | **Avoid** (was Mitigate; changed 6 Dec 2026) | Superseded by the retirement of the host on 31 Dec 2026 (POA&M-001 M3). Reasoning and the reversal condition: [remediation register](REMEDIATION-REGISTER.md#decision-6-dec-2026-the-p2-tls-items-are-superseded-not-missed) | None — asset removed 10 Dec 2026 | Inside (closed) | Closed. The 1 Jan 2027 reversion condition can no longer fire |
| R-06 | Scan account `scansvc` has full sudo on the target | Payments (was Security Training; re-scoped 10 Dec 2026) | Medium / High | Mitigate | **Closed 20 Dec 2026 as Avoid: the server was deleted. The rights were never reduced.** Before that: two of the three accounts went with the decommissioned targets; `scansvc` remains on ubuntu-target `10.10.10.50` with `(ALL : ALL) ALL`. Unique lab-only password; lab network only. The RA-002 conditions this row cited closed with that acceptance, so the compensating controls now rest on nothing written down | Low / High | Inside | With credentialed scans |
| R-07 | One person holds every role, so there is no separation of duties | All | High / Medium | Accept | Stated in RA-001, RA-002, POA&M-001 | High / Medium | Inside (stated limitation of a one-person lab) | Ongoing |
| R-08 | Host PC crashes above about 10 virtual CPUs, interrupting scans | Lab operations | Medium / Low | Mitigate | One scanner at a time; CPU budget per run | Low / Low | Inside | Each run |
| R-09 | `msfadmin` keeps its published default password | Security Training | High / Medium | **Avoid** (was Accept; changed 10 Dec 2026) | **Closed 10 Dec 2026 — asset decommissioned.** RA-001 amendment 2 closes with it, on the same 30-day-cap breach as R-02 | None — asset removed | Inside (closed) | Closed |
| R-10 | Nessus Essentials licence expires 26 Dec 2026 | Lab operations | High / Low | Mitigate | Finish credentialed runs first, or renew | High / Low (not yet done) | Inside | 20 Dec 2026 |
| R-11 | Public repo shows lab addresses and the Qualys login name | Lab operations | Medium / Low | Accept | Private address range; no passwords published; decision 27 Nov 2026 | Medium / Low | Inside | When repo changes |
| R-12 | A fix creates new findings (example: new certificate flagged for missing fields) | All | Medium / Low | Mitigate | Re-scan after every fix (ADR-005); caught 2 incomplete fixes | Low / Low | Inside | Each fix |
| R-13 | New servers added without updating the egress block (Ubuntu and Windows had internet access) | Payments, Retail Banking | High / High | Mitigate | **Fixed and verified 6 Dec 2026**: .50 and .51 added to the block, proven from the server by raw-address test to 8.8.8.8 (no DNS involved). Build checklist step "add to block and test" added; [FAIR estimate](FAIR-R13_payments-egress.md): ≈ $120k to ≈ $24k a year, illustrative | Low / High | Inside | Each new server |
| R-14 | pfSense admin password left at the factory default | All | High / High | Mitigate | **Closed 6 Dec 2026.** Password changed 5 Dec; [dashboard screenshot](../evidence/2026-12-06_pfsense-dashboard-no-default-password-warning.png) filed 6 Dec, 7 days before the deadline, showing the default-password warning gone. Note the exposure window: the firewall ran on its factory default from 23 Nov to 5 Dec, 12 days, while it was the sole control holding four risk acceptances — see [R-15](#finding-10-december-2026--r-15-action-2-confirmed-the-control-gap) | Low / Low | Inside | Closed |
| R-15 | A host on `lab-net` can reach the pfSense management interface on ports 443 and 80. The firewall enforcing the egress block is administratively reachable from the hosts it contains | All | High / High | Mitigate | **Closed 11 Dec 2026, six days before deadline.** Admin interface moved to a dedicated out-of-band network ([ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md)); `lab-net` blocked to `This Firewall (self)` on 22, 80 and 443; anti-lockout disabled. Verified from the asset in the finding — [ubuntu-target blocked on all three](../evidence/2026-12-11_ubuntu-target-blocked-from-pfsense-admin.png), [Kali blocked too](../evidence/2026-12-11_kali-blocked-from-pfsense-admin.png). See [the closure below](#closure-11-december-2026--r-15-the-control-plane-is-off-the-network-it-controls) | Low / High | Inside (closed) | Closed |
| R-16 | Windows Server cannot take its updates: the cumulative update installs to 100% then rolls back. 25 critical and 48 high findings stay open | Retail Banking | High / High | Accept for 30 days, with compensating controls | [RA-003](RA-003_risk-acceptance_unpatched-windows-server.md): no internet, inbound limited to the admin box, isolated network, snapshots, all verified 6 Dec 2026. Fix tracked in [POA&M-002](POAM-002_patch-failure_winsrv-target.md) | None — asset removed 10 Dec 2026 | Inside (closed) | Closed. RA-003 closed by decommissioning on 10 Dec, 26 days before its 5 Jan review |
| R-17 | Host-firewall scoping silently breaks future credentialed scans: inbound rules on winsrv-target allowed 10.10.10.101 only | Retail Banking | Medium / Medium | Mitigate | **Moot from 10 Dec 2026** — the host it applied to is decommissioned. The practice it established stands: check the scan login result before trusting any finding count | None on this asset | Inside (closed) | Retained as a lesson, not a live risk |
| R-18 | The scanning platform can fail silently: a full disk stopped PostgreSQL, gvmd crash-looped against it, and `gvm-start` plus all four `systemctl is-active` checks reported healthy throughout | Security Operations | High / Medium | **Mitigate** | [ADR-009](../architecture/adr/ADR-009-check-that-the-scanner-works-not-that-its-processes-exist.md) — three function-level checks added to the pre-scan routine (disk headroom, database reachable, GMP answering). Process-state checks no longer accepted as evidence. Checks are manual; there is no alerting | Medium / Medium | Inside | Re-check if free space drops below 5 GB, or if the lab moves to scheduled scanning |
| R-19 | The Qualys scanner appliance carries findings that cannot be patched and cannot be inspected: no shell, no vendor fix path, no credentialed view | Security Operations | Medium / Low | **Mitigate** | **Closed 20 Dec 2026 as Avoid: the appliance was deleted, with VT-012.** Before that: VT-012 was open against it ([remediation register](REMEDIATION-REGISTER.md)). Network-layer mitigation or acceptance are the only routes. [ADR-008](../architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md) records why no credentialed scan is possible | Medium / Low | Inside | With VT-012, due 16 June 2027 |

Treatment choices follow NIST IR 8286: accept, avoid, mitigate, transfer. No risk here is transferred.

## Change log

| Date | Change |
|---|---|
| 27 Nov 2026 | Created with R-01 to R-12. |
| 2 Dec 2026 | Added R-13 and R-14 (F-1, F-2). |
| 2 Dec 2026 | Added business unit, inherent and residual ratings, appetite column, and R-15. Re-rated R-14 from Medium / High to High / High because the accepted risks make a foothold on `lab-net` easy. Flagged R-02 and R-09 as past the 30-day P1 cap. |
| 6 Dec 2026 | R-05 treatment changed from Mitigate to Avoid: the P2 TLS items are superseded by the host's retirement on 31 Dec, with a condition that they revert if the host is still running on 1 Jan 2027. |
| 6 Dec 2026 | R-13 and R-14 closed: egress block fixed and verified, firewall password changed. Residual ratings lowered and both brought inside appetite. R-15 residual lowered to Medium / High: two of its six actions are done, but the admin-page test is still unrun. Added R-16 (Windows cannot be patched, accepted under RA-003) and R-17 (host-firewall scoping could break future credentialed scans). |
| 11 Dec 2026 | **R-15 closed six days early.** The pfSense admin interface was moved to a dedicated management network with no lab host attached to it, and `lab-net` was blocked from the firewall's admin ports. Residual dropped from Medium / High to Low / High and the risk came back inside appetite. The register now has no risk outside appetite. Treatment stays **Mitigate**: the path was removed by design change, not by retiring an asset. |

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

---

## Register reconciliation, 10 December 2026

The decommissioning closed four rows the same evening — R-02, R-05, R-09, R-16 — and left others describing assets that no longer existed. Reading the register against the [inventory](SSP-LITE.md) found five more that should have moved with them. They are corrected above.

| Row | Was | Now | Why it was missed |
|---|---|---|---|
| R-01 | Mitigate, then avoid; "Retire by 31 Dec 2026" | **Closed — Avoid**, 21 days early | The retirement happened; the row was never turned over |
| R-03 | Accept under RA-001; review 22 Feb 2027 | **Closed — Avoid** | RA-001 was closed, but the risk citing it was not |
| R-04 | Accept under RA-002; review 24 Feb 2027 | **Closed — Avoid** | RA-002 itself still read **Active**; now closed too |
| R-06 | Security Training; controls "per RA-002 conditions" | **Re-scoped to Payments**, controls flagged as undocumented | The account survives on a host the row did not name |
| R-14 | "Screenshot due 13 Dec 2026" | **Closed 6 Dec 2026** | The evidence was filed 7 days early and the row was never updated |

**Why this is worth recording rather than silently fixing.** Four of these five are the same failure in different places: a record pointed at another record, the second one closed, and nothing told the first. R-03 pointed at RA-001. R-04 pointed at RA-002. R-06 borrowed RA-002's conditions. R-14 waited on evidence that had already arrived. None of it was caught by a control — it was caught by reading two documents side by side nine days later.

**The pattern, stated plainly.** A register that cross-references other documents needs something that walks those references when one of them changes. This lab has no such step, and the cost showed up as a register that said a decommissioned host was a live high risk. In a bank that is how a closed finding stays open on a report, or an open one disappears.

That is the same lesson as [action 6](CONTROL-DEPENDENCY.md) in the control dependency review, arriving from the opposite direction: there, an acceptance leaned on a control nobody audited; here, a risk leaned on an acceptance nobody re-read. Both are reference rot, and both are invisible until something is retired.

**What this reconciliation did not do.** It did not re-rate anything, re-open anything, or change any treatment that was decided on the evidence at the time. Every closure above is dated 10 December and attributed to **Avoid**, not to remediation. Eight of the fourteen remediation-register rows now end in a retired asset, and the [remediation register](REMEDIATION-REGISTER.md) says so above its metrics.

**Still live after reconciliation:** R-06 (narrowed), R-07, R-08, R-10, R-11, R-12, R-15. R-15 remains the only risk outside appetite. *(R-15 closed the following evening — see below. Live rows are now R-06, R-07, R-08, R-10, R-11 and R-12, and none is outside appetite.)*

---

## Closure, 11 December 2026 — R-15: the control plane is off the network it controls

**The fix was not the one planned above.** The four steps in the previous section describe a permit rule for Kali plus a block rule for everything else. That design keeps the admin page on `lab-net` and puts a rule in front of it, which makes Kali the new single point of failure: compromise the jump box and the path is open again.

The alternative named in [action 3](CONTROL-DEPENDENCY.md) of the control dependency review — *"or move the admin page to a management interface"* — was taken instead. It had been written down on 2 December and then passed over for nine days in favour of the weaker option on the same line.

**What was built.** pfSense was given a third interface on a VirtualBox host-only network, `192.168.56.10/24`, with no lab VM attached to it. The admin GUI is reachable from the Windows host and from nowhere else. `lab-net` is blocked to `This Firewall (self)` on 22, 80 and 443, and the built-in anti-lockout rule is disabled so that block actually applies. Full reasoning, the options rejected, and the build mistakes are in [ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md).

**Before and after, same test, same ports.**

| Date | Host | Test | Result |
|---|---|---|---|
| 10 Dec 2026 | Metasploitable `10.10.10.100` | `nc -zv -w 3 10.10.10.1` on 443 and 80 | **Open** — [evidence](../evidence/2026-12-10_metasploitable-reaches-pfsense-admin-443-80.png) |
| 11 Dec 2026 | ubuntu-target `10.10.10.50` | `nc -zv -w3 10.10.10.1` on 22, 80 and 443 | **All timed out** — [evidence](../evidence/2026-12-11_ubuntu-target-blocked-from-pfsense-admin.png) |
| 11 Dec 2026 | Kali `10.10.10.101` | same | **All timed out** — [evidence](../evidence/2026-12-11_kali-blocked-from-pfsense-admin.png) |
| 11 Dec 2026 | Windows host `192.168.56.1` | browse `https://192.168.56.10` | **Login page served** — [evidence](../evidence/2026-12-11_pfsense-login-served-from-mgmt-interface.png) |

The 10 December test ran from Metasploitable hours before it was decommissioned. The 11 December test ran from `ubuntu-target`, the host the finding actually named once Metasploitable was gone. The closure is evidenced against the asset in the risk, not a stand-in.

**Residual risk, stated honestly.** Low / High, not zero. The impact is unchanged — anyone who did reach the control plane could still switch off the egress block. What changed is likelihood: there is no longer a network path from any lab host, so reaching it requires access to the Windows host or to the VirtualBox console, both outside `lab-net`.

**What this closure does not cover.**

- The Windows host is now the only admin station for the firewall, and [SSP-LITE](SSP-LITE.md) records it as outside the system boundary. That is a documented limitation, not a solved problem.
- Anti-lockout is off, so a bad rule change has no safety net. Recovery is the console: `pfctl -d`, fix, `pfctl -e`.
- R-06 is untouched. `scansvc` still holds `(ALL : ALL) ALL` on `ubuntu-target`. R-15 removed what a foothold could reach; it did not make the foothold harder to get.

**Why the treatment stays Mitigate.** Nine of the recent closures in this repo are **Avoid** — the asset was deleted. This one is not. The firewall is still running, still doing the same job, and the risk was removed by changing how it is administered. It is the first control-design fix in the register rather than a retirement, and it is the one that would transfer unchanged to a real network.
