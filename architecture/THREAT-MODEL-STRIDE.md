# Threat model (STRIDE)

Scope: the lab as built on 27 Nov 2026. STRIDE groups threats into six types: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.

## What needs protecting

| Asset | Why it matters |
|---|---|
| Lab network boundary | Keeps a deliberately weak server away from the internet |
| Scanner hosts (Kali, Qualys appliance) | A taken-over scanner can reach every target |
| Scan account `scansvc` | Full sudo on the target |
| Evidence and records (this repo) | The lab's claims rest on them |

## Threats

| Type | Threat | Example from this lab | Control | Status |
|---|---|---|---|---|
| Spoofing | Attacker poses as the target to capture logins | SSH and TLS keys made with the broken 2008 Debian generator could be looked up | Keys replaced (VT-009, VT-011) | Fixed, verified |
| Spoofing | Scan password captured in transit | Credentialed scans send the scansvc password over SSH | New host key; lab network only | Mitigated |
| Tampering | Attacker writes files to the web server | WebDAV allowed PUT uploads | Folder made read-only (VT-005) | Fixed, verified |
| Tampering | Evidence altered after the fact | Screenshots and reports could be edited | Dated files; git history; scanner exports kept as originals | Mitigated |
| Repudiation | No one can show who approved a risk | One person holds every role | Signed acceptances state the limitation | Accepted (R-07) |
| Information disclosure | Password file leaked | TFTP handed out `/etc/passwd` | TFTP disabled (VT-008) | Fixed, verified |
| Information disclosure | Server details exposed | `phpinfo` page, `/doc` listing | None yet | Open (issue #6) |
| Information disclosure | Lab details exposed in public repo | Addresses, Qualys login name | Private address range; no passwords published | Accepted (R-11) |
| Denial of service | DNS server crashed remotely | BIND CVE-2015-5477 (KEV) | BIND disabled (VT-007) | Fixed, verified |
| Denial of service | Lab host crashes mid-scan | Host fails above about 10 virtual CPUs | One scanner at a time | Mitigated (R-08) |
| Elevation of privilege | Root shell with no login | vsftpd backdoor, port 1524 shell, UnrealIRCd | Services disabled (VT-001) | Fixed, verified |
| Elevation of privilege | Remote commands with no login | DistCC, dRuby, Java RMI, r-services, Samba | Disabled or reconfigured (VT-002, VT-006) | Fixed, verified |
| Elevation of privilege | Remote code through the web | PHP-CGI CVE-2012-1823 (KEV) | Fix broke the training apps; rolled back | Accepted (RA-001 amendment 1) |
| Elevation of privilege | Scan account misused | `scansvc` has full sudo | Unique password; FTP blocked; lab network only | Mitigated (R-06) |
