# POA&M-002 — Windows Updates Fail to Install on winsrv-target

*Home-lab governance exercise, written to enterprise banking standards. Business roles named here are simulated.*

| Field | Value |
|---|---|
| ID | POA&M-002 |
| Issue | 25 critical and 48 high findings from missing Windows updates; the updates will not install |
| Asset | winsrv-target, `10.10.10.51`, Windows Server 2022, build 20348.587 |
| Business unit | Retail Banking (simulated) |
| Weakness | Cumulative update KB5122882 installs to 100%, then rolls back on restart. The repair tool is blocked by a pending operation (`0x800f0827`) |
| Weakness identified | 27 Nov 2026, Nessus credentialed scan Run 4 (the missing updates) |
| Patch failure identified | 3 Dec 2026, first install attempt |
| Tier and policy deadline | P1 under POL-001: seven days from detection, 27 Nov + 7 = **4 Dec 2026**. The deadline runs from the scan, not from the first failed attempt |
| Can the deadline be met? | No. Four attempts failed; the cause is not yet known |
| Scheduled completion | **5 Jan 2027** |
| Point of contact | Lanre Oluokun |
| Resources needed | Lab time; the update package from the Microsoft Update Catalog, copied in by hand |
| Status | Open |
| Linked acceptance | RA-003 (interim risk accepted for 30 days) |

## Bottom line

The server cannot take its updates through Windows Update, and the usual repair tool will not run. Rather than keep retrying the same way, the plan is to find the real reason in the install logs, then install one package by hand, offline, and prove the result with a re-scan. Until that is done, the risk is contained by RA-003's controls, not by patching.

## What has been tried

| # | Date | Method | Result |
|---|---|---|---|
| 1 | 3 Dec | Windows Update, 4 GB memory, 2 CPUs | Stuck at 44% overnight, about 12 hours |
| 2 | 4 Dec | Windows Update, 8 GB memory, 4 CPUs | Reached 100%; the restart then hung for over 24 hours |
| 3 | 4 Dec | Restart after the hang | Boot failed, `0xc0000017` ("not enough memory to create a ramdisk"). Traced to the VM memory being left at 48 MB after an edit, not to the update. Snapshot restored |
| 4 | 5 Dec | Windows Update retry | Installed to 100%, rolled back on restart. Build unchanged at 20348.587 |

Every attempt was the **same package**, KB5122882 (2026-09 cumulative update, version 21H2). Windows Update works forward from the installed build, so nothing newer is offered until that one installs. M3 therefore skips the queue with a newer cumulative update applied by hand.
| — | 5 Dec | `DISM /Online /Cleanup-Image /RestoreHealth` | Failed with `0x800f0827`: a pending update operation blocks it |
| — | 6 Dec | Windows Update, after the egress block | `0x80070003`, "update files are missing". Expected: the server can no longer download. Updates paused |

**What the failures taught us.** More memory fixed the hang but not the install. The boot failure was our own configuration mistake, not the update, and the snapshot made that a 10-minute setback instead of a lost server. The rollback is the real problem and is still unexplained.

## Milestones

| # | Milestone | Due | Status | Evidence |
|---|---|---|---|---|
| M1 | Contain: block internet access and limit inbound access to the admin box, both verified | 6 Dec 2026 | **Met**, 6 Dec 2026 | [egress](../evidence/2026-12-06_winsrv-egress-blocked-full-output.png) · [inbound](../evidence/2026-12-06_ubuntu-blocked-winsrv-445-verified.png) |
| M1b | Capture the pfSense dashboard with the default-password warning cleared (the last evidence for RA-003 control C-4) | 13 Dec 2026 | Open | Dashboard screenshot |
| M2 | Find the cause, in this order: (a) read the failure code in Windows Update history and the last `FAILED`/`ERROR` lines of `C:\Windows\Logs\CBS\CBS.log`; (b) check for a stuck operation via `C:\Windows\WinSxS\pending.xml` and the `RebootPending` registry key; (c) try `DISM /Online /Cleanup-Image /RevertPendingActions`, then restart; (d) if that is refused or unsupported on this servicing state, try `DISM /Online /Cleanup-Image /StartComponentCleanup` and `sfc /scannow`; (e) if the component store is corrupt, repair it from the installation ISO with `/Source:wim:` since the server has no internet access | 15 Dec 2026 | Open | Error code and log extract recorded in this file |
| M3 | Install the **newest** cumulative update for build 20348 as a single `.msu`, copied in from the host rather than downloaded, with a fresh snapshot taken first. If it is rejected, install the matching servicing stack update first and retry | **22 Dec 2026** (pulled forward; see the deadline risk below) | Open | `winver` before and after, showing the build revision rise |
| M4 | Re-scan with Nessus (credentialed) and record the fall in critical findings | **24 Dec 2026** (before the licence expires) | Open | Before and after host summary screenshots |
| M5 | Close RA-003, or re-accept with reasons if the patch still fails | 5 Jan 2027 | Open | Updated RA-003 |

## Constraint worth noting

The two controls that contain the risk (no internet, inbound limited to the admin box) are the same controls that stop Windows Update working. That is the trade-off made deliberately in RA-003: containment now, patching by hand later. The package for M3 is therefore downloaded on the host PC and copied into the VM, so the block stays in place throughout.

**Deadline risk:** the Nessus Essentials licence expires **26 Dec 2026** (risk R-10). M3 and M4 have therefore been pulled forward to 22 and 24 December, ahead of the licence expiry, with 5 Jan kept only as the final close-out date for M5.

## Interim risk (4 Dec 2026 to 5 Jan 2027)

Between the policy deadline and the scheduled fix, the server stays unpatched. Accepted under **RA-003** on its stated conditions. If any condition fails, the server is powered off until it is patched.

## Framework mapping

- **NIST CSF 2.0:** ID.RA-06, PR.PS-02 (software maintenance), RS.MA-01.
- **NIST SP 800-53 Rev. 5:** CA-5 (Plan of Action and Milestones), SI-2 (Flaw Remediation), SC-7 (Boundary Protection), CM-3 (Configuration Change Control).
- **CIS Controls v8:** 7.3, 7.4 (patch management), 4.1.
- **ISO/IEC 27001:2022:** A.8.8, A.8.32 (change management).
- **NYDFS Part 500:** 500.5.
