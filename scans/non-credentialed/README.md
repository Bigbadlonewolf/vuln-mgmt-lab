# Non-credentialed scans

Scanners log in to nothing. They see only what the network exposes.

Three phases. Runs 1 to 3c, November 2026, scanned the target: Metasploitable 2 at 10.10.10.100, since decommissioned. Run 7, December 2026, scanned the lab's own infrastructure — the scanners themselves, which POL-001 has always had in scope and which had never been scanned. Run 10, 20 December 2026, scanned the Payments host hours before teardown, to give the programme one matched credentialed and non-credentialed pair on the same host.

## Runs

| Run | Scanner | Date | Ports | When | Result |
|---|---|---|---|---|---|
| Run 1 | OpenVAS (Full and fast) | 24 Nov 2026 | All IANA TCP | Before fixes | 54 results (QoD 70+): 11 Critical, 8 High |
| Run 2 | Qualys CE | 25 Nov 2026 | ~2,800 standard TCP | Before fixes | 307 detections: 73 Confirmed, 234 Potential |
| Run 2b | Qualys CE (Lab-FullTCP) | 26 Nov 2026 | All 65,535 TCP | Before fixes | 308 detections |
| Run 3 | Nessus Essentials (Basic) | 26 Nov 2026 | All 65,535 TCP | Before fixes | 28 findings + 72 info: 7 Critical, 4 High |
| Run 3b | Nessus Essentials | 26 Nov 2026 | All 65,535 TCP | After fixes | 81 total: 3 Critical, 1 High |
| Run 1b | OpenVAS | 27 Nov 2026 | All TCP + top 100 UDP | After fixes | 39: 3 Critical, 4 High (VT-003 reopened) |
| Run 2c | Qualys CE (Lab-FullTCP) | 27 Nov 2026 | All 65,535 TCP | After fixes | 51 Confirmed, 170 Potential, 0 Severity-5 confirmed |
| Run 1c | OpenVAS | 27 Nov 2026 | All TCP + top 100 UDP | After VT-003 re-fix | 35: 2 Critical, 3 High |
| Run 3c | Nessus Essentials | 27 Nov 2026 | All 65,535 TCP | Final check | 80 total: 2 Critical, 1 High. Weak Debian TLS key gone |

## Files

- `openvas/`: PDF and CSV exports.
- `qualys/`: PDF and CSV exports.
- `nessus/`: screenshots. Nessus Essentials cannot export, so results are recorded from the web interface with grouping disabled.

## What each scanner alone would have missed

| Scanner | Missed (found by another) |
|---|---|
| OpenVAS | ISC BIND (KEV), TFTP /etc/passwd theft, Tomcat manager default login, weak Debian keys |
| Qualys | dRuby, Java RMI, PostgreSQL and VNC default logins, proved PUT upload, weak Debian keys |
| Nessus | DistCC, r-services, anonymous FTP, OS-account default logins, vsftpd and UnrealIRCd backdoors, BIND KEV CVE |

No single scanner gave the full picture.

## Run 7, 18 December 2026 — the infrastructure, from the network

**Bottom line.** The lab's two scanner hosts were scanned from the network for the first time. The Kali host returned nothing, and nothing is the correct answer: it has no listening service on its lab-net address. The Qualys appliance returned one low-severity finding. The interesting result is not the finding, it is that the host running all three scanners has a measured network attack surface of zero.

| Host | Scan window (UTC) | Duration | Critical | High | Medium | Low |
|---|---|---|---|---|---|---|
| 10.10.10.101 (Kali, scanner host) | 01:38:05 – 01:39:00 | 55 s | 0 | 0 | 0 | 0 |
| 10.10.10.102 (Qualys CE appliance) | 01:38:05 – 01:46:08 | 8 m 03 s | 0 | 0 | 0 | 1 |

Task `Run7-OPENVAS-noncred-infrastructure-kali-qualys`, 19 Dec 01:36:36 to 01:46:13 UTC, which is the evening of 18 Dec local. Scanner: OpenVAS Default. Scan config: **Full and fast**, the same config used for Runs 1, 1b and 1c. Port list: all TCP plus the Nmap top 100 UDP. Alive test set to **Consider Hosts as Alive**, deliberately, so that a host declining to answer a ping could not be silently skipped and recorded as finished. Nine raw results; one survives the standard QoD 70 filter with Log-level suppressed.

### Why zero on the Kali host is a result, not a failure

A full TCP scan finishing in 55 seconds with no findings looks exactly like a broken scan. It was checked on the host itself:

```
$ ss -tlnp | grep -v 127.0.0.1
State  Recv-Q Send-Q  Local Address:Port   Peer Address:Port
LISTEN 0      200     [::1]:5432           [::]:*
LISTEN 0      100     [::1]:1883           [::]:*
```

Two listeners, both on IPv6 loopback — PostgreSQL and the MQTT broker `ospd-openvas` uses. Nothing bound to `0.0.0.0` or to `10.10.10.101`. The Greenbone web interface, the Nessus interface on 8834 and everything else on that machine listen on loopback only. From lab-net there is nothing to connect to, so there is nothing to find.

### The comparison that makes the point

The same host, six days apart, by two methods:

| | Nessus Run 6, 12 Dec | OpenVAS Run 7, 18 Dec |
|---|---|---|
| Method | Credentialed, over SSH | Non-credentialed, from the network |
| Findings on 10.10.10.101 | 65 | 0 |
| What it saw | Installed packages, local users, mounted devices, SSH, Apache, nginx, TLS, the Nessus listener on 8834 | Nothing |

Nessus read that inventory off the filesystem after logging in. None of it is reachable from the network. This is the credentialed-versus-network gap stated as plainly as the lab can state it, and it is a cleaner demonstration than the Metasploitable comparison, because here the two views disagree completely rather than by degree.

Two scanners with different plugin sets, so it is indicative rather than a controlled before-and-after. The controlled version would have been Run 8, which is not applicable — see [ADR-008](../../architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md).

### The finding

`ICMP Timestamp Reply Information Disclosure` on 10.10.10.102. CVE-1999-0524, CVSS 2.1, QoD 80%, OID `1.3.6.1.4.1.25623.1.0.103190`. The appliance answers ICMP type 13 with a type 14 reply, disclosing its clock.

Low severity and old, but it is the first genuine finding the lab has produced since the targets were retired on 10 December, and it sits on an asset with no vendor patch path. Tracked as **VT-012**, P4 under [POL-001](../../governance/POL-001_vulnerability-remediation-standard.md), due 16 June 2027.

### What this run does not cover

- No credentialed view of either host. [ADR-008](../../architecture/adr/ADR-008-do-not-weaken-the-scanner-host-to-scan-it.md) records why, and closes Run 8 as not applicable.
- No scan of pfSense. Its administration moved to an out-of-band management interface on 11 December ([ADR-007](../../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md)), which means a scan from lab-net now measures a blocked path rather than the firewall. Scanning it properly needs a vantage point on the management network, which is an open design question.
- No UDP beyond the Nmap top 100.

### The scanner was not working before this run

Every OpenVAS scan between 2 and 16 December returned three or four Log entries and finished in about ninety seconds. The cause was not the scanner: the database behind it had been dead, the disk was full, and the NVT feed was 26 days old. [ADR-009](../../architecture/adr/ADR-009-check-that-the-scanner-works-not-that-its-processes-exist.md) records the incident and the checks added because of it.

Run 7 is the first OpenVAS result since 27 November that can be trusted, and its ten-minute runtime against those ninety-second runs is part of why.

### Evidence

| What | File |
|---|---|
| Run 7 report, both hosts | [2026-12-18_Run7-OPENVAS-noncred-infrastructure-kali-qualys.pdf](openvas/2026-12-18_Run7-OPENVAS-noncred-infrastructure-kali-qualys.pdf) |
| Kali has no network listeners | [2026-12-18_run7-kali-no-network-listeners.png](openvas/2026-12-18_run7-kali-no-network-listeners.png) |

---

## Run 10, 20 December 2026 — the non-credentialed baseline for the Payments host

**Bottom line.** Credentialed scanning of 10.10.10.50 added exactly two findings, both kernel mitigations readable only over SSH. Everything the network exposed was identical in both modes. The programme now has one matched pair on one host with one configuration, which is the only clean measurement of the credentialed delta it ever produced.

This run closes the fourth measurement gap, recorded in [PRD.md](../../PRD.md) a few hours earlier and closed the same evening. The host was torn down after it.

### The run

| | |
|---|---|
| Task | `Run10-OPENVAS-noncred-ubuntu` |
| Target | `noncred-ubuntu` — a clone of `cred-ubuntu` with the SSH credential cleared and nothing else changed |
| Address | 10.10.10.50, All TCP and Nmap top 100 UDP |
| Scan config | Full and Fast |
| VT feed | `202612170559` |
| Started | Mon 21 Dec 2026 01:02:21 UTC |
| Ended | Mon 21 Dec 2026 01:20:00 UTC |
| Duration | 17m 39s total, 17m 02s host scan |
| Report | [2026-12-20_Run10-OPENVAS-noncred-ubuntu.pdf](openvas/2026-12-20_Run10-OPENVAS-noncred-ubuntu.pdf) |

The clone is the point. Changing the credential and nothing else makes authentication the only variable between Run 9 and Run 10.

### Proof the run was non-credentialed

Two independent checks, for the reason [Run 6](../credentialed/README.md) exists: a scan's name is not evidence of what it did.

| Check | Run 9 | Run 10 |
|---|---|---|
| `Host Authentications` section | `SSH Success, Port 22, User scansvc` | **Section absent entirely** |
| RETbleed, read from `/sys/devices/system/cpu/vulnerabilities/` | Present | **Absent** |
| Speculative Store Bypass, same source | Present | **Absent** |

The second and third are the stronger evidence. Both are local file reads with no network path, so their absence cannot be faked by a mislabelled report.

### The delta

| | Run 9, credentialed | Run 10, non-credentialed | Difference |
|---|---|---|---|
| Critical | 0 | 0 | — |
| High | 0 | 0 | — |
| Medium | 2 | 0 | **−2** |
| Low | 3 | 3 | — |
| Results before filtering | 108 | 14 | −94 |
| Host scan duration | 8m 03s | 17m 02s | +8m 59s |

The three lows are the same three in both reports: ICMP timestamp reply (CVSS 2.1), TCP timestamps (CVSS 2.6), and weak SSH MAC algorithms on 22/tcp (CVSS 2.6, `umac-64` and `umac-64-etm`). Identical findings, identical severities.

The entire credentialed difference on this host is two missing kernel mitigations: RETbleed (CVSS 6.5, CVE-2022-29900/29901) and Speculative Store Bypass (CVSS 5.5, CVE-2018-3639), both reported Vulnerable by the kernel's own sysfs interface.

### What the delta does and does not say

**It does not say credentialed scanning finds a little more.** Read it against the Windows host, where the first credentialed Nessus scan of a server that looked clean from outside returned 25 critical and 48 high missing updates. Two hosts in the same programme, two credentialed deltas: two mediums, and seventy-three critical-or-high.

The conclusion is not that the delta is large or small. **It is that the size of the delta is unknowable without measuring it.** An estate assessed only from outside has an unknown exposure, not a low one — and the Payments result shows that a hardened, current host genuinely can come back nearly flat, which is exactly why the flat result has to be earned by a scan rather than assumed.

**It does not settle the open question from Run 9.** No package-level findings appeared above the filter threshold in either run. A non-credentialed scan would not produce Ubuntu Security Notice results in any case, so Run 10 is silent on whether the Ubuntu local security checks fired in Run 9 and found nothing, or did not fire. The 103 filtered Run 9 results were never reviewed. That question stays open and now stays open permanently, because the host is gone.

### Runtime is not a signal of authentication

The non-credentialed scan took **more than twice as long** as the credentialed one: 17m 02s against 8m 03s, same host, same port list, same scan config, same feed.

This matters because runtime has been used as evidence twice in this repository, and only one of those uses survives.

- **Sound:** Run 7's ten-minute runtime against the ninety-second runs of 2–16 December. That distinguishes a scan that ran from a scan that did not, and the gap is an order of magnitude.
- **Not sound:** inferring authentication state from duration, which is how [Run 6](../credentialed/README.md) came to be doubted. Run 10 is the slower run and it is the one with no credentials. The relationship is inverted from the intuition.

The likely cause — and this is not verified, no instrumentation was run to confirm it — is that without a login the scanner has to establish service and version information by probing remotely across the full TCP range, where a credentialed scan reads much of the same information locally and moves on. **Treated as a hypothesis, not a finding.** The measurement is the finding; the explanation is a guess.

### Evidence

| What | File |
|---|---|
| Run 10 report, non-credentialed | [2026-12-20_Run10-OPENVAS-noncred-ubuntu.pdf](openvas/2026-12-20_Run10-OPENVAS-noncred-ubuntu.pdf) |
| Run 9 report, credentialed, same host | [2026-12-20_Run9-OPENVAS-cred-ubuntu.pdf](../credentialed/openvas/2026-12-20_Run9-OPENVAS-cred-ubuntu.pdf) |
