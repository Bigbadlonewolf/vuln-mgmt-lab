# Credentialed scans: looking inside the servers

**Bottom line.** Logging in changed the picture. Nessus found **25 critical and 48 high** findings on the Windows server, all from missing updates, and uncovered Shellshock on the training server that no outside scan had reported. The Windows server then proved impossible to patch across four attempts, so it was contained instead and the risk accepted for 30 days under [RA-003](../../governance/RA-003_risk-acceptance_unpatched-windows-server.md). The new Ubuntu payments server came back clean.

| Server | Business unit | Login result | Critical | High | What it means |
|---|---|---|---|---|---|
| winsrv-target (Windows Server 2022) | Retail Banking | **Pass** | **25** | **48** | Never updated since its March 2022 build. Patching failed four times; contained and accepted under RA-003. |
| ubuntu-target (Ubuntu Server 26.04) | Payments | **Pass** | 0 | 0 | Clean. One minor finding. |
| metasploitable (Ubuntu 8.04) | Security Training | Logged in as root; **patch check failed** | 4 | not counted* | Nessus has no patch checks left for this 2008 system. More reason to retire it. |

Scanner: Nessus Essentials, Advanced Scan, all 65,535 TCP ports. Run 4, 27 Nov to 1 Dec 2026. Details for each host are in the [screenshots below](#evidence).
\* The high-severity segment on the Metasploitable bar carries no readable label in the screenshot, and Nessus Essentials cannot export, so the exact figure is not available. No number is claimed rather than one estimated.

## Why credentialed scanning matters

An outside scan only sees what a server shows on the network: open ports and the banners that services print. It has to guess the rest. A credentialed scan logs in, reads the list of installed software, and checks each item against known flaws. It's the difference between looking at a house from the street and walking through it.

**The clean example: Metasploitable.** Same scanner, same host, same week. Logging in revealed **Shellshock** (CVE-2014-6271, critical 9.8), which the earlier non-credentialed Nessus runs had not reported. That is a controlled before-and-after.

**The Windows example, with its caveat.** The credentialed scan found 25 critical missing updates, several with an EPSS score above 0.9, meaning they are very likely to be exploited. No non-credentialed **Nessus** baseline was taken for this host, so the same before-and-after cannot be shown for it. The nearest evidence is the OpenVAS run whose login failed against the same server, which reported one medium and one low. That is a different scanner with a different plugin set, so it is indicative, not a controlled comparison.

Running a baseline now would not close the gap either: the host firewall has since been restricted to the admin box, so a scan today measures a different configuration from the one scanned on 27 November. The gap is recorded rather than papered over, and the build checklist now includes "run a non-credentialed baseline before the first credentialed scan".

## What it took to get the logins working

Only one of the three logins worked first time. Every failure was found by checking the scanner's own login report, not by trusting the finding count.

| Server | Problem | How it was found | Fix |
|---|---|---|---|
| Windows | None | Login report: Auth Pass | Set up beforehand: a local admin account, file sharing open on the firewall, Remote Registry on, and the registry setting that lets local admins keep their rights over the network |
| Ubuntu | Login worked, but the step after it hung | Login report: valid login, then Auth Fail | Ubuntu 26.04 uses a new sudo (sudo-rs) whose password prompt Nessus doesn't recognise. Switched to classic sudo before any scanner finished a credentialed run, so every scan saw the same server |
| Metasploitable | Wrong password stored in Nessus | Nessus failure report: "Failed to authenticate using the supplied password" | Reset the scan account's password, tested it by hand from Kali, then re-scanned |

**The lesson:** a credentialed scan that silently fails looks exactly like a clean server. Always check the login result before you trust the numbers.

## The OpenVAS attempt: an honest gap

The plan was to compare all three scanners with credentials. OpenVAS was set up with its own login for each server and run on 2 Dec 2026. **All three logins failed** (SMB on Windows, SSH on Ubuntu and Metasploitable), even though Nessus logged in with the same accounts.

The cause wasn't found. The OpenVAS logs showed no decryption or login errors, and the Windows run used a password that was later corrected. After about three hours, I stopped and kept Nessus as the only credentialed scanner. The failed reports are kept in [openvas/](openvas/) as evidence.

That's a judgement call. One scanner with verified logins beats three scanners that might be quietly scanning from outside. Qualys and OpenVAS remain part of the [non-credentialed comparison](../non-credentialed/).

## A control gap found while preparing the patch

Planning the Windows update meant checking how the server would reach Microsoft. That check turned up two problems with the firewall itself.

| # | Finding | Why it matters | Status |
|---|---|---|---|
| F-1 | **The egress block covers only Metasploitable.** The pfSense block rule uses an alias that holds one address, 10.10.10.100. Windows and Ubuntu were added later, and nobody added them to it. Both servers have had open internet access since they were built. | A server that's taken over could reach out to an attacker. The design says all targets are blocked; in practice only one was. | **Closed 6 Dec 2026.** .50 and .51 added to the alias; the block proven from the server itself |
| F-2 | **The pfSense admin password is still the factory default.** pfSense shows a warning banner saying so. | Anyone on the lab network who knows the default could log in and switch off the egress block, including an attacker who has taken over the deliberately weak training server, which can reach the firewall's admin page. | **Password changed 5 Dec 2026.** Screenshot of the cleared banner due by 13 Dec 2026 |

**What still held:** Metasploitable's own block worked throughout, so the conditions of RA-001 and RA-002, which cover that server only, were never breached. F-2 weakened the control those acceptances lean on, so both findings were rated P1 under POL-001 and fixed within four days.

**The lesson:** when a server joins the network, the firewall rules have to change with it. The build checklist for new servers now includes "add to the egress-block alias and test".

**How each fix was proven.** Both controls were tested, **both failed the first test**, and both were fixed and re-tested. Those failures are kept in the evidence folder rather than quietly deleted, because a control nobody has seen refuse anything is not yet a control.

- **Internet block:** the first check used a hostname and failed only at the name-lookup stage, which a typo could also cause. Re-tested against a raw address, 8.8.8.8 on port 53, which cannot be misspelled: `PingSucceeded False`, `TcpTestSucceeded False`, from source address 10.10.10.51.
- **Inbound limit:** the first test showed Ubuntu still reaching port 445, because the File and Printer Sharing rules enabled for credentialed scanning allowed SMB from **any** address. "Block by default" does nothing against an existing allow rule. Scoping those rules to 10.10.10.101 fixed it. Re-tested both ways: Kali (allowed) sees ports 135, 139 and 445 open; Ubuntu (not allowed) times out on 445.

Evidence: [LAN rules before the change](../../evidence/2026-12-02_pfsense-lan-rules-before-change.png) · [alias holding one address](../../evidence/2026-12-02_pfsense-block-alias-only-ms2.png) · [alias with all three targets](../../evidence/2026-12-05_pfsense-block-alias-all-targets.png) · [internet block proven](../../evidence/2026-12-06_winsrv-egress-blocked-full-output.png) · [firewall set to block by default](../../evidence/2026-12-06_winsrv-firewall-default-inbound-block.png) · [both directions tested](../../evidence/2026-12-06_ubuntu-blocked-winsrv-445-verified.png) · failed first tests: [inbound](../../evidence/2026-12-05_ubuntu-reaches-winsrv-445-control-failed.png), [DNS-only check](../../evidence/2026-12-06_winsrv-dns-resolution-fails-egress-blocked.png)

## Patching the Windows server: four failures and a decision

The plan was simple: install the missing updates, re-scan, and show the critical count fall from 25. It did not work.

| # | Date | What was tried | What happened |
|---|---|---|---|
| 1 | 3 Dec | Windows Update, 4 GB memory | Stuck at 44% for about 12 hours |
| 2 | 4 Dec | Windows Update, 8 GB memory and 4 CPUs | Reached 100%, then the restart hung for over a day |
| 3 | 4 Dec | Restart after the hang | Boot failed, `0xc0000017`. The cause was ours: the VM's memory had been left at 48 MB after an edit. Restoring a snapshot fixed it in ten minutes |
| 4 | 5 Dec | Windows Update again | Installed to 100%, then Windows rolled it back on restart. Build unchanged at 20348.587 |

The usual repair tool could not run either: `DISM /Online /Cleanup-Image /RestoreHealth` returned `0x800f0827`, meaning a pending update operation was in the way.

**The decision.** Rather than keep retrying, the server was contained and the remaining risk accepted for a fixed 30 days, with the patching work kept open on a dated plan:

- **[RA-003](../../governance/RA-003_risk-acceptance_unpatched-windows-server.md)** — the 25 critical and 48 high findings accepted until 5 Jan 2027, conditional on the controls above holding.
- **[POA&M-002](../../governance/POAM-002_patch-failure_winsrv-target.md)** — find the cause in the install logs, install one package by hand offline, re-scan, close by 5 Jan 2027.
- **[ADR-006](../../architecture/adr/ADR-006-contain-a-server-that-cannot-be-patched.md)** — why containment was chosen, and the target design: its own network segment, a jump box with just-in-time access, and monitoring.

**The trade-off, stated plainly.** The same controls that contain the risk are what stop Windows Update working: with no internet access it now fails with "update files are missing". That is deliberate. The remaining patch will be copied in by hand rather than downloaded, so the block stays in place.

**Snapshots did the heavy lifting.** Two bad outcomes, a 24-hour hang and an unbootable server, each cost about ten minutes because `pre-credentialled-winsrv-scan-2026-11-27` and `pre-patch-2026-12-04` existed. Taking a snapshot before each attempt was the single most useful habit in this phase.

## What happens next

| Priority | Action | Owner (simulated) | Due |
|---|---|---|---|
| 1 | Capture the pfSense dashboard with the default-password warning cleared (the last piece of F-2 evidence) | Lab owner | 13 Dec 2026 |
| 2 | Diagnose the patch rollback from the CBS log and the update history error code | Branch IT Manager, Retail Banking | 15 Dec 2026 (POA&M-002 M2) |
| 3 | Install the newest cumulative update by hand, offline | Branch IT Manager, Retail Banking | 22 Dec 2026 (M3) |
| 4 | Re-scan and record the fall in critical findings, before the Nessus licence expires on 26 Dec | Lab owner | 24 Dec 2026 (M4) |
| 5 | Retire Metasploitable | Training Platform Lead | 31 Dec 2026 (POA&M-001) |
| 6 | Keep Ubuntu on the normal patch cycle | Payments Platform Owner | Ongoing |

## How these findings are counted

Phase 1's metrics (MTTR 1.6 days, 10 of 10 fixed on time) cover the eleven P1 tickets raised against Metasploitable. The three P1s raised in this phase are tracked here and in the [risk register](../../governance/RISK-REGISTER.md) rather than in that ticket log, so the Phase 1 figures stay a closed, comparable set:

| Finding | Found | Resolved | Days | Outcome |
|---|---|---|---|---|
| F-1 egress block missing two hosts | 2 Dec 2026 | 6 Dec 2026 | 4 | Fixed and verified |
| F-2 firewall default admin password | 2 Dec 2026 | 5 Dec 2026 | 3 | Fixed; evidence due 13 Dec |
| Windows patch failure (R-16) | 27 Nov 2026 | Open | — | Accepted 30 days (RA-003), fix tracked in POA&M-002 |

Both fixed items beat the 7-day P1 deadline. The third missed it, which is why it required a written acceptance rather than a silent extension.

## Limits

- **Nessus Essentials can't export results**, so these figures come from the scanner screens, captured as screenshots. The [vmtriage](../../tools/) tool needs an export file, so it hasn't been run on these results.
- The Nessus licence ends 26 Dec 2026. After that, the screenshots are the only record.
- The Windows counts are from the grouped results view, in which related findings are rolled together.

## Evidence

**Nessus results**

| Date | What it shows | File |
|---|---|---|
| 27 Nov | Scan set up: three targets, two SSH logins and one Windows login | [credentials](nessus/2026-11-27_nessus-run4-credentials-config.png) |
| 27 Nov | Windows login passed: missing cumulative updates, Edge and .NET | [1](nessus/2026-11-27_nessus-run4-winsrv-vulns-1.png) · [2](nessus/2026-11-27_nessus-run4-winsrv-vulns-2.png) · [3](nessus/2026-11-27_nessus-run4-winsrv-vulns-3.png) · [4](nessus/2026-11-27_nessus-run4-winsrv-vulns-4.png) |
| 27 Nov | First attempt: Ubuntu and Metasploitable logins failed | [Ubuntu](nessus/2026-11-27_nessus-run4-ubuntu-auth-fail-1.png) · [Metasploitable](nessus/2026-11-27_nessus-run4-ms2-auth-fail-1.png) |
| 30 Nov | After the sudo fix: Ubuntu Auth Pass | [hosts](nessus/2026-11-30_nessus-run4-hosts-auth.png) |
| 30 Nov | Metasploitable failure reason: wrong password | [failure](nessus/2026-11-30_nessus-run4-ms2-ssh-auth-failure.png) |
| 1 Dec | Metasploitable login valid, root reached, Shellshock found | [valid login](nessus/2026-12-01_nessus-run4-ms2-valid-credentials.png) · [results](nessus/2026-12-01_nessus-run4b-ms2-vulns-1.png) |
| 1 Dec | Patch check not possible on Ubuntu 8.04 | [patch check](nessus/2026-12-01_nessus-run4-ms2-patch-assessment-failed.png) |
| 1 Dec | Final summary, all three servers | [summary](nessus/2026-12-01_nessus-run4-hosts-summary.png) |

**Patching attempts**: [KB5122882 installing](../../evidence/2026-12-02_winsrv-windows-update-installing.png) · [build unchanged after rollback](../../evidence/2026-12-05_winsrv-winver-20348-587-after-rollback.png)

**Login checks from Kali**: [Metasploitable sudo](setup/2026-11-29_kali-ssh-ms2-scansvc-sudo.png) · [Ubuntu classic sudo](setup/2026-11-30_kali-ssh-ubuntu-classic-sudo.png) · [Metasploitable first-try login](setup/2026-12-01_kali-ssh-ms2-first-try.png)

**OpenVAS attempt**: [credentials](openvas/2026-12-01_openvas-credentials.png) · [targets](openvas/2026-12-01_openvas-targets-final.png) · [Windows login failure](openvas/2026-12-01_openvas-run5-winsrv-hosts-auth.png) · [WinRM error](openvas/2026-12-01_openvas-run5-winsrv-winrm-error.png) · reports: [Windows](openvas/2026-12-02_Run5-OPENVAS-cred-winsrv_auth-fail.pdf), [Metasploitable](openvas/2026-12-02_Run5-OPENVAS-cred-ms2_auth-fail.pdf), [Ubuntu](openvas/2026-12-02_Run5-OPENVAS-cred-ubuntu_auth-fail.pdf)

Server build evidence (static addresses, scan accounts, firewall and admin-share checks) is listed in the main [evidence index](../../EVIDENCE.md).

---

## Postscript, 10 December 2026 — the pre-decommission re-scan

Both target hosts in this write-up have been decommissioned. Before they went, one last credentialed scan was run against the Windows server, so the asset's final state is on record rather than lost with it.

**Run5, Nessus credentialed, 10.10.10.51, 10 December 2026.** Same policy (Advanced Scan), same severity base (CVSS v3.0), same plugin set (last updated 11 November, which predates the Run4 baseline), authentication passed on both runs.

| Severity | Run4, 1 Dec | Run5, 10 Dec |
|---|---|---|
| Critical | 25 | 23 |
| High | 48 | 34 |
| Info | 97 | 97 |

**The host was never patched.** `winver` reported build 20348.587 on both dates, after six failed attempts. The lower numbers are not an improvement and are not recorded as one.

The whole difference is a single finding group: `Microsoft .NET Framework (Multiple Issues)`, 21 findings, present on 1 December and absent on 10 December. Every other group matched within one finding, and the information-only count was identical at 97 — the scan did the same work against the same host.

The likeliest explanation is that the patch attempt that stalled on 7 December applied .NET components before failing, changing what the patch-level plugins detect without changing the build number. **That was not confirmed.** The host was decommissioned before the question could be settled, and it is recorded as an open question rather than an answer.

What it illustrates is worth more than the answer would have been: a host can report as unpatched by version while being partially patched in fact, and a re-scan returning fewer findings is not automatically good news. On a real patch-compliance programme, both halves of that sentence cause trouble.

### The non-credentialed comparison for Windows was never closed

This write-up notes that the credentialed-versus-non-credentialed comparison exists only for Metasploitable, because no non-credentialed Nessus baseline was ever taken for the Windows host. That gap is now permanent. The host is gone, and the comparison can never be run.

## Run 6, 12 December 2026 — a scan labelled non-credentialed that logged in

**Bottom line.** Run 6 was created to be the non-credentialed baseline for the lab's own infrastructure, the first scan aimed at the scanners and the firewall rather than at the targets. It authenticated. The scan is named `RUN 6-infrastructure-non-credentialed-kali-Qualys` and it is filed here, under credentialed, because that is what it actually did. The baseline it was meant to produce does not exist.

### How it was caught

Four signals in the results, none of them the scan's name:

| Signal | What it showed |
|---|---|
| `Auth: Pass` in Host Details | Nessus authenticated to 10.10.10.101 |
| `Netstat Portscanner (SSH)` among the findings | The port list came from `netstat` over SSH, not from the network |
| `OS Identification and Installed Software Enumeration over SSH v2` | Local software inventory, which requires a login |
| Elapsed: 8 minutes | A scan of 65,535 TCP ports does not finish in eight minutes |

Supporting plugins tell the same story: `Package Manager Packages Report (nix)`, `Linux User List Enumeration`, `Linux Mounted Devices`, `OS Security Patch Assessment Available`. All of them need credentials.

### Why the port scan did not run

The scan policy had **Only run network port scanners if local port enumeration failed** enabled, with the port range correctly set to 1–65535 and a SYN scan selected. With a working SSH login, local enumeration succeeded, so by design the network port scanners were skipped. The eight-minute runtime is consistent with that and with nothing else.

This is an inference from the setting, the netstat plugin and the elapsed time together. It was not confirmed by reading the scan's audit trail, and it should be before the conclusion is relied on.

The consequence is the part that matters: **there is no network-visible port picture of 10.10.10.101 from this run.** The question Run 6 was built to answer — what the rest of lab-net can see of the scanner host — is unanswered.

### What the results do and do not show

65 findings on 10.10.10.101, one group rated Mixed (`SSL (Multiple Issues)`, 4 findings) and the remainder informational. That is a credentialed software inventory of a Kali host. It is accurate as far as it goes, and it is not an exposure assessment.

Two things remain open. The result for 10.10.10.102, the Qualys appliance, has not been reviewed; if it also reports `Auth: Pass`, credentials are reaching a host they were never configured for, which is a finding in its own right. And the source of the credentials is unestablished — the Credentials tab was intended to be empty.

### The plugin feed was in error during this run

The console showed a feed error throughout. Nessus Essentials already applies a 30-day plugin delay; a failed feed on top of that means the plugin set behind these results is of unknown age. No finding count from Run 6 should be quoted as current without the plugin set version recorded alongside it. See R-10 in the [risk register](../../governance/RISK-REGISTER.md).

### The lesson, and its mirror image

This write-up already carries the rule that came out of Run 4: *a credentialed scan that silently fails looks exactly like a clean server.* Run 6 is the same error reflected. A scan that silently succeeds at authenticating looks exactly like a non-credentialed one, and it is more dangerous, because the result appears richer rather than thinner and so invites less suspicion.

The rule generalises. **A scan's name is not evidence of what it did.** Read `Auth`, read the plugin list, read the elapsed time, then decide what you are looking at. The build checklist line added after Run 4 — "run a non-credentialed baseline before the first credentialed scan" — now needs its pair: verify the authentication state of every scan in the results, before the results are used.

### Next

Re-run as Run 7 with the Credentials tab empty **and** with *Only run network port scanners if local port enumeration failed* unchecked. Either change alone is not enough: with no credentials the first setting would be harmless, but leaving it in place keeps a single misconfiguration able to void the run again.

---

## Run 9, 20 December 2026 — the credentialed Ubuntu scan Run 5 never produced

**Bottom line.** Run 5 reported authentication failure against all three hosts on 2 December and the cause was never found. Run 9 repeated the test against the Payments host eighteen days later and authenticated. That rules out the credentials. It does not identify what broke on 2 December, and that question is now closed unanswered.

### The run

| | |
|---|---|
| Task | `Run9-OPENVAS-cred-ubuntu` |
| Target | `cred-ubuntu`, 10.10.10.50, All TCP and Nmap top 100 UDP |
| Scan config | Full and Fast |
| Credential | `scansvc-ubuntu`, SSH, re-entered from the working password before the run |
| VT feed | `202612170559` |
| Started | Mon 21 Dec 2026 00:24:08 UTC |
| Ended | Mon 21 Dec 2026 00:32:58 UTC |
| Duration | 8m 50s total, 8m 03s host scan |
| Report | [2026-12-20_Run9-OPENVAS-cred-ubuntu.pdf](openvas/2026-12-20_Run9-OPENVAS-cred-ubuntu.pdf) |

The target definition was reused unchanged from Run 5, so the only variable between the two runs is the platform.

### Authentication

The report answers this directly rather than by inference:

| Host | Protocol | Result | Port/User |
|---|---|---|---|
| 10.10.10.50 | SSH | Success | Protocol SSH, Port 22, User `scansvc` |

Two findings corroborate it. The RETbleed and Speculative Store Bypass results are read from `/sys/devices/system/cpu/vulnerabilities/` and carry `(SSH response)` in their detection output. Neither is reachable from the network.

This is the test Run 6 should have been read with. A header line stating the authentication result is stronger evidence than any plugin-by-plugin inference, and it was available in the report the whole time.

### Results

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 0 |
| Medium | 2 |
| Low | 3 |
| Log | 0 shown |

108 results before filtering, 5 after. The filter is QoD 70 or above with Log, Debug and False Positive suppressed.

The two mediums are missing kernel mitigations for RETbleed (CVSS 6.5, CVE-2022-29900/29901) and Speculative Store Bypass (CVSS 5.5, CVE-2018-3639), both reported Vulnerable by the kernel's own sysfs interface. The three lows are weak SSH MAC algorithms on 22/tcp, ICMP timestamp reply, and TCP timestamps.

### What this run does not show

**No package-level vulnerabilities appear.** A credentialed Ubuntu scan would normally raise Ubuntu Security Notice results against installed package versions, and none are present above the filter threshold. Two readings fit: the host is current on patches, or the Ubuntu local security checks produced nothing. The 103 filtered results were not reviewed, and reviewing them would have settled it.

**This is now permanently unanswerable.** The host was torn down on 20 December. [Run 10](../non-credentialed/README.md) does not settle it either — a non-credentialed scan would not raise package findings in any case, so it is silent on whether the checks fired. The review needed to happen while the host existed and did not. No claim is made either way, and none can be.

~~The duration is not a concern here, for the reason it was in Run 6. Run 7 took 8m 03s for a single host against the same port list. Run 9's host scan took 8m 03s. The port scan ran.~~

**Struck 20 December 2026.** The reasoning was sound on its own terms and the conclusion is still right — the port scan did run — but the argument is not. [Run 10](../non-credentialed/README.md) scanned the same host with the same port list and the same config, without credentials, and took 17m 02s against Run 9's 8m 03s. Runtime distinguishes a scan that ran from one that did not. It does not indicate whether credentials were used, and here it points the opposite way to the intuition. The struck text is left in place rather than deleted, because a repository that quietly removes its wrong arguments is worth less than one that shows them.

### Disposition

Recorded in the [closure report](../../reports/CLOSURE-REPORT.md) as partly answered: credentials ruled out, cause unidentified, not reproducible. The stack that ran Run 9 is not the stack that ran Run 5 — the feed moved from `202611210546` to `202612170559` and every service was restarted after the 18 December disk-exhaustion outage. The conditions of 2 December no longer exist.
