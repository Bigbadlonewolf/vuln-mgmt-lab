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
| M1b | Capture the pfSense dashboard with the default-password warning cleared (the last evidence for RA-003 control C-4) | 13 Dec 2026 | **Met 6 Dec 2026** (7 days early) | [Dashboard screenshot, no warning banner](../evidence/2026-12-06_pfsense-dashboard-no-default-password-warning.png) |
| M2 | Find the cause, in this order: (a) read the failure code in Windows Update history and the last `FAILED`/`ERROR` lines of `C:\Windows\Logs\CBS\CBS.log`; (b) check for a stuck operation via `C:\Windows\WinSxS\pending.xml` and the `RebootPending` registry key; (c) try `DISM /Online /Cleanup-Image /RevertPendingActions`, then restart; (d) if that is refused or unsupported on this servicing state, try `DISM /Online /Cleanup-Image /StartComponentCleanup` and `sfc /scannow`; (e) if the component store is corrupt, repair it from the installation ISO with `/Source:wim:` since the server has no internet access | 15 Dec 2026 | **Partially met, 10 Dec 2026** — steps (a)–(e) all attempted; a single root cause was **not** established before the asset was decommissioned | See "M2 — what the diagnosis found" below |
| M3 | Install the **newest** cumulative update for build 20348 as a single `.msu`, copied in from the host rather than downloaded, with a fresh snapshot taken first. If it is rejected, install the matching servicing stack update first and retry | **22 Dec 2026** (pulled forward; see the deadline risk below) | **Attempted and failed, 7–10 Dec 2026. Closed 10 Dec as void — asset decommissioned** | [`winver` unchanged at 20348.587 after six attempts](../evidence/2026-12-10_winsrv-winver-20348-587-after-six-attempts.png) |
| M4 | Re-scan with Nessus (credentialed) and record the fall in critical findings | **24 Dec 2026** (before the licence expires) | **Met 10 Dec 2026** (14 days early, before both the licence expiry and the decommissioning) | [Run5 summary](../evidence/2026-12-10_run5-nessus-cred-winsrv-summary-23crit-34high.png) · [Run4 comparison](../evidence/2026-12-10_run4-nessus-cred-comparison-25crit-48high.png) |
| M5 | Close RA-003, or re-accept with reasons if the patch still fails | 5 Jan 2027 | **Met 10 Dec 2026** — RA-003 closed by decommissioning, not by expiry or re-acceptance | [RA-003](RA-003_risk-acceptance_unpatched-windows-server.md) |

## M2 — what the diagnosis found, and what it did not

M2 is recorded as **partially met**. All five prescribed steps were attempted; none produced a definitive root cause, and the asset was decommissioned before one was established. Writing it up as "met" would overstate the result.

What was ruled out, each with evidence:

| Hypothesis | Verdict |
|---|---|
| Insufficient memory or CPU | **Ruled out.** 4096 MB, 2 vCPUs — adequate for Server 2022 |
| Insufficient disk | **Ruled out.** 34.1 GB free of 49.4 GB |
| Host hung | **Ruled out.** PowerShell responded instantly throughout. The OS was healthy; the servicing operation was not |
| Egress block starving Windows Update of payload | **Ruled out for the final attempt.** DISM was run with `/LimitAccess`, which stops it reaching Windows Update at all, and it stalled regardless |
| Corrupt component store | **Not ruled out, not confirmed.** `/RestoreHealth` from the installation ISO ran for roughly 67 hours and reached 27.1% without completing |
| Deep VirtualBox snapshot chain degrading large sequential I/O | **Not tested.** A snapshot was taken before each of six attempts; the chain was never flattened or measured |

The honest conclusion is that six servicing operations on this host all stalled partway and never completed, while the operating system itself stayed responsive. That signature is recorded; its cause is not.

## M3 — the sixth and final attempt, 7–10 December 2026

The offline route was attempted exactly as M3 specifies. It failed, and the asset was retired rather than patched.

| Step | What happened |
|---|---|
| Prerequisite chain established | The November 2026 cumulative (KB5131090, build 20348.5870) could not be applied directly. Its own Microsoft article requires a July 2025 or later update first, plus servicing stack KB5131089. The host was on 20348.587 — February 2022 — roughly four and a half years behind |
| KB5062572 downloaded and transferred | July 2025 cumulative, 399.5 MB, downloaded on the admin host and copied to the server over SMB rather than downloaded by it, so the egress block (RA-003 condition 2) was never lifted |
| `wusa` install, 7 Dec | Ran for approximately eight hours at "Installing", then stalled. The OS stayed responsive throughout — PowerShell answered instantly — so the host was not hung; the installer was |
| `DISM /RestoreHealth` from the installation ISO, 7–10 Dec | Run with `/Source:wim:` and `/LimitAccess` exactly as M2(e) prescribes. Reached 27.1% over roughly 67 hours. An operation that normally completes in 10–30 minutes |
| Resources ruled out | 4096 MB RAM, 2 vCPUs, 34.1 GB free of 49.4 GB. None of these was the constraint |

**Six attempts, one outcome.** The build number never moved off 20348.587. The decision recorded on 10 December was to decommission the asset rather than continue, which is a treatment of **Avoid**.

## M4 — the pre-decommission re-scan, 10 December 2026

Run with Nessus credentialed against 10.10.10.51 before removal, with the same policy (Advanced Scan), the same severity base (CVSS v3.0) and the same plugin set (last updated 11 November, which predates the Run4 baseline) as Run4. Authentication passed on both runs.

| Severity | Run4, 1 Dec | Run5, 10 Dec | Change |
|---|---|---|---|
| Critical | 25 | 23 | −2 |
| High | 48 | 34 | −14 |
| Medium | 6 | *not recorded* | — |
| Info | 97 | 97 | 0 |

**This is not remediation and is not counted as such.** The host was never patched; `winver` reported 20348.587 on both dates.

The entire difference is one finding group. `Microsoft .NET Framework (Multiple Issues)`, carrying 21 findings, was present on 1 December and absent on 10 December. Every other group matched within one finding, and the information-only count was identical at 97 — meaning the scan did the same work against the same host.

The most likely explanation is that the stalled 7 December patch attempt applied .NET components before it failed, changing what the patch-level plugins detect without changing the build number. **The cause was not established before decommissioning** and the host no longer exists to test. It is recorded here as an open question rather than a conclusion.

The honest reading for a patch-compliance programme: a host can report as unpatched by version while being partially patched in fact, and a re-scan showing fewer findings is not automatically good news.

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
