# RA-003 — Risk Acceptance: Unpatched Windows Server 2022 (winsrv-target)

*Home-lab governance exercise, written to enterprise banking standards. Every business role, owner and approver named here is simulated and held by one person; see the Limitation section.*

| Field | Value |
|---|---|
| ID | RA-003 |
| Issue | 25 critical and 48 high findings, almost all missing Windows cumulative updates, plus old Edge and .NET |
| Asset | winsrv-target, `10.10.10.51`, Windows Server 2022 Standard Evaluation, build 20348.587 (March 2022), lab network `lab-net` |
| Business unit | Retail Banking (simulated). Criticality: Medium |
| Admin host referenced | `10.10.10.101` — Kali Linux, the lab's admin and scanner box |
| VM name vs host name | The VirtualBox machine is `WinServer_Target`; the Windows host name is `winsrv-target`. Evidence filenames created before the rename use the longer form |
| Found by | Nessus Essentials, credentialed scan Run 4, 27 Nov 2026 |
| Policy tier | **P1** (several findings have EPSS above 0.9) — POL-001 gives P1 seven days from detection: 27 Nov + 7 = **4 Dec 2026** |
| Treatment | **Accept**, with compensating controls |
| Risk owner | Lanre Oluokun |
| Approver | Head of Retail Banking (simulated) + CISO (simulated) — see limitation |
| Accepted on | 6 Dec 2026 |
| Review by | ~~5 Jan 2027~~ — closed 26 days early |
| Status | **CLOSED 10 Dec 2026 — asset decommissioned** |
| Closure reason | Closed by removing the asset, not by expiry and not by re-acceptance. The 25 critical and 48 high findings are treated by **Avoid**. See [POA&M-002 M5](POAM-002_patch-failure_winsrv-target.md) |

## Bottom line

The server cannot be patched. Four attempts over three days all failed, and one left it unable to boot. Rather than leave a server with 25 critical findings sitting open on the network, the risk is accepted for 30 days while the host is cut off from the internet and reachable only from the admin box. The patching work continues under POA&M-002.

## Risk

The server has had no updates since its March 2022 build. The findings include four years of missing monthly Windows updates. Several carry an EPSS score above 0.9, meaning they are very likely to be exploited in the wild. If an attacker reached this server, many of these would give them code execution or a way to raise their privileges.

**Lab financial loss (FAIR): $0** — no production data, no live users, no active business service. The Retail Banking owner and the "branch file and print server" role are simulated, so any dollar figure would be invented.

Money is not the whole picture, which is why this is still P1:

| Measure | In this lab | If this were a real branch server |
|---|---|---|
| Confidentiality | Low (no data) | High |
| Integrity | Low (rebuildable from snapshot) | High |
| Availability | Low (no users) | High |
| Technical severity | **Unchanged either way**: 25 critical, 48 high, several with EPSS above 0.9 | Same |

The vulnerabilities are severe regardless of where the host sits. What the lab setting changes is the consequence, not the exposure, and that is exactly what the compensating controls below address.

## Why it is accepted rather than fixed

Patching was attempted four times and failed each time:

| # | Date | Method | Result |
|---|---|---|---|
| 1 | 3 Dec 2026 | Windows Update, 4 GB memory | Stuck at 44% for about 12 hours overnight |
| 2 | 4 Dec 2026 | Windows Update, 8 GB memory and 4 CPUs | Reached 100%, then the restart hung for over 24 hours |
| 3 | 4 Dec 2026 | Restart after the hang | Boot failed, `0xc0000017`. Caused by the VM memory being left at 48 MB, not by the update. Snapshot restored |
| 4 | 5 Dec 2026 | Windows Update retry | Installed to 100%, then Windows rolled it back on restart. Build still 20348.587 |

All four attempts offered the **same package**, KB5122882 (the 2026-09 cumulative update for version 21H2), because Windows Update works forward from the installed build. Until that one succeeds, nothing newer is offered. POA&M-002 therefore targets a newer cumulative update installed by hand, which supersedes it.

The repair tool could not run either: `DISM /Online /Cleanup-Image /RestoreHealth` returned **0x800f0827**, meaning a pending update operation was blocking it, and the operation would not clear.

Once internet access was blocked on 5 Dec (see controls below), Windows Update began returning **0x80070003**, "update files are missing", because it can no longer download. Patching through Windows Update is therefore closed while the controls stand, which is the intended trade.

## Compensating controls (all verified unless noted)

| # | Control | Verification | Evidence |
|---|---|---|---|
| C-1 | **No internet access.** 10.10.10.51 added to the pfSense egress-block alias | `Test-NetConnection 8.8.8.8 -Port 53` from the server: `PingSucceeded False`, `TcpTestSucceeded False`. Tested by raw address, so no DNS or spelling can affect the result | [alias](../evidence/2026-12-05_pfsense-block-alias-all-targets.png) · [block proven](../evidence/2026-12-06_winsrv-egress-blocked-full-output.png) |
| C-2 | **Inbound access limited to the admin box.** Windows Firewall default inbound action set to Block on all three profiles; the File and Printer Sharing rules scoped to 10.10.10.101 | Both directions tested. From Kali (allowed): ports 135, 139, 445 open. From Ubuntu (not allowed): port 445 timed out | [profiles](../evidence/2026-12-06_winsrv-firewall-default-inbound-block.png) · [both directions](../evidence/2026-12-06_ubuntu-blocked-winsrv-445-verified.png) |
| C-3 | **Isolated network.** The server sits only on the internal VirtualBox network `lab-net`, never on the home network | VM network setting | [VM settings](../evidence/2026-11-27_winserver-target-vm-settings-labnet.png) |
| C-4 | **Firewall administration secured.** The pfSense admin password was changed from the factory default on 5 Dec 2026, so the egress block cannot be switched off by someone who knows the default | Verified 6 Dec 2026: the pfSense dashboard shows no default-password warning banner — [screenshot](../evidence/2026-12-06_pfsense-dashboard-no-default-password-warning.png). Closes POA&M-002 milestone M1b, seven days ahead of its 13 Dec deadline | Met |
| C-5 | **No real data.** The server holds no business data and no user accounts beyond the local administrator and the scan account | Build record | [build evidence](../EVIDENCE.md) |
| C-6 | **Rollback ready.** Snapshots `pre-credentialled-winsrv-scan-2026-11-27` and `pre-patch-2026-12-04` exist, so the host can be restored in minutes. Both were used during the failed patching and worked | Snapshot restored twice, 4 and 5 Dec 2026 | Recorded in [POA&M-002](POAM-002_patch-failure_winsrv-target.md) |

Controls C-1 and C-2 were each tested and **failed first time**, then fixed and re-tested. Both failures are kept in the evidence folder rather than removed, because a control is only trustworthy once it has been shown to refuse something.

## Conditions (acceptance is void if any fails)

1. The server stays on `lab-net` only, never on the home network or the internet.
2. The egress block stays in place for 10.10.10.51.
3. Inbound access stays limited to 10.10.10.101.
4. No real or personal data is placed on the server.
5. POA&M-002 stays on schedule. If it slips past 5 Jan 2027, this acceptance is reviewed again, not extended by default.
6. The pfSense admin password stays off the factory default, and the evidence under C-4 is captured by **13 Dec 2026**. — **Met 6 Dec 2026.** Evidence captured; the condition now reads as a standing requirement that the password remains off the default for the life of this acceptance.

## Triggers for early review

- Any condition above fails.
- A patch succeeds, in which case this acceptance closes and the re-scan replaces it.
- A new finding on this host is confirmed exploited in the wild (CISA KEV) **and** reachable from the admin box.
- The lab is extended so that other machines need access to this server.

## Residual risk after controls

**Low for this lab.** The findings themselves are severe, but every path to them now runs through a single admin machine on an isolated network with no route out. The honest caveat: the controls reduce *reachability*, not the vulnerabilities. On a real branch server with users, printers and internet access, none of this would be acceptable for 30 days, and the right answer would be to rebuild from a current image.

## Framework mapping

- **NIST CSF 2.0:** GV.RM-06 (risk response decisions recorded), ID.RA-06 (risk responses chosen and tracked), PR.PS-02 (software maintenance), PR.IR-01 (network protection).
- **NIST SP 800-53 Rev. 5:** RA-7 (Risk Response), SI-2 (Flaw Remediation), SC-7 and SC-7(5) (boundary protection, deny by default), CM-6 (Configuration Settings), CP-10 (System Recovery, the snapshots). AC-17 is deliberately **not** claimed: no remote-access service is enabled yet, and it belongs with the just-in-time design in ADR-006.
- **CIS Controls v8:** 4.1, 4.4 (secure configuration and firewall), 7.3 (automated patch management, the failing control), 12.2 (secure network architecture).
- **ISO/IEC 27001:2022:** A.8.8 (technical vulnerabilities), A.8.20 (network security), A.8.22 (segregation of networks).
- **NYDFS Part 500:** 500.5 (vulnerability management), 500.7 (access privileges).
- **NIST IR 8286:** recorded in the risk register as R-16, with owner, treatment and review date. The shared-control dependency that this acceptance also leans on is tracked separately as R-15 and in the [control dependency review](CONTROL-DEPENDENCY.md).

## Limitation

In a one-person lab the risk owner, the business-unit head and the CISO are the same person. In an organisation these are three separate people, and a P1 acceptance would need the business-unit head and the CISO to sign. This is stated so the document is not read as showing segregation of duties.

## Sign-off

Risk owner: Lanre Oluokun   Date: 6 Dec 2026

Approver (Head of Retail Banking, simulated): Lanre Oluokun   Date: 6 Dec 2026

Approver (CISO, simulated): Lanre Oluokun   Date: 6 Dec 2026

*Signed electronically by typing the name above. All roles are held by the same person in this one-person lab; see the limitation above.*

---

## Closure, 10 December 2026

This acceptance ran from 6 December to 10 December — four days of its thirty.

It closes because the asset was removed, which is the strongest way an acceptance can end. The risk is not accepted, mitigated or transferred; it no longer exists, because the thing carrying it no longer exists.

**Conditions at closure.** All six held for the life of the acceptance. Condition 6, the last one outstanding, was met on 6 December when the pfSense dashboard was captured with no default-password warning — seven days inside its deadline.

**The patch was attempted in good faith and failed six times.** The final attempt, 7–10 December, used the offline route this acceptance anticipated: the update was downloaded on the admin host and copied in over SMB, so condition 2 — the egress block — was never lifted to make patching easier. The host still refused the update. See [POA&M-002 M3](POAM-002_patch-failure_winsrv-target.md).

**A re-scan was run before removal**, on 10 December, so the asset's final state is on record rather than lost with it. See [POA&M-002 M4](POAM-002_patch-failure_winsrv-target.md) — including the finding-count change, which is **not** remediation and is not recorded as such.

**What this acceptance was for.** It bought four days of contained operation while the patch route was exhausted. That was its purpose and it served it. The alternative — leaving a 25-critical host running without documented compensating controls, or deleting it before the patch route was tested — would have been worse governance in both directions.
