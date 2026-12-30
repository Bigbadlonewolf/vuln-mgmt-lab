# Remediation register

Exported from the live tracker on 27 Nov 2026. Issue numbers come from the first OpenVAS scan (24 Nov). Due date = scan date + the days allowed for the tier ([POL-001](POL-001_vulnerability-remediation-standard.md)). CSV copy: [data/remediation-register.csv](../data/remediation-register.csv).

This is the **inventory view**: every issue from the first scan, any priority. Issue-level figures: 6 issues fully fixed, all on time, average 2.2 days (clock from 24 Nov).

**Headline metrics are counted per ticket, not per issue.** Ticket view: MTTR 1.6 days, 10 of 10 on time. Why the two differ, and the standard used: [METRICS.md](../METRICS.md).

**Read those figures against the table, not instead of it.** "All on time" describes the issues that were fixed. It does not describe the register as a whole. Issues **1** and **5** are P1 items that passed their 1 December deadline unfixed and were closed nine days later by decommissioning the host. Issues 7, 10, 12 (in part), 11, 13 and 14 were also closed by **Avoid** rather than by remediation. Eight of the fourteen rows end in a retired asset. A remediation statistic that counted those as successes would be measuring the delete key.

| # | Issue | Tier | Due | Fixed | Days to fix | Met deadline | Why this tier | KEV | Max EPSS | Scan confirmed | Fix | Status / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | End-of-life OS (Ubuntu 8.04) | P1 | 2026-12-01 |  |  | **N — 9 days overdue** | No vendor fixes since 2013 | - | - | Yes | Retire or replace | Contained 23 Nov (isolated network, egress blocked). **The P1 deadline of 1 Dec passed with the OS unchanged.** Closed 10 Dec 2026 by **Avoid** — host decommissioned, 21 days before the POA&M-001 date. Not remediation, and the missed deadline stands |
| 2 | Backdoors (vsftpd, Ingreslock, UnrealIRCd) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan got a root shell | N | 0.96184 | Yes, root shell | Disable services | VT-001. Verified by Nessus 3b, OpenVAS 1b, Qualys 2c |
| 3 | Remote code execution, no login (DistCC, dRuby, Java RMI, r-services) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan ran commands | N | 0.87359 | Yes | Disable services | VT-002. Verified by OpenVAS 1b, Qualys 2c |
| 4 | Default or weak logins | P1 | 2026-12-01 | 2026-11-27 | 3 | Y | Scan logged in | N | 0.53338 | Yes, logged in | Change passwords, lock accounts | VT-003. Reopened after OpenVAS 1b (OS accounts), re-fixed same day, verified by OpenVAS 1c. msfadmin default kept (RA-001 amendment 2) |
| 5 | Outdated web software (Ghostcat, PHP-CGI and others) | P1 | 2026-12-01 |  |  | **Partial — overdue on the remainder** | 2 CVEs in KEV; PHP-CGI exploited by scan | Y | 0.99998 | Yes | Mitigate / accept | Ghostcat mitigated (VT-004, verified). PHP-CGI accepted (VT-010, RA-001 amendment 1). **The TWiki, Apache, phpMyAdmin and jQuery version findings were never fixed and passed the 1 Dec P1 deadline.** Closed 10 Dec 2026 by **Avoid** — host decommissioned. One of two KEV CVEs on this row was mitigated; the other was accepted, then avoided |
| 6 | Web server misconfiguration (PUT upload, TRACE) | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | PUT upload worked | N | 0.37022 | Yes | Harden Apache | VT-005. Verified by Nessus 3b, OpenVAS 1b. /doc listing and phpinfo remain |
| 7 | Deliberately vulnerable apps (DVWA, Mutillidae) | Accepted | 2027-02-22 |  |  | Superseded | Kept as training targets | N | 0.0307 | Yes | None | RA-001 **closed 10 Dec 2026 — asset decommissioned**, 74 days before its 22 Feb 2027 review. Treatment Accept → **Avoid**. The apps were never hardened; they went with the host |
| 8 | Samba command execution, null session | P1 | 2026-12-01 | 2026-11-26 | 2 | Y | Scan ran a command | N | 0.49759 | Yes | Reconfigure | VT-006. Verified by Nessus 3b, OpenVAS 1b, Qualys 2c. SMB signing not enforced (P3) |
| 9 | UnrealIRCd | P2 | 2026-12-24 | 2026-11-26 | 2 | Y | CVSS 8.1, not proven | N | 0.0127 | Version only | Disable | Closed with VT-001 |
| 10 | Cleartext protocols (Telnet, FTP, VNC) | P3 | 2027-02-22 |  |  | Superseded | Configuration weakness | - | - | Config check | Replace with encrypted versions | **Closed 10 Dec 2026 by Avoid** — host decommissioned 74 days before the P3 deadline. Never fixed; Telnet, FTP and VNC were still listening when the VM was removed |
| 11 | PostgreSQL TLS (5432) | P2 | 2026-12-24 |  |  | Superseded | EPSS 0.99999 (POODLE), not proven | N | 0.99999 | Config check | TLS config + new cert | Weak-key cert replaced (VT-011, verified). Old protocols and ciphers **superseded by retirement — PERMANENT from 10 Dec 2026**. The host was decommissioned 14 days before this deadline, so the reversion condition can never fire |
| 12 | SSH crypto (22) | P3 | 2027-02-22 |  |  | Part fixed, part superseded | Configuration weakness | - | - | Config check | Replace host key; accept algorithms | Weak host key replaced (VT-009, 26 Nov, verified by Nessus Run 3c) — **this part was genuinely remediated and counts**. Legacy ciphers, KEX and MACs were accepted under RA-002, **closed 10 Dec 2026 by Avoid** when the host went; they were never changed |
| 13 | SMTP (25) | P2 | 2026-12-24 |  |  | Superseded | EPSS 0.33, not proven | N | 0.33341 | Version/config check | Patch and reconfigure | Weak-key cert replaced (VT-011, verified). STARTTLS injection and VRFY **superseded by retirement — PERMANENT from 10 Dec 2026**, 14 days before this deadline |
| 14 | Network information leaks | P4 | 2027-05-23 |  |  | Superseded | Low impact | N | 0.32154 | Yes | sysctl / firewall, or accept | **Closed 10 Dec 2026 by Avoid** — host decommissioned 164 days before the P4 deadline. TCP and ICMP timestamps were never suppressed |

## Decision, 6 Dec 2026: the P2 TLS items are superseded, not missed

**Issues 11 and 13 will not be fixed.** Both are due 24 Dec 2026. Metasploitable is removed on 31 Dec 2026 under [POA&M-001](POAM-001_eol-os_metasploitable2.md) M3. Hardening TLS on a host that is deleted seven days later buys seven days of protection on a system that holds no data, cannot reach the internet, and exists only as a scanner target.

**Why this is a decision and not a slipped deadline.** The difference matters. A slipped deadline is a fix that did not happen. This is a treatment change recorded before the due date, with a reason, an owner and a condition, which is what NIST IR 8286 expects when circumstances change between the decision and the deadline. The treatment moves from **mitigate** to **avoid**: the weakness goes away with the host.

**What was already fixed.** Both issues were partly remediated on 27 Nov. VT-011 replaced the Debian weak-key certificate they shared, verified by Nessus Run 3c. What remains is the old protocol and cipher configuration, plus STARTTLS command injection and VRFY on port 25. None of these was proven exploitable by any scanner; all three were raised on version or configuration checks.

**The condition.** This holds only while the retirement holds.

> If Metasploitable is still running on **1 Jan 2027**, issues 11 and 13 return as open P2 items, already past their deadline, and must be fixed or formally accepted within seven days.

That condition is the point. Superseding work because a host is going away is sound; superseding it because a host is *supposed* to be going away, and then not checking, is how findings quietly disappear.

**Recorded in:** risk register R-05 (treatment changed to Avoid), POA&M-001 (M2 decision), this register.

**Decided by:** Lanre Oluokun, as risk manager. Approver for a P2 treatment change under the [approval matrix](OWNERSHIP-AND-APPROVALS.md) is the business-unit head: Head of Security Training (simulated). Same person; see R-07.

## Update, 10 December 2026 — the supersession is now permanent

The 6 December decision made issues 11 and 13 superseded *conditionally*: if Metasploitable were still running on 1 January 2027, both would revert to overdue P2 items needing a fix or a formal acceptance within seven days.

**The host was decommissioned on 10 December 2026**, fourteen days before the 24 December deadline and three weeks before the reversion date. The condition can no longer fire. Both issues close as superseded by **Avoid**.

Neither was fixed. That is the honest record: the deadline would have been missed, and the asset was retired before it arrived. Retiring an asset is a legitimate treatment, but it is not remediation, and these two rows are not counted toward the remediation statistics.

---

## Infrastructure remediation, 10 December 2026 — pfSense upgraded to 2.9.2

The rows above all come from the first OpenVAS scan of Metasploitable. This section covers the firewall, which was never a scan target and so never appeared in that table. It is recorded here because it is the first entry in this register closed by **patching** rather than by deleting the asset.

| Item | Asset | Treatment | Raised | Fixed | Status |
|---|---|---|---|---|---|
| I-1 | pfSense (10.10.10.1) running a release behind current | Mitigate — patch | 10 Dec 2026, 21:06 EST | 10 Dec 2026, 21:16 EST | Fixed; **package-level confirmation outstanding** |

**Before:** 2.8.1-RELEASE (built 27 Oct 2026), FreeBSD 15.0-CURRENT, dashboard reporting 2.9.2 available ([screenshot](../evidence/2026-12-10_pfsense-2-8-1-before-upgrade-2-9-2-available.png)).

**After:** 2.9.2-RELEASE (built 7 Dec 2026), FreeBSD 16.0-CURRENT, both interfaces up, web interface reachable from 10.10.10.101 ([screenshot](../evidence/2026-12-10_pfsense-2-9-2-after-upgrade-freebsd16.png)). Ten minutes end to end, including the reboot.

### Why this was treated as more than a routine point release

2.9.0 moved the base operating system from FreeBSD 15 to FreeBSD 16. A major base change wearing a point-release number carries a documented failure mode in which the package stage completes, the post-reboot stage does not, and the system is left with new core components and old metadata — on a VM this has presented as a broken PHP install and no web interface. On a firewall that is also the gateway and the DHCP server, that failure takes the network with it.

The upgrade was run from the web interface, which is the path with the reported failures, rather than from the command line. It completed cleanly. That is the outcome, not a vindication of the method: the risk was real and did not land.

### What is still outstanding

The dashboard reads the version from `/etc/version`, and `/etc/version` is precisely the file that reports the old version in the partial-upgrade case. A dashboard showing 2.9.2 is consistent with a clean upgrade and also consistent with a failure — the FreeBSD 16.0-CURRENT line is good supporting evidence that the kernel moved, but it is not the same as confirming the package set.

> **Open:** confirm `pkg-static info | grep pfSense-base` reports `pfSense-base-2.9.2`, and confirm the LAN egress-block rule survived the upgrade. Until both are checked, this item is recorded as fixed on dashboard evidence only.

### What it changes

Before tonight, the firewall being behind was one gap among many on a network of deliberately vulnerable hosts. After the decommissioning of both targets it is the only enforcement point left, and it is now current.

That matters for **R-15**. The finding — that any host on `lab-net` can reach the pfSense management interface on 443 and 80 — now stands on its own. There is no version gap beside it and no vulnerable host to attribute it to. The firewall is patched, correctly configured in every other respect tested so far, and still administratively reachable from the network it contains. That is a cleaner and more useful finding than the one on record this morning.

### Correction to the record

[SSP-LITE](SSP-LITE.md) and [NETWORK.md](../architecture/NETWORK.md) both recorded **pfSense 2.7.2**. That was wrong before tonight's upgrade, not merely out of date: the firewall was already on 2.8.1 when those artifacts were last reviewed. The system inventory in an SSP exists to answer "what is actually running," and on the one device that enforces every network control in this lab, it was answering incorrectly. Both files are corrected to 2.9.2 as part of this entry.

The lesson is worth more than the correction. The inventory was not checked against the asset — it was carried forward. A control mapping built on an inventory nobody re-verified is a mapping of what was believed to be there.

## Infrastructure phase, from 18 December 2026

The table above is the Metasploitable cycle and is closed. From Run 7 onward the programme scans the lab's own infrastructure, which POL-001 has always had in scope. Those findings are tracked here.

| # | Issue | Asset | Tier | Due | Fixed | Met deadline | Why this tier | KEV | CVSS | Scan confirmed | Fix | Status / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VT-012 | ICMP Timestamp Reply Information Disclosure (CVE-1999-0524) | lab-qualys-scanner 10.10.10.102 | P4 | 2027-06-16 |  | Open | Low impact, information leak — POL-001 P4, 180 days | N | 2.1 | Yes, OpenVAS Run 7 (QoD 80%) | Firewall ICMP type 13 at the lab-net boundary, or accept | Open. The asset is a sealed vendor appliance with no shell and no patch path ([ADR-008](../architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md)), so the vendor-fix route does not exist. Mitigation or acceptance only. Tracked as R-19 |
