# Non-credentialed scans: Metasploitable 2 (10.10.10.100)

Scanners log in to nothing. They see only what the network exposes.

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
