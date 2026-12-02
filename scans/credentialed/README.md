# Credentialed scans: looking inside the servers

**Bottom line.** Once the scanner could log in, the riskiest server turned out to be the one that looked safest from outside. From outside, the Windows file server showed nothing urgent: one medium and one low finding. With a login, Nessus found **25 critical and 48 high** findings, all from missing Windows updates. The new Ubuntu payments server came back clean. The old training server turned out to be too old for the scanner to check its patches at all.

| Server | Business unit | Login result | Critical | High | What it means |
|---|---|---|---|---|---|
| winsrv-target (Windows Server 2022) | Retail Banking | **Pass** | **25** | **48** | Never updated since its March 2022 build. A few cumulative updates clear most of it. |
| ubuntu-target (Ubuntu Server 26.04) | Payments | **Pass** | 0 | 0 | Clean. One minor finding. |
| metasploitable (Ubuntu 8.04) | Security Training | Logged in as root; **patch check failed** | 4 | small* | Nessus has no patch checks left for this 2008 system. More reason to retire it. |

Scanner: Nessus Essentials, Advanced Scan, all 65,535 TCP ports. Run 4, 27 Nov to 1 Dec 2026. Details for each host are in the [screenshots below](#evidence).
\* The high segment on the Metasploitable bar is too small to carry a label in the screenshot, so no count is claimed.

## Why credentialed scanning matters

An outside scan only sees what a server shows on the network: open ports and the banners that services print. It has to guess the rest. A credentialed scan logs in, reads the list of installed software, and checks each item against known flaws. It's the difference between looking at a house from the street and walking through it.

This lab shows the gap clearly:

- **Windows:** the outside view (the OpenVAS run whose login failed) found one medium and one low finding. The inside view found 25 critical missing updates, several with an EPSS score above 0.9, meaning they're very likely to be exploited.
- **Metasploitable:** logging in revealed **Shellshock** (CVE-2014-6271, critical 9.8), which no outside scan had reported.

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
| F-1 | **The egress block covers only Metasploitable.** The pfSense block rule uses an alias that holds one address, 10.10.10.100. Windows and Ubuntu were added later, and nobody added them to it. Both servers have had open internet access since they were built. | A server that's taken over could reach out to an attacker. The design says all targets are blocked; in practice only one was. | Open. Add .50 and .51 to the alias, then prove the block with a connection test |
| F-2 | **The pfSense admin password is still the factory default.** pfSense shows a warning banner saying so. | Anyone on the lab network who knows the default could log in and switch off the egress block, including an attacker who has taken over the deliberately weak training server, which can reach the firewall's admin page. | Open. Change the password, then capture the banner gone |

**What still holds:** Metasploitable's own block works, so the conditions of RA-001 and RA-002, which cover that server only, are still met. F-2 weakens the control those acceptances lean on, so both findings are rated P1 under POL-001 and are being fixed now.

**The lesson:** when a server joins the network, the firewall rules have to change with it. The build checklist for new servers now includes "add to the egress-block alias and test".

Evidence: [LAN rules before the change](../../evidence/2026-12-02_pfsense-lan-rules-before-change.png) · [block alias holding one address](../../evidence/2026-12-02_pfsense-block-alias-only-ms2.png)

## What happens next

| Priority | Action | Owner (simulated) | Due |
|---|---|---|---|
| 1 | Install the latest Windows cumulative update on winsrv-target, then re-scan to prove critical findings drop | Branch IT Manager, Retail Banking | Within 7 days for KEV-listed items, 30 days for the rest (POL-001) |
| 0 | Close F-1 and F-2: change the pfSense admin password; add .50 and .51 to the egress-block alias and prove it with a failed connection test | Lab owner | Now (P1) |
| 2 | Retire Metasploitable | Training Platform Lead | 31 Dec 2026 (POA&M-001) |
| 3 | Keep Ubuntu on the normal patch cycle | Payments Platform Owner | Ongoing |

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

**Login checks from Kali**: [Metasploitable sudo](setup/2026-11-29_kali-ssh-ms2-scansvc-sudo.png) · [Ubuntu classic sudo](setup/2026-11-30_kali-ssh-ubuntu-classic-sudo.png) · [Metasploitable first-try login](setup/2026-12-01_kali-ssh-ms2-first-try.png)

**OpenVAS attempt**: [credentials](openvas/2026-12-01_openvas-credentials.png) · [targets](openvas/2026-12-01_openvas-targets-final.png) · [Windows login failure](openvas/2026-12-01_openvas-run5-winsrv-hosts-auth.png) · [WinRM error](openvas/2026-12-01_openvas-run5-winsrv-winrm-error.png) · reports: [Windows](openvas/2026-12-02_Run5-OPENVAS-cred-winsrv_auth-fail.pdf), [Metasploitable](openvas/2026-12-02_Run5-OPENVAS-cred-ms2_auth-fail.pdf), [Ubuntu](openvas/2026-12-02_Run5-OPENVAS-cred-ubuntu_auth-fail.pdf)

Server build evidence (static addresses, scan accounts, firewall and admin-share checks) is listed in the main [evidence index](../../EVIDENCE.md).
