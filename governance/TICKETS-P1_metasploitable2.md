# P1 Remediation Tickets: Metasploitable 2 (10.10.10.100)

Raised by: Vulnerability Manager (Lanre Oluokun) · Assigned to: System Administrator (Lanre Oluokun, lab dual role) · Raised 26 Nov 2026

**Ground rules for every ticket**
- Snapshot first (`pre-P1-fixes-2026-11-26`). Change record: CHG-001, all tickets below.
- Ubuntu 8.04 gets no more patches, so most fixes are **disable/remove**, not **patch**. The fix type is recorded on each ticket so MTTR is not read as patching speed.
- The sysadmin applies the fix and attaches before/after evidence. Only the vulnerability manager closes a ticket, and only after a re-scan shows it clear.
- New passwords are kept outside the repo. Never screenshot them.
- Deadlines: P1 = 7 days from first detection.

| Ticket | Issue | First seen | Due | Fix type |
|---|---|---|---|---|
| VT-001 | #2 Backdoors (vsftpd 2.3.4, Ingreslock 1524, UnrealIRCd 6667) | 24 Nov | 1 Dec | Disable |
| VT-002 | #3 r-services, DistCC, Java RMI, dRuby | 24 Nov | 1 Dec | Disable |
| VT-003 | #4 Default or weak logins | 24 Nov | 1 Dec | Reconfigure |
| VT-004 | #5 Ghostcat (Tomcat AJP, KEV) | 24 Nov | 1 Dec | Disable |
| VT-005 | #6 Web server misconfiguration (WebDAV PUT, TRACE) | 24 Nov | 1 Dec | Reconfigure |
| VT-006 | #8 Samba / SMB | 24 Nov | 1 Dec | Restrict |
| VT-007 | N1 ISC BIND (KEV CVE-2015-5477) | 25 Nov | 2 Dec | Disable |
| VT-008 | N4 NFS, RPC and TFTP exposure | 25 Nov | 2 Dec | Disable |
| VT-009 | #12 Weak Debian SSH host key (CVE-2008-0166) | 26 Nov | 3 Dec | Replace |
| VT-010 | #5 PHP-CGI (CVE-2012-1823, KEV) | 24 Nov | 1 Dec | Accepted (RA-001 amendment 1) |
| VT-011 | Weak Debian keys in the TLS certificates (SMTP 25, PostgreSQL 5432), CVE-2008-0166 | 26 Nov (Run 3) | 3 Dec | Replace |
| — | #1 End-of-life OS | 24 Nov | per POA&M-001 | Tracked under POA&M-001, not a ticket |

---

## VT-001: Backdoors
- **Problem:** vsftpd 2.3.4 on port 21 has a planted backdoor that opens a root shell. Port 1524 (Ingreslock) is a root shell with no login. Confirmed by OpenVAS, Qualys and Nessus. UnrealIRCd on 6667/6697 is the backdoored 3.2.8.1 build (likely; confirm against the Run 1 and Run 2 findings).
- **Fix:** The 26 Nov netstat shows ports 21 and 1524 served by `xinetd` (PID 4418), not inetd. Disable the `ftp` and `ingreslock` services in the xinetd/inetd config and restart xinetd. Stop UnrealIRCd and remove it from startup.
- **Evidence:** `netstat -tlnp` before/after. Ports 21, 1524, 6667 and 6697 closed.
- **Verify:** Re-scan. Bind Shell Backdoor and vsftpd backdoor findings gone.

## VT-002: Remote services with no login
- **Problem:** rsh, rlogin and rexec (512–514) trust any host. DistCC (3632) runs commands for anyone. Java RMI (1099, plus 39148, both `rmiregistry`) and dRuby (8787, `ruby`) allow remote code execution.
- **Fix:** Disable `exec`, `login` and `shell` (ports 512–514, also served by `xinetd` PID 4418) and restart xinetd. Stop distccd and remove it from startup. Find and stop the processes on 1099 and 8787 (`netstat -tlnp`).
- **Evidence:** `netstat -tlnp` before/after. Ports 512–514, 3632, 1099, 39148 and 8787 closed.
- **Verify:** Re-scan. rsh/rlogin/rexec, DistCC, RMI and dRuby findings gone.

## VT-003: Default or weak logins
- **Problem:** Anonymous FTP, blank MySQL root password, PostgreSQL default login, Tomcat manager `tomcat/tomcat` on 8180, VNC password `password` (exploited by Nessus).
- **Fix:** Turn anonymous FTP off. Set strong passwords for MySQL root and PostgreSQL. Change or remove the Tomcat manager user in `tomcat-users.xml`. Change the VNC password (`vncpasswd`).
- **Note:** The planned scan account (`scansvc`) is created separately, under its own ticket, when the credentialed scans start.
- **Evidence:** A failed login with each old default (screenshot). Never the new passwords.
- **Verify:** Re-scan. Default-credential and VNC password findings gone.

## VT-004: Ghostcat (Tomcat AJP)
- **Problem:** CVE-2020-1938, in CISA KEV, EPSS 0.99. The AJP connector on 8009 lets an attacker read files from the web app.
- **Fix:** Comment out the AJP connector in Tomcat's `server.xml` and restart Tomcat. Tomcat can't be upgraded on this OS.
- **Evidence:** Config line before/after. Port 8009 closed.
- **Verify:** Re-scan. Ghostcat finding gone.
- **Residual:** The other version-based web findings in #5 stay open under POA&M-001 (end-of-life OS).

## VT-005: Web server misconfiguration
- **Problem:** WebDAV lets anyone upload files with PUT (proved by OpenVAS). HTTP TRACE is on.
- **Fix:** Turn WebDAV off for `/dav` in the Apache config. Add `TraceEnable off`. Restart Apache.
- **Evidence:** A PUT attempt from Kali before (succeeds) and after (refused).
- **Verify:** Re-scan. PUT and TRACE findings gone.
- **Do not touch:** Mutillidae and DVWA. They stay, under RA-001.

## VT-006: Samba / SMB
- **Problem:** Samba 3.0.20 allows command execution (proved by OpenVAS), null sessions and unsigned SMB.
- **Fix:** Samba can't be upgraded. In `smb.conf`, limit access to Kali and the scanners (`hosts allow = 10.10.10.101 10.10.10.102 127.0.0.1`), turn off guest/null access, and require signing if the clients still connect. Restart Samba.
- **Evidence:** `smb.conf` lines before/after. A null session from Kali refused.
- **Verify:** Re-scan. Null session and signing findings gone. If the command-execution finding is still raised from a scanner address, record it as residual under POA&M-001.

## VT-007: ISC BIND DNS
- **Problem:** CVE-2015-5477, in CISA KEV, confirmed by Qualys. Plus DoS flaws. The lab doesn't need DNS from this host; pfSense provides DNS.
- **Fix:** Stop bind9 and remove it from startup.
- **Evidence:** `netstat -tlnup` before/after. Port 53 (TCP and UDP) closed.
- **Verify:** Re-scan. All BIND findings gone.

## VT-008: NFS, RPC and TFTP
- **Problem:** TFTP hands out `/etc/passwd` (Qualys confirmed). NFS exports the whole filesystem, world-readable (Nessus).
- **Fix:** Disable `tftp` in the xinetd/inetd config and restart xinetd. Empty `/etc/exports`, then stop the NFS server and portmap and remove them from startup.
- **Evidence:** `showmount -e 10.10.10.100` from Kali before/after. A TFTP get of `/etc/passwd` before/after.
- **Verify:** Re-scan. TFTP and NFS findings gone.

## VT-009: Weak Debian SSH host key
- **Problem:** The host key comes from the broken 2008 Debian generator. The private key can be looked up.
- **Fix:** Replace the host keys with keys generated on Kali. SSH stays on for the credentialed scans. The old algorithms stay under RA-002.
- **Evidence:** `ssh-keygen -lf` fingerprint before/after.
- **Verify:** Re-scan with Nessus. Debian weak-key finding gone.

---

## Closure record (filled by the vulnerability manager after re-scan)

| Ticket | Fixed (sysadmin) | Re-scan date | Result | Closed | Within deadline? |
|---|---|---|---|---|---|
| VT-001 | 26 Nov 2026 16:18 (disable: ingreslock commented, vsftpd `disable = yes`, unrealircd killed and `chmod -x`; startup entry not located) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-002 | 26 Nov 2026 16:46 (disable: r-services commented in inetd.conf; distccd, rmiregistry and ruby killed and `chmod -x`; distcc removed from startup) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-003 | 26 Nov 2026 17:35 (reconfigure: MySQL root, PostgreSQL, VNC and Tomcat manager passwords changed to lab-only passwords; anonymous FTP on 21 removed with vsftpd in VT-001; ProFTPD 2121 to be checked in re-scan. Tomcat password is a known Metasploitable password: acceptable in the lab, would fail a production review) |  27 Nov 2026 (Run 1b OpenVAS) | Reopened 27 Nov (OS accounts via FTP 2121 and SMB). Re-fixed 27 Nov 10:35: service, user, postgres Linux accounts locked; Samba `user` disabled; msfadmin blocked from FTP via /etc/ftpusers (default password kept for console/SSH, RA-001 amendment 2). Kali: FTP 530 for msfadmin and user, SMB NT_STATUS_ACCOUNT_DISABLED | 27 Nov 2026 (OpenVAS Run 1c) | Verified | 27 Nov 2026 | Y |
| VT-004 | 26 Nov 2026 17:43 (reconfigure: AJP connector bound to 127.0.0.1 in server.xml; Tomcat restarted; 8009 refused from Kali) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-005 | 26 Nov 2026 18:05 (reconfigure: /var/www/dav read-only, TraceEnable off; PUT 403, TRACE 405 from Kali) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-006 | 26 Nov 2026 18:49 (reconfigure: `username map script` commented out, removing the CVE-2007-2447 hook; `restrict anonymous = 2`; anonymous share listing now NT_STATUS_ACCESS_DENIED. SMB signing not enforced: residual P3) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-007 | 26 Nov 2026 18:52 (disable: bind9 stopped and removed from startup; 53 refused from Kali) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-008 | 26 Nov 2026 19:07 (disable: tftp commented in inetd.conf; nfs-kernel-server, nfs-common and portmap stopped and removed from startup; 111 and 2049 refused from Kali. TFTP (UDP) not tested directly: re-scan confirms) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |
| VT-010 | Not fixed: `chmod -x` php5 broke DVWA (500), rolled back. Accepted under RA-001 amendment 1, 26 Nov 2026. Rewrite-rule fix planned | | Accepted | | |
| VT-011 | 27 Nov 2026 11:11 (replace: new 2048-bit key and self-signed certificate made on Kali, installed as the shared snakeoil cert; Postfix and PostgreSQL restarted; both ports serve CN=metasplopitable, valid 27 Nov 2026 to 27 Nov 2027) |  27 Nov 2026 (Nessus Run 3c) | Verified | 27 Nov 2026 | Y |
| VT-009 | 26 Nov 2026 19:38 (replace: new 2048-bit RSA host key generated on Kali in PEM format, old keys moved to /root/oldkeys; weak DSA key removed with no replacement. Old SHA256 BQHm5…; new MD5 d9:5a:12:…:c4:c3) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |

**Lab note:** Closing these removes training targets. The snapshot `pre-P1-fixes-2026-11-26` restores the vulnerable state for future scanner tests.

## VT-011: Weak Debian keys in the TLS certificates (raised 27 Nov 2026)
- **Problem:** The re-scan (Run 3b) still reports "Debian OpenSSH/OpenSSL Package Random Number Generator Weakness (SSL check)", now on 2 ports. VT-009 replaced only the SSH host key. The TLS certificates were made with the same broken generator. This was flagged on 26 Nov as "a separate job" but no ticket was raised. Raised now; due date kept at 3 Dec from first detection.
- **Fix:** Generate a new key and self-signed certificate on Kali (PEM), copy to the host, point Postfix and PostgreSQL at them, restart both.
- **Verify:** Re-scan. The SSL-check weak-key finding gone.

## Re-scan confirmation log

| Ticket | Nessus Run 3b (26 Nov) | OpenVAS Run 1b (27 Nov) | Qualys Run 2c (27 Nov) |
|---|---|---|---|
| VT-001 | Bind shell gone | vsftpd, Ingreslock, UnrealIRCd gone | Remote shell (1524) gone |
| VT-002 | Ports gone | DistCC, dRuby, RMI, rexec gone | DistCC, rsh, rexec, rlogin gone |
| VT-003 | VNC password gone | Run 1b: service logins gone, OS-account logins found, reopened. Run 1c: FTP and SMB default logins gone | Tomcat manager default login, blank-password and anonymous FTP gone |
| VT-004 | Ghostcat gone | Ghostcat gone | AJP file inclusion gone |
| VT-005 | TRACE gone | TRACE, PUT gone | (not reported before) |
| VT-006 | Badlock gone | Samba remote shell gone | Null session, NetBIOS user and share lists gone |
| VT-007 | BIND gone | (not reported before) | BIND CVE-2015-5477 (KEV), CVE-2024-1975, EOL BIND gone |
| VT-008 | NFS gone | Nothing on UDP 69 | TFTP /etc/passwd theft, TFTP traversal, NFS exports gone |
| VT-009 | Debian SSH key gone | Weak host key algorithm gone | SSH public key too small gone |
| VT-011 | Run 3c: Debian weak-key SSL check gone | Run 1c: expired cert, weak signature, RSA under 2048 bits gone | Expired certificate gone; new cert raises 2 minor certificate findings (P3) |
