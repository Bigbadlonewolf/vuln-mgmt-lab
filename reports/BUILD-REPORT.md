# Vulnerability Management Program Lab — Build Report

Lanre Oluokun · last updated 27 Nov 2026

> Web version of the Word report in this folder. Images link to the [evidence](../evidence/) and [scan](../scans/) folders.

## Summary

I am building a home lab that runs a full vulnerability management program, end to end: find assets, scan them, rank the risk, fix, and prove the fix. It is a **lab, not production**. Every claim below links to dated evidence, and anything not yet done is marked planned.

The lab compares four tools (OpenVAS, Qualys, Tenable Nessus and Wazuh) and measures how much more a credentialed scan finds than a non-credentialed one.

| Area | Status (as of 27 Nov 2026) |
|----------|----------|
| Host and hypervisor (VirtualBox on Windows) | Done |
| Firewall (pfSense) | Done |
| Scanner host (Kali Linux) | Done: fully upgraded, on lab-net at 10.10.10.101 |
| OpenVAS | Ready again: SCAP rebuilt overnight, feed banner cleared |
| Wazuh manager | Planned |
| Qualys Community Edition account | Done |
| Qualys virtual scanner | Connected on lab-net (10.10.10.102); software up to date; Run 2 done and triaged |
| Target machines (4) | 1 of 4 on lab-net (Metasploitable 2, 10.10.10.100) |
| Scans and results | Run 1 done and triaged (OpenVAS, non-credentialed): 11 critical, 8 high, 31 medium, 4 low; Run 2 (Qualys) done and triaged: 307 detections, 17 issues, 9 P1; Run 2b full-TCP rerun done (308); Run 3 (Nessus, full TCP) done: 28 findings |

## Why this lab

Organisations in regulated industries (finance, healthcare, energy, government) scan thousands of machines and get back far more findings than any team can fix. The hard part is not running the scanner. It is deciding what to fix first, setting deadlines, proving the fix worked, and reporting the risk that is left.

In these industries the work also has to be provable. Scan results, priority decisions, fix deadlines, risk acceptances and re-scans become part of the audit evidence an organisation presents to regulators and auditors. That evidence shows **due diligence** (it looked for its risks) and **due care** (it acted on what it found). This lab produces that evidence trail.

This lab shows that whole loop on a small scale:

1.  **Discover** every machine on the network and keep an inventory.
2.  **Scan** with and without login credentials, using more than one tool.
3.  **Prioritise** findings by real-world exploitation (CISA KEV and EPSS), not only by CVSS score.
4.  **Fix** within a set deadline, or record a signed risk acceptance.
5.  **Re-scan** to prove the fix, and track time-to-fix (MTTR).
6.  **Report** the result to a business owner and to leadership.

The frameworks mapped here are NYDFS 23 NYCRR 500 and PCI DSS, as examples of regulations that expect this kind of evidence.

## Lab design

Eight VMs share one Windows laptop. pfSense sits between the internet and an internal lab network, so the deliberately vulnerable targets never touch the real network.

![Lab network: pfSense separates the scanners from the targets they scan](../architecture/lab-network-original.png)

Lab network: pfSense separates the scanners from the targets they scan

The eight VMs use about 33 GB of the host's 64 GB RAM. Metasploitable 2 must stay on the internal network only, never on NAT or bridged mode.

## Progress so far

Four VMs are running: pfSense, Kali (OpenVAS), Metasploitable 2 and the Qualys scanner. Run 1 is done and triaged. Run 2 (Qualys) is triaged, with a full-TCP rerun. Run 3 (Nessus) is done. All nine P1 tickets fixed, pending re-scan; VT-010 (PHP-CGI, KEV) accepted under RA-001 amendment 1; Run 3b re-scan verified 9 of 9; VT-011 (TLS cert keys) raised. OpenVAS Run 1b confirms all but VT-003, reopened (OS account passwords).

**21 Nov 2026: Kali scanner host**

1.  Imported the prebuilt image `kali-linux-2026.3-virtualbox-amd64` into a new VirtualBox VM (80 GB disk).
2.  Gave it 8 GB of RAM and 4 CPUs, because OpenVAS is memory-heavy.
3.  Set the OS type to Debian (64-bit), since Kali is built on Debian.
4.  Booted to the desktop.
5.  Changed the default `kali/kali` password before the VM joins the lab network.
6.  Ran `apt update` (77.7 MB fetched, no errors). `apt full-upgrade` was interrupted by a host restart and completed on 22 Nov.

Kali stays on NAT for now so it can download updates and OpenVAS. It moves onto the pfSense internal network after that.

**21 Nov 2026: Qualys Community Edition**

1.  Qualys refused a free email address, so the lab needed a mailbox on its own domain, `bigbadlonewolf.com`.
2.  Set up free forwarding with ImprovMX: `lanre.y.oluokun@bigbadlonewolf.com` now forwards to my main inbox.
3.  Signed up for Qualys Community Edition: 16 internal IPs, 1 virtual scanner, 1 custom scan profile.
4.  Logged in to Qualys Vulnerability Management and opened the Add New Virtual Scanner wizard.

**22 Nov 2026: Kali upgrade finished, OpenVAS install started**

1.  Ran `sudo dpkg --configure -a` to repair any half-installed packages after the restart. It reported nothing to fix.
2.  Re-ran `sudo apt full-upgrade -y`. Result: 0 to upgrade, 0 to install, 0 to remove, so Kali is fully up to date.
3.  Downloaded the Qualys scanner image `qVSA.x86_64-4.2.21-4.ova` (2.5 GB, the VMware/standard OVA).
4.  Started the OpenVAS install: `sudo apt install -y gvm`, then `sudo gvm-setup`.

`gvm-setup` finished in about 15 minutes. It synced the Greenbone community feeds (vulnerability tests, SCAP, CERT-Bund and data objects), confirmed the default OpenVAS scanner, and created the `admin` user. The admin password is stored outside the repo and redacted in the evidence screenshot.

`gvm-check-setup` passed: "It seems like your GVM-25.04.0 installation is OK." The gvmd and gsad services are active. One warning: the GVM password policy is empty (`/etc/gvm/pwpolicy.conf`). I have logged it as the lab's first risk-register item rather than ignoring it.

The web interface did not answer at first (Firefox: "Unable to connect" on port 9392). Running `sudo gvm-start` brought it up, and the OpenVAS Community Edition login page loaded at `127.0.0.1:9392`. Firefox marks it "Not Secure": the interface is served without TLS on localhost. That is acceptable while it stays bound to 127.0.0.1, and it goes in the risk register as a second item.

Logged in as `admin`. The dashboard loaded, with "Feed is currently syncing": OpenVAS is loading the downloaded vulnerability tests into its database, and scans stay blocked until that finishes.

Replaced the generated admin password with a new, unique one using `gvmd --user=admin --new-password`. The setup-time password no longer works.

**22 Nov 2026: Qualys virtual scanner**

1.  Imported `qVSA.x86_64-4.2.21-4.ova` into VirtualBox as `Lab_Qualys_Scanner` (8 GB RAM, 4 CPUs, set by Qualys). The image is the VMware vSphere vApp build, and it booted in VirtualBox without changes.
1.  Changed both network adapters from Bridged (home Wi-Fi) before first boot: Adapter 1 to NAT for cloud activation, Adapter 2 disabled. A bridged scanner would sit on the home network, outside the lab.
1.  Switched the graphics controller to VMSVGA to clear VirtualBox's settings warning.
1.  Booted to the Qualys Scanner Console and entered the 14-digit personalization code. Personalization and signature download started.

**23 Nov 2026: scanners resumed, first target created**

1.  Qualys showed `lab-qualys-scanner` as registered but offline: no LAN IP, no scanner engine, no signatures. The first personalization had not finished, and the console was asking to be personalized again.
1.  Re-entered the same code. This time the scanner reached `distribution.qg3.apps.qualys.com:443` and began downloading its software and signatures.
1.  OpenVAS restarted its feed import after the overnight shutdown (vulnerability tests reloading at 19%, then SCAP product data). Rule for the build: keep both scanner VMs running until their downloads finish.
1.  Downloaded and extracted Metasploitable 2, and created the `Metasploitable2` VM (Ubuntu 32-bit, 1 GB RAM, 1 CPU, existing `Metasploitable.vmdk`).
1.  Attached its only adapter to the internal network `lab-net`, the same network as pfSense's LAN adapter. It has no NAT or bridged adapter of its own, so its only way out is through pfSense. Whether pfSense lets it out is tested in the next step.

Metasploitable 2 booted and got `10.10.10.100/24` from pfSense's DHCP server on `lab-net` (`ifconfig eth0`). The lab network works.

**Finding (lab build): the vulnerable target can reach the internet.** From Metasploitable 2, `ping -c 3 10.10.10.1` (pfSense) and `ping -c 3 8.8.8.8` (internet) both got 3 of 3 replies. pfSense's default LAN rule allows all outbound traffic, so a machine built to be compromised had a direct path to the internet, and potentially to the home network on pfSense's WAN side. This is the lab's third risk-register item. Treatment: mitigate, with a pfSense block rule for 10.10.10.100, verified by repeating the ping.

**Fix verified.** On the pfSense console shell, ran `easyrule block lan 10.10.10.100`, which adds a block rule for that host on the LAN interface. Repeating `ping -c 3 8.8.8.8` from Metasploitable 2 then gave 3 sent, 0 received, 100% packet loss. Before and after sit in the same screenshot. A TCP check confirmed it: `nc -znv -w 3 1.1.1.1 443` returned "Connection timed out", so outbound HTTPS is blocked as well as ping. The finding is closed. Scanners on `lab-net` reach the target directly, without passing through pfSense, so scanning is unaffected.

Moved Kali onto the lab network without powering it off, so the OpenVAS import was not interrupted. In VirtualBox, switched Kali's Adapter 1 from NAT to the internal network `lab-net` while the VM was running, then renewed the address with `nmcli device disconnect eth0` and `nmcli device connect eth0`. Kali got `10.10.10.101/24` from pfSense, and `ping -c 3 10.10.10.100` reached Metasploitable 2 with 0% loss. Scanner and target are now on the same network. Kali still reaches the internet for feed updates, through pfSense.

**Run 1 started: OpenVAS, non-credentialed, against Metasploitable 2.** Created a target (`10.10.10.100`, All IANA assigned TCP, no credentials) and a task. The Kali window was too narrow to show the task's Start button, so I launched the scan with OpenVAS's Task Wizard instead ("Immediate scan of IP 10.10.10.100"). Start time: 23 Nov 2026, 20:28 ET.

**24 Nov 2026: overnight stability test passed, Run 1 restarted**

1.  Left pfSense, Kali and Metasploitable 2 running overnight: 4 vCPUs instead of the 10 that were allocated when the host crashed. The host stayed up all night, which supports CPU overcommit and heat as the cause of the three crashes.
1.  The OpenVAS SCAP rebuild finished overnight, and the feed banner cleared.
1.  Both OpenVAS tasks got started against 10.10.10.100. Two identical non-credentialed scans would have doubled the load and produced duplicate results, so I stopped "Immediate scan of IP 10.10.10.100" at 0% and kept `Run1-OPENVAS-noncred-MS2` as the single Run 1.

**Why Run 1 never started.** It sat at Queued. The ospd-openvas journal showed `pam_unix(sudo:account): account _gvm has expired` at 05:10 today, and the same error at 20:28 last night. So the first Run 1 attempt never scanned anything, even before the crash. OpenVAS runs its scanner through `sudo` as the `_gvm` service account, and `chage -l _gvm` showed "Account expires: Jan 02, 1970", a value Linux uses to disable an account deliberately.

Fix: `sudo chage -E -1 _gvm` (Account expires: never). Re-enabling a service account is a security change, so I checked that it still cannot be used to log in: `passwd -S _gvm` shows `L` (password locked), and its shell is `/usr/sbin/nologin`. This is the lab's fourth risk-register item: risk accepted, with the locked password and nologin shell as compensating controls.

**Run 1 result (24 Nov 2026).** With the account fixed, `Run1-OPENVAS-noncred-MS2` started at 05:26 ET (10:26 UTC) and finished with status Done. Highest severity: CVSS 10.0 (Critical).

| Severity | Findings |
|----------|----------|
| Critical | 11 |
| High | 8 |
| Medium | 31 |
| Low | 4 |
| Log (informational) | 76 |
| False positives marked | 0 |

That is 54 findings above Log level on one deliberately vulnerable host, seen without logging in. These numbers are the baseline: Run 2 (credentialed) is measured against them. Prioritising these findings by CISA KEV and EPSS, rather than by CVSS alone, is phase 4.

**24 Nov 2026: Run 1 triage**

**Bottom line.** 54 scanner results reduce to 14 fixable issues. Seven are P1, due 1 Dec 2026. Only 2 of the 77 CVEs are in CISA KEV, and ranking by EPSS alone would have put a TLS setting above a backdoor that answered as root.

I checked the report before triage. CSV and PDF agree on 54 results (11 Critical, 8 High, 31 Medium, 4 Low) after a QoD ≥ 70 filter; there were 507 before filtering. The 54 rows hold 51 unique checks: the vsftpd backdoor and FTP default-login checks each fire on two ports. Some 10.0 ratings are Greenbone's, not NVD's (the anonymous FTP check says it raised NVD's 0.0).

I looked up all 77 CVEs in CISA KEV and EPSS. Data as of 24 Nov 2026: KEV from CISA's official `cisagov/kev-data` repo; EPSS from a third-party mirror (`t0sche/cvss-bt`), because the workspace could not reach cisa.gov or first.org. EPSS percentiles were computed against 431,080 scores and are approximate. Spot-check on first.org is pending. Full list: Appendix A and the Excel workbook.

The two CVEs in KEV:

| CVE | Finding | Port | EPSS |
|--------------|------------------------------|------|--------|
| CVE-2012-1823 | PHP-CGI argument injection | 80 | 0.99998 |
| CVE-2020-1938 | Apache Tomcat AJP "Ghostcat" | 8009 | 0.99270 |

The highest EPSS score (0.99999) is POODLE on PostgreSQL, a configuration issue. Six of the 14 issues have no CVE at all, including the root backdoor on port 1524. So the priority rule cannot rest on KEV and EPSS alone.

I grouped the 54 results into 14 issues (one fix action, one owner each) and tiered them under this policy, aligned to CISA SSVC. The day counts are my policy choice, benchmarked on 26 Nov 2026: P1 at 7 days sits between CISA BOD 22-01 (two weeks for newer KEV entries, now replaced) and BOD 26-04 (as few as three days for the most dangerous vulnerabilities), and the 7/30/90/180 set is stricter than classic FedRAMP (High 30, Moderate 90, Low 180 days). Internet-facing assets or customer data move up one tier. Assumed asset profile (illustrative): an internal app server holding customer PII.

| Tier | SSVC outcome | Rule | Fix within |
|----------|----------|------------------------------------------|------------|
| P1 | Act | In CISA KEV, or the scan proved exploitation (shell, command run, login worked, file uploaded) | 7 days (BOD 22-01: 14; BOD 26-04: from 3) |
| P2 | Attend | Not proven, but CVSS ≥ 7.0 or EPSS ≥ 0.10 | 30 days (FedRAMP High: 30) |
| P3 | Track* | Configuration weakness: weak crypto, cleartext protocols, CVSS 4.0–6.9 | 90 days (FedRAMP Moderate: 90) |
| P4 | Track | Low impact, information leaks | 180 days (FedRAMP Low: 180) |
| Accepted | - | Formal risk acceptance with owner, condition and review date | 90-day review |

Result: 7 P1, 3 P2, 2 P3, 1 P4 and 1 accepted risk. Scan date 24 Nov 2026.

| # | Issue | Tier | Due | KEV | Max EPSS | Scan proved it |
|-----|------------------------------|---------|--------------|------|---------|-------------|
| 1 | End-of-life OS (Ubuntu 8.04) | P1 | 1 Dec 2026 (isolate; rebuild = POA&M) | - | no CVE | Yes |
| 2 | Backdoors (vsftpd 21/6200, Ingreslock 1524) | P1 | 1 Dec 2026 | N | 0.962 | Yes, root shell |
| 3 | Remote code execution, no login (DistCC, dRuby, Java RMI, rexec) | P1 | 1 Dec 2026 | N | 0.874 | Yes |
| 4 | Default or weak logins (PostgreSQL, VNC, FTP, anonymous FTP) | P1 | 1 Dec 2026 | N | 0.533 | Yes, logged in |
| 5 | Outdated web software (PHP-CGI, Ghostcat, TWiki, Apache, phpMyAdmin, jQuery) | P1 | 1 Dec 2026 | Y ×2 | 0.99998 | Yes |
| 6 | Web server misconfiguration (PUT/DELETE, TRACE, /doc, phpinfo, plain-HTTP logins) | P1 | 1 Dec 2026 | N | 0.370 | Yes, PUT upload worked |
| 7 | Deliberately vulnerable apps (Mutillidae, DVWA) | Accepted | Review 22 Feb 2027 | N | 0.031 | Yes |
| 8 | Samba usermap (445) | P1 | 1 Dec 2026 | N | 0.498 | Yes, ran a command |
| 9 | UnrealIRCd (6697) | P2 | 24 Dec 2026 | N | 0.013 | No, version check |
| 10 | Cleartext protocols (Telnet, FTP, VNC) | P3 | 22 Feb 2027 | - | no CVE | Config check |
| 11 | PostgreSQL TLS (9 results on 5432) | P2 | 24 Dec 2026 | N | 0.99999 | Config check |
| 12 | SSH crypto (KEX, ciphers, MACs, host key) | P3 | 22 Feb 2027 | - | no CVE | Config check |
| 13 | SMTP (STARTTLS injection, VRFY) | P2 | 24 Dec 2026 | N | 0.333 | Version/config check |
| 14 | Network information leaks (TCP/ICMP timestamps) | P4 | 23 May 2027 | N | 0.322 | Yes, low impact |

Two decisions. The end-of-life OS cannot be rebuilt in 7 days, so the host is isolated by 1 Dec 2026 as a compensating control and the rebuild becomes a POA&M item (ISSO). Mutillidae and DVWA stay on purpose as training targets: risk accepted, condition "lab network only, no internet route", review 22 Feb 2027 (Risk Manager). The live tracker, with due-date formulas and blank MTTR and deadline-compliance columns for the re-scan, is the Risk Tiers & Remediation Tracker sheet. Triage was automated with an AI assistant; tiers were reviewed and approved by me.

**25 Nov 2026: Qualys scanner activated, Run 2 done after three retries**

1.  Created the appliance in the Qualys portal and entered the personalization code on the scanner console. The scanner reached `qualysguard.qg3.apps.qualys.com` and began downloading its software and signatures (VULNSIGS 2.6.752). Left it running unattended.

![Scanner console: personalization and update in progress (code blurred)](../evidence/2026-11-25_qualys-personalization-in-progress-REDACTED.png)


2.  **Finding.** The console reported LAN IP 192.168.1.209. That is neither lab-net (10.10.10.x) nor VirtualBox NAT (10.0.2.x). Adapter 1 was bridged to the host's USB Wi-Fi adapter, which put the scanner on the home network. It could reach Qualys but not Metasploitable.

![Scanner console: LAN IP 192.168.1.209, on the home network](../evidence/2026-11-25_qualys-console-lan-ip-192.168.1.209.png)

![VirtualBox: Adapter 1 bridged to the USB Wi-Fi adapter](../evidence/2026-11-25_qualys-adapter1-bridged-wifi.png)


3.  **Fix.** Shut the VM down and set Adapter 1 to Internal Network `lab-net`. Confirmed from pfSense (Status > DHCP Leases, reached from Kali at https://10.10.10.1) that the scanner got a lab-net lease. The portal then showed LAN IP 10.10.10.102, engine 15.5.7-1 and signatures 2.6.752-3, connected, 0 heartbeats missed, 381 scan capacity units. An orange warning flagged newer signatures as available.

![Qualys Appliances: connected, LAN IP 10.10.10.102 (code blurred)](../evidence/2026-11-25_qualys-appliance-connected-lab-net.png)

![Qualys Appliances: engine 15.5.7-1, signatures 2.6.752-3, update warning (code blurred)](../evidence/2026-11-25_qualys-appliance-ready-engine-signatures.png)

![Appliance preview: connected, 100% capacity available (code blurred)](../evidence/2026-11-25_qualys-appliance-preview-connected-REDACTED.png)


4.  Added 10.10.10.100 to the subscription. Community Edition allows 19 IPs, enough for the planned lab.

![Add IPs to Subscription: 19 IPs purchased, 0 in use](../evidence/2026-11-25_qualys-add-ips-19-purchased.png)


5.  Launched `Run2-QUALYS-noncred-MS2` at 16:55 ET: Qualys Recommended Option Profile (default), appliance `lab-qualys-scanner`, target 10.10.10.100.

![Run 2 launch form: lab appliance selected, target 10.10.10.100](../evidence/2026-11-25_qualys-run2-launch-form.png)


6.  **Run 2 failed.** Status Error at 16:58, 0 IPs scanned, segment start N/A. The Failed Slice Host tab was empty, and the scan list shows "1 Scan error: lab-qualys-scanner", 0 hosts alive, 0 appliances used. The job never reached the target. Cause under investigation; first suspect is the scanner still installing newer software and signatures.

![Run 2 scan status: Error, 0 IPs scanned](../evidence/2026-11-25_qualys-run2-status-error.png)

![Run 2 preview: scan error on lab-qualys-scanner, 0 hosts alive](../evidence/2026-11-25_qualys-run2-scan-error-preview.png)


7.  **Diagnosis.** Neither the scan status page nor View Summary gave the error text. The appliance page did: newer signatures were available, and the summary asked for the vulnerability signatures and scanner software to be updated. Last Update had not moved since 16:44, so the scanner was not pulling the update by itself.

![Appliance at 17:27: update still pending, Last Update unchanged (code blurred)](../evidence/2026-11-25_qualys-appliance-update-still-pending-REDACTED.png)


8.  **Fix.** Shut the scanner down, confirmed 4 vCPUs and 8 GB RAM (the Qualys minimum), and restarted it. Kali was shut down during the Qualys work to keep total vCPUs at about 6, well under the 10 that crashed the host on 23 Nov. The console came back on lab-net at 10.10.10.102. At 17:42 the portal reported "The appliance is online and its software versions are up to date."

![Scanner VM: 4 CPUs, 100% cap](../evidence/2026-11-25_qualys-vm-4-cpus.png)

![Console after restart: lab-qualys-scanner on 10.10.10.102](../evidence/2026-11-25_qualys-console-after-restart.png)

![17:42: online, software versions up to date (ID blurred)](../evidence/2026-11-25_qualys-appliance-up-to-date-REDACTED.png)


9.  **Relaunch.** Qualys's Relaunch reset Scanner Appliance to "Default", which points the scan at Qualys's external scanners that cannot reach the lab. I re-selected `lab-qualys-scanner` and launched `Run2-QUALYS-noncred-MS2 - retry1` at 17:54 ET. Status: Queued. Result to follow.

![Relaunch form: Scanner Appliance reset to Default](../evidence/2026-11-25_qualys-relaunch-appliance-default.png)

![Run 2 retry1 queued at 17:54](../evidence/2026-11-25_qualys-run2-retry1-queued.png)


10. **Retry1 found no host.** It finished but flagged "No Host Alive". Metasploitable's network card showed only 6 packets received, so the target had most likely been off during the scan. Confirmed Metasploitable at 10.10.10.100 with `ifconfig eth0`. Retry2 also ended in Error.

11. **Retry3 succeeded.** `Runs2-QUALYS-noncred-MS2-retry3` ran 19:04 to 20:02 ET (57 min 42 s) on `lab-qualys-scanner`: 1 host alive, 307 aggregate vulnerabilities. This count is not comparable with OpenVAS's 54 yet: Qualys's total includes information-gathered and potential findings, and OpenVAS's 54 is after a QoD ≥ 70 filter. Triage will normalise both before any comparison.

![Run 2 retry3: finished, 1 host alive, 307 aggregate vulnerabilities](../evidence/2026-11-25_qualys-run2-retry3-finished-307.png)


Lessons: before a scanner's first job, check its LAN IP and that the appliance page says its software is up to date. After any Relaunch, re-check the scanner appliance. For the OpenVAS vs Qualys comparison, check both profiles' port lists first: a difference in findings may be port coverage, not detection.

**26 Nov 2026: Run 2 triage and OpenVAS vs Qualys**

**Bottom line.** Qualys's 307 detections reduce to 17 issues. Four are new to the lab, and two of those are P1: an ISC BIND DNS flaw on port 53 that is in CISA KEV and that Qualys confirmed, and TFTP handing over `/etc/passwd`. OpenVAS missed both. Qualys's default profile in turn missed things OpenVAS proved. A full-port rerun (Run 2b, below) settled why: DistCC was a port-coverage gap, while Java RMI and dRuby are detection gaps. Neither scanner alone gives the full picture.

**Report check.** The export (`VM_vulns_ndepe3lu_20261125.csv`, 25 Nov 20:12 ET) holds 489 rows, one per CVE per finding, for 307 detections on 266 Qualys QIDs, all on 10.10.10.100. 234 of the 307 (76%) are Potential: Qualys inferred them from version banners and did not verify them. 73 are Confirmed. Information-gathered QIDs are not in the export. The "Vuln Patchable" column reads No on every row, so it is not usable here (likely a Community Edition limit).

**KEV and EPSS.** 383 unique CVEs, checked against CISA KEV (data to 25 Nov 2026) and the EPSS mirror (24 Nov 2026). Seven are in KEV, on six detections. Only two of those six are Confirmed: Tomcat Ghostcat (CVE-2020-1938, found by both scanners) and ISC BIND (CVE-2015-5477, new). The other KEV hits, including two 2026 PHP CVEs, are Potential: version matches that still need proof.

**Grouping and tiers.** Same rule as Run 1: one issue per fix action, and each issue takes the tier of the worst evidence from either scanner. Qualys's findings map onto 13 of the 14 Run 1 issues; it did not flag the deliberately vulnerable apps (#7). Four issues are new (N1 to N4). Result: 9 P1, 6 P2, 1 P3 and 1 P4, plus #7 still accepted.

| # | Issue | Tier | Found (conf/pot) | KEV | Max EPSS | Why |
|-----|------------------------|-------|----------|-----|--------|---------------------------------|
| 1 | End-of-life OS (Ubuntu 8.04) | P1 | 1 (0/1) | N | 0 | Run 1 tier kept: EOL; isolate by 1 Dec, rebuild = POA&M |
| 2 | Backdoors (vsftpd, Ingreslock) | P1 | 2 (1/1) | N | 0.961 | Qualys confirmed Remote Shell on 1524 |
| 3 | Remote code execution / r-services, no login | P1 | 3 (3/0) | N | 0.119 | Qualys confirmed rsh/rlogin/rexec open, no login |
| 4 | Default or weak logins | P1 | 3 (3/0) | N | 0.789 | Qualys confirmed anonymous FTP, blank password, Tomcat manager default credentials (8180) |
| 5 | Outdated web software (Apache, PHP, Tomcat, phpMyAdmin, TWiki) | P1 | 92 (3/89) | Y | 0.999 | KEV: CVE-2020-1938 Ghostcat confirmed; 5 more KEV CVEs potential |
| 6 | Web server misconfiguration | P1 | 10 (9/1) | N | 0.821 | Run 1 tier kept (OpenVAS proved PUT upload); Qualys alone: config only |
| 8 | Samba / SMB / NetBIOS | P1 | 26 (10/16) | N | 0.785 | Run 1 tier kept (OpenVAS ran a command); Qualys confirmed null session |
| 9 | UnrealIRCd | P2 | 1 (1/0) | N | 0 | Run 1 tier kept; Qualys saw only "IRC server present" |
| 10 | Cleartext protocols (Telnet, FTP, VNC) | P3 | 3 (2/1) | N | 0 | Configuration weakness |
| 11 | PostgreSQL TLS (5432) | P2 | 14 (12/2) | N | 0.999 | EPSS 0.99999 (POODLE), not exploited |
| 12 | SSH crypto / OpenSSH | P2 | 37 (3/34) | N | 0.935 | RAISED from P3: Qualys potential OpenSSH CVEs, CVSS 9.8, EPSS 0.935 |
| 13 | SMTP TLS (25) | P2 | 17 (16/1) | N | 0.999 | EPSS high, not exploited |
| 14 | Network information leaks | P4 | 2 (0/2) | N | 0.802 | Policy says P2 (EPSS >= 0.10); held at P4 as info-disclosure only - policy needs this exception written in |
| N1 | ISC BIND DNS server (53) | P1 | 63 (4/59) | Y | 0.999 | NEW. KEV: CVE-2015-5477 confirmed on 53 |
| N2 | MySQL 5.0 (3306) | P2 | 14 (0/14) | N | 0.916 | NEW. Potential only; CVSS 7.5, EPSS 0.916; MySQL 5.0 end-of-life |
| N3 | ProFTPD (2121) | P2 | 11 (0/11) | N | 0.913 | NEW. Potential only; CVSS 10.0 |
| N4 | NFS, RPC and TFTP exposure | P1 | 8 (6/2) | N | 0.263 | NEW. Qualys confirmed TFTP /etc/passwd theft and NFS exports list |

**Two corrections to Run 1 the data forced.** First, SSH (#12) rises from P3 to P2: Qualys reports OpenSSH CVEs with CVSS 9.8 and EPSS 0.935, unproven. Second, the tier policy and #14 disagree. The rule puts EPSS ≥ 0.10 at P2, but #14 (TCP and ICMP timestamps, EPSS 0.80) sits at P4 because it only leaks information. The policy needs that exception written in, or #14 moves to P2. I have kept it at P4 and flagged it.

**Scanner comparison.**

| Area | OpenVAS Run 1 | Qualys Run 2 |
|--------------|------------------------------|----------------------------------------|
| Findings | 54 (after QoD ≥ 70; 507 before) | 307 detections on 266 QIDs: 73 Confirmed, 234 Potential |
| Like-for-like | 54 | 73 Confirmed |
| Unique CVEs | 77 | 383 |
| CVEs in KEV | 2 | 7, on 6 detections; 2 Confirmed |
| Only this scanner found | dRuby 8787, Java RMI 1099, PostgreSQL default login, VNC password login, PUT upload, vsftpd shell and PHP-CGI exploited (DistCC 3632 also, until Run 2b) | ISC BIND on 53 (KEV), TFTP /etc/passwd theft, Tomcat manager default login on 8180, NFS exports, NetBIOS null session, ProFTPD 2121, MySQL 5.0 end-of-life |
| Run time | about 45 min (All IANA TCP ports) | 57 min 42 s (default profile, 2,800 standard TCP ports); Run 2b 1 h 33 min (all 65,535 TCP ports) |
| Nessus Run 3 (26 Nov) | 28 findings + 72 informational; all TCP ports, 1 h 16 min | Unique: Debian weak SSH/SSL keys. Missed DistCC, r-services, anonymous FTP, default logins, BIND KEV CVE |

**Run 2b: Qualys with all TCP ports.** The default profile scans 2,800 standard TCP ports, with ICMP host discovery off. I created a `Lab-FullTCP` profile (TCP Full, ICMP On) and reran as `Run2b-QUALYS-noncred-fullTCP-MS2` on 26 Nov, 10:48 to 12:21 ET (1 h 33 min). Result: 308 findings against 307, with the same 74 Confirmed and 234 Potential split.

What changed: Qualys now confirmed DistCC remote command execution on 3632 (CVE-2004-2687, severity 5), plus a TLS "factoring" weakness on SMTP. "IRC Server Present" on 6697 dropped out. So DistCC was a port gap: 3632 is not in the standard list.

Java RMI and dRuby are different. Qualys's open-port list shows 1099 and 8787 open, but it labels the service on both "unknown" and raised no finding. Qualys saw the door and could not tell what was behind it. That is a detection gap, not a coverage gap, and no port setting fixes it. Issue #3 stays P1, now with confirmation from both scanners on DistCC.

Lesson: run every scanner at full TCP coverage before comparing them, and read the open-port list, not just the findings. This export also included 91 information-gathered items that the earlier one left out.

![Lab-FullTCP profile: Scanned TCP Ports Full](../evidence/2026-11-26_qualys-profile-lab-fulltcp.png)

![Run 2b launch: Lab-FullTCP profile on lab-qualys-scanner](../evidence/2026-11-26_qualys-run2b-launch-form.png)

![Run 2b finished: 1 host, 308 findings, 1 h 33 min](../evidence/2026-11-26_qualys-run2b-finished-308.png)


**26 Nov 2026: Tenable Nessus Essentials installed, Run 3 running**

**Bottom line.** Nessus Essentials 10.12.7 is installed on Kali and verified against Tenable's published checksums. Run 3 is set up the same way as the fair Qualys rerun: non-credentialed, all 65,535 TCP ports. It launched at 12:47 ET. That makes Nessus the first scanner configured for full coverage from its first run.

Before installing, I checked the Qualys default profile. It scans "Standard Scan" TCP ports (about 2,800) with ICMP host discovery off. That finding led to the `Lab-FullTCP` profile and Run 2b (above).

![Qualys default profile: Standard Scan TCP and UDP ports](../evidence/2026-11-26_qualys-default-profile-standard-ports.png)

![Lab-FullTCP profile: ICMP host discovery On](../evidence/2026-11-26_qualys-profile-lab-fulltcp-icmp-on.png)

1.  Downloaded the Nessus 10.12.7 package (`Nessus-10_12_7-ubuntu1604_amd64.deb`) in Kali. MD5 `074d0d3b23fcdc0211545528b34b0d96` and SHA-256 `c5205f101905568e0babdf388a127e46adf4edc9a9d5d05fd22a94ed9f6cd196` both match Tenable's Checksum page. MD5 alone only proves the file is not corrupted; the SHA-256 match is the integrity check.

![Tenable Checksum page: MD5 and SHA-256 match the download](../evidence/2026-11-26_nessus-10.12.7-checksum-verified.png)

2.  Installed with `sudo dpkg -i` and started it with `sudo systemctl start nessusd.service`. The installer's FIPS self-tests passed. This is the Ubuntu build; Tenable's Debian build is the closer match for Kali, but this one installed cleanly.

![dpkg output: INSTALL PASSED](../evidence/2026-11-26_nessus-install-passed.png)

3.  Opened `https://127.0.0.1:8834` in Kali and ran the setup wizard. Chose **Register for Nessus Essentials**: free, no expiry, up to 16 IPs. The Professional and Expert trials expire, and the wizard had pre-selected the Education edition, which does not apply here. Registered with the `bigbadlonewolf.com` address that forwards through ImprovMX.

![First start: initializing and upgrading databases](../evidence/2026-11-26_nessus-initializing.png)

![Setup wizard: Register for Nessus Essentials selected](../evidence/2026-11-26_nessus-register-essentials.png)

4.  Created a named Nessus admin account (not `admin`) and let the plugins download and compile.

![Setup wizard: create the Nessus administrator account](../evidence/2026-11-26_nessus-create-admin-account.png)

![Plugins downloading](../evidence/2026-11-26_nessus-plugins-downloading.png)

![Nessus Essentials ready: My Scans empty](../evidence/2026-11-26_nessus-ready.png)

5.  Created `Run3-NESSUS-noncred-fullTCP-MS2` from the **Basic Network Scan** template. Target 10.10.10.100. Discovery set to **Custom** and Port Scan Range to **1-65535**. No credentials. The local port enumerators (SSH, WMI, SNMP) stay ticked but need credentials, so this run falls back to network port scanning.

![Run 3 settings: name, description, target](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-general.png)

![Run 3 discovery: Scan Type Custom](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-discovery-custom.png)

![Run 3 port scanning: range 1-65535](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-port-range.png)

6.  Launched at 12:47 ET. Result to follow. The Qualys scanner VM was shut down for this run to keep the host under its vCPU limit.

![Run 3 running, launched 12:47](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-running.png)

**26 Nov 2026: second target prepared.** Downloaded Ubuntu Server 26.04.1 LTS (`ubuntu-26.04.1-live-server-amd64.iso`) for the patched baseline target. `Get-FileHash` gives `CC8A95CDE20F6CED61A322420DE00F10CC3C90CED545DAA46CB9C1A117F1D927`, matching Ubuntu's published SHA-256. A first check returned False because it ran on an unfinished download. The VM is built after Run 3 finishes, to stay under the host's vCPU limit. The Windows Server evaluation ISO (`SERVER_EVAL_x64FRE_en-us.iso`) is also downloaded. Its SHA-256 is `3E4FA6D8507B554856FC9CA6079CC402DF11A8B79344871669F0251535255325`. Microsoft's evaluation page shows no published hash to check against, so this is a recorded hash, not a verified one: it fixes exactly which file the lab used.

![Ubuntu's published SHA-256 for 26.04.1 Server](../evidence/2026-11-26_ubuntu-26.04.1-published-sha256.png)

![Get-FileHash on the downloaded ISO: matches](../evidence/2026-11-26_ubuntu-26.04.1-server-sha256-verified.png)

![Windows Server evaluation ISO: SHA-256 recorded](../evidence/2026-11-26_windows-server-eval-sha256.png)

**26 Nov 2026: target VMs created, not yet started.** Both stay powered off until Run 3 finishes, to keep the host under its vCPU limit.

| VM | RAM | vCPU | Disk | ISO | Network |
|--------------------|-------|--------|--------|------------------------------|-----------|
| Ubuntu-Target | 2 GB | 1 | 25 GB | ubuntu-26.04.1-live-server-amd64.iso | lab-net |
| WinServer_Target | 4 GB | 2 | 50 GB | SERVER_EVAL_x64FRE_en-us.iso | lab-net |

Both use manual installs, not VirtualBox's unattended install, so I set the accounts and edition myself. VirtualBox labels the guests "Ubuntu 25.04" and "Windows Server 2022" because it has no newer entries. The installers will confirm the real versions. With Qualys off, all running VMs total about 7 vCPUs, under the 10 that crashed the host.

![Ubuntu-Target VM settings](../evidence/2026-11-26_ubuntu-target-vm-settings.png)

![WinServer_Target VM settings](../evidence/2026-11-26_winserver-target-vm-settings.png)

Run 3 was still running at 13:24 ET: start time 12:47 confirmed, host progress 0%, 26 informational items so far. Nessus Essentials does not export PDF or HTML (an Essentials Plus feature), so Run 3 will be exported as CSV and `.nessus`.

![Run 3 in progress: start 12:47, still port scanning](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-in-progress.png)

**26 Nov 2026: Run 1 governance documents drafted.** Two decisions from the Run 1 triage are now written up as files for `/governance`:

- **RA-001, risk acceptance (issue #7).** The deliberately vulnerable apps stay as training targets. Accepted for 90 days, review 22 Feb 2027, on four conditions: internal network only, pfSense egress block, no real data, never exposed. Void if any condition fails. It states openly that owner and approver are the same person in a one-person lab, so it is not read as showing segregation of duties.
- **POA&M-001 (issue #1, end-of-life OS).** The P1 deadline of 1 Dec 2026 cannot be met by a rebuild, so it is met by containment instead (milestone M1, achieved early on 23 Nov). Decide by 15 Dec, retire or replace by 31 Dec 2026, re-scan by 7 Jan 2027. The fix is replacement, not patching, because upgrading Metasploitable would destroy it as a target.

Both map to NIST CSF 2.0 ID.RA-06 and NIST SP 800-53 (RA-7 and SC-7; CA-5, SI-2 and SA-22). RA-001 is unsigned until reviewed.

**26 Nov 2026: Run 3 results (NC-Nessus-MS2)**

**Bottom line.** Nessus reported far less than Qualys: 28 real findings (7 Critical, 4 High, 12 Medium, 5 Low) and 72 informational items. Most of its findings are well evidenced. But it missed several things the other two scanners proved, including DistCC, the r-services, anonymous FTP and the BIND flaw that is in CISA KEV. It found one serious issue the others did not report: SSH and SSL keys generated by the broken 2008 Debian random number generator, which lets an attacker work out the private keys.

Run 3 ran 12:47 to 14:03 ET (about 1 h 16 min), all TCP ports, no credentials. "Auth: Fail" in the host details is expected: with no credentials, Nessus's local checks had nothing to log in with. Nessus Essentials blocks every export ("Exports are not available in Essentials"), so the results are recorded from the web interface with grouping disabled, plus plugin detail pages for the exploited findings.

| Severity | Nessus finding | Lab issue | Others |
|---------|----------------------------------------------|-------|------------------------|
| Critical | Debian OpenSSH/OpenSSL weak keys (SSH and SSL), EPSS 0.71 | #12 | Not reported by OpenVAS or Qualys (likely) |
| Critical | Ubuntu 8.04 end of life | #1 | All three |
| Critical | VNC password "password" (exploited by Nessus) | #4 | OpenVAS proved; Qualys Potential only |
| Critical | Tomcat AJP Ghostcat (KEV), EPSS 0.99 | #5 | All three |
| Critical | Bind shell backdoor (port 1524) | #2 | All three |
| Critical | SSL version 2 and 3 | #11, #13 | All three |
| High | ISC BIND service downgrade / reflected DoS | N1 | Qualys |
| High | SWEET32 (64-bit block ciphers) | #11, #13 | Qualys |
| High | Samba Badlock | #8 | Qualys (Samba group) |
| High | NFS shares world-readable | N4 | Qualys |
| Medium | 12 items: TLS 1.0, RC4, four certificate issues, two BIND DoS, HTTP TRACE, SMB signing, SSH weak algorithms, ICMP timestamp | #6, #8, #11–14, N1 | Mostly all three |
| Low | 5 items: SSH CBC, weak key exchange and MACs, POODLE, X server | #10, #12, #13 | Mostly all three |

**Why Nessus reports less.** Nessus runs "Backported Security Patch Detection" checks (seen for FTP, PHP, SSH and the web server). Where a vendor may have back-ported fixes, it does not raise a finding from a version number alone. That removes most of the version guesses that made up 234 of Qualys's 307 results. The cost is missed findings: no Apache, PHP, TWiki or MySQL version issues at all.

**Missed by Nessus, proved by others:** DistCC (3632), rsh/rexec/rlogin, anonymous FTP, PostgreSQL and Tomcat-manager default logins, the vsftpd backdoor, the PHP-CGI exploit, TFTP `/etc/passwd`, and ISC BIND CVE-2015-5477 (in CISA KEV, confirmed by Qualys). Nessus identified the RMI registry on 1099 by name, which Qualys could not, but raised no vulnerability on it. Some misses may come from the Basic Network Scan template's defaults rather than missing checks (guessing); a rerun with the Advanced Scan template would test that.

**Issue #12 split (26 Nov).** SSH must stay on because the credentialed scans log in over it. The weak Debian host key is fixed by replacing the keys with ones made on Kali (fix type: replace). The legacy algorithms stay so the scanners can connect, and are accepted under RA-002 (review 24 Feb 2027). RA-002 requires the key replacement before the first credentialed scan.

**Tier change for approval.** The host-key part of issue #12 rises to P1. A host key that matches the known-weak Debian key set means the private key can be derived, which counts as proven exploitability under the policy. It was P2 after Run 2.

![Nessus Essentials: exports blocked](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-results-export-blocked.png)

![Run 3 findings, ungrouped: Critical and High](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-ungrouped-1.png)

![Run 3 findings, ungrouped: Medium and Low](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-ungrouped-2.png)

![Plugin 61708: VNC password, exploited by Nessus](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-plugin61708-vnc-password-exploited.png)

![Plugin 201352: Ubuntu 8.04 end of life](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-plugin201352-eol-os.png)

**26 Nov 2026: P1 remediation tickets raised (VT-001 to VT-009)**

**Bottom line.** The nine P1 issues are now tickets, handed from the vulnerability manager to the system administrator. In production these are two people: the sysadmin changes the server, the vulnerability manager verifies by re-scan and closes the ticket. In this lab one person holds both roles, so the handoff is made explicit on paper. The source file is `TICKETS-P1_metasploitable2.md`.

| Step | Role in production |
|------|----------------------------|
| Scan, triage, tier, deadline, raise ticket | Vulnerability manager |
| Change request, snapshot, fix, before/after evidence | System administrator |
| Re-scan, close or reopen, MTTR and deadline compliance | Vulnerability manager |
| Approve a risk acceptance | Risk or business owner |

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
| — | #1 End-of-life OS | 24 Nov | per POA&M-001 | Tracked under POA&M-001, not a ticket |


**VT-001: Backdoors**

- **Problem:** vsftpd 2.3.4 on port 21 has a planted backdoor that opens a root shell. Port 1524 (Ingreslock) is a root shell with no login. Confirmed by OpenVAS, Qualys and Nessus. UnrealIRCd on 6667/6697 is the backdoored 3.2.8.1 build (likely; confirm against the Run 1 and Run 2 findings).
- **Fix:** The 26 Nov netstat shows ports 21 and 1524 served by `xinetd` (PID 4418), not inetd. Disable the `ftp` and `ingreslock` services in the xinetd/inetd config and restart xinetd. Stop UnrealIRCd and remove it from startup.
- **Evidence:** `netstat -tlnp` before/after. Ports 21, 1524, 6667 and 6697 closed.
- **Verify:** Re-scan. Bind Shell Backdoor and vsftpd backdoor findings gone.

**VT-002: Remote services with no login**

- **Problem:** rsh, rlogin and rexec (512–514) trust any host. DistCC (3632) runs commands for anyone. Java RMI (1099, plus 39148, both `rmiregistry`) and dRuby (8787, `ruby`) allow remote code execution.
- **Fix:** Disable `exec`, `login` and `shell` (ports 512–514, also served by `xinetd` PID 4418) and restart xinetd. Stop distccd and remove it from startup. Find and stop the processes on 1099 and 8787 (`netstat -tlnp`).
- **Evidence:** `netstat -tlnp` before/after. Ports 512–514, 3632, 1099, 39148 and 8787 closed.
- **Verify:** Re-scan. rsh/rlogin/rexec, DistCC, RMI and dRuby findings gone.

**VT-003: Default or weak logins**

- **Problem:** Anonymous FTP, blank MySQL root password, PostgreSQL default login, Tomcat manager `tomcat/tomcat` on 8180, VNC password `password` (exploited by Nessus).
- **Fix:** Turn anonymous FTP off. Set strong passwords for MySQL root and PostgreSQL. Change or remove the Tomcat manager user in `tomcat-users.xml`. Change the VNC password (`vncpasswd`).
- **Note:** The planned scan account (`scansvc`) is created separately, under its own ticket, when the credentialed scans start.
- **Evidence:** A failed login with each old default (screenshot). Never the new passwords.
- **Verify:** Re-scan. Default-credential and VNC password findings gone.

**VT-004: Ghostcat (Tomcat AJP)**

- **Problem:** CVE-2020-1938, in CISA KEV, EPSS 0.99. The AJP connector on 8009 lets an attacker read files from the web app.
- **Fix:** Comment out the AJP connector in Tomcat's `server.xml` and restart Tomcat. Tomcat can't be upgraded on this OS.
- **Evidence:** Config line before/after. Port 8009 closed.
- **Verify:** Re-scan. Ghostcat finding gone.
- **Residual:** The other version-based web findings in #5 stay open under POA&M-001 (end-of-life OS).

**VT-005: Web server misconfiguration**

- **Problem:** WebDAV lets anyone upload files with PUT (proved by OpenVAS). HTTP TRACE is on.
- **Fix:** Turn WebDAV off for `/dav` in the Apache config. Add `TraceEnable off`. Restart Apache.
- **Evidence:** A PUT attempt from Kali before (succeeds) and after (refused).
- **Verify:** Re-scan. PUT and TRACE findings gone.
- **Do not touch:** Mutillidae and DVWA. They stay, under RA-001.

**VT-006: Samba / SMB**

- **Problem:** Samba 3.0.20 allows command execution (proved by OpenVAS), null sessions and unsigned SMB.
- **Fix:** Samba can't be upgraded. In `smb.conf`, limit access to Kali and the scanners (`hosts allow = 10.10.10.101 10.10.10.102 127.0.0.1`), turn off guest/null access, and require signing if the clients still connect. Restart Samba.
- **Evidence:** `smb.conf` lines before/after. A null session from Kali refused.
- **Verify:** Re-scan. Null session and signing findings gone. If the command-execution finding is still raised from a scanner address, record it as residual under POA&M-001.

**VT-007: ISC BIND DNS**

- **Problem:** CVE-2015-5477, in CISA KEV, confirmed by Qualys. Plus DoS flaws. The lab doesn't need DNS from this host; pfSense provides DNS.
- **Fix:** Stop bind9 and remove it from startup.
- **Evidence:** `netstat -tlnup` before/after. Port 53 (TCP and UDP) closed.
- **Verify:** Re-scan. All BIND findings gone.

**VT-008: NFS, RPC and TFTP**

- **Problem:** TFTP hands out `/etc/passwd` (Qualys confirmed). NFS exports the whole filesystem, world-readable (Nessus).
- **Fix:** Disable `tftp` in the xinetd/inetd config and restart xinetd. Empty `/etc/exports`, then stop the NFS server and portmap and remove them from startup.
- **Evidence:** `showmount -e 10.10.10.100` from Kali before/after. A TFTP get of `/etc/passwd` before/after.
- **Verify:** Re-scan. TFTP and NFS findings gone.

**VT-009: Weak Debian SSH host key**

- **Problem:** The host key comes from the broken 2008 Debian generator. The private key can be looked up.
- **Fix:** Replace the host keys with keys generated on Kali. SSH stays on for the credentialed scans. The old algorithms stay under RA-002.
- **Evidence:** `ssh-keygen -lf` fingerprint before/after.
- **Verify:** Re-scan with Nessus. Debian weak-key finding gone.


**Closure record (filled by the vulnerability manager after re-scan)**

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
| VT-009 | 26 Nov 2026 19:38 (replace: new 2048-bit RSA host key generated on Kali in PEM format, old keys moved to /root/oldkeys; weak DSA key removed with no replacement. Old SHA256 BQHm5…; new MD5 d9:5a:12:…:c4:c3) |  26 Nov 2026 (Run 3b) | Verified | 27 Nov 2026 | Y |

**Lab note:** Closing these removes training targets. The snapshot `pre-P1-fixes-2026-11-26` restores the vulnerable state for future scanner tests.

**26 Nov 2026: P1 fixes started, VT-001 and VT-002 fixed (pending re-scan)**

**Bottom line.** Two of nine P1 tickets are fixed on the sysadmin side. Ten listening ports are now closed: the backdoors (21, 1524, 6667, 6697) and the unauthenticated remote services (512–514, 3632, 1099, 8787). Every fix is **disable**, not patch: Ubuntu 8.04 has no updates. Neither ticket is closed until the Nessus re-scan confirms it.

**Before state.** `sudo netstat -tlnp` at 14:52 listed every listening port and its program. This is the baseline the re-scan is compared against. It showed one correction to the tickets: ports 21, 23, 512–514 and 1524 are served by `xinetd` (PID 4418), which reads `/etc/inetd.conf`, not by `inetd`. It also showed UnrealIRCd on 6667/6697, which was added to VT-001.

| Ticket | What was done | Ports closed | Proof |
|---|---|---|---|
| VT-001 | `ingreslock` commented out in `/etc/inetd.conf`; `/etc/xinetd.d/vsftpd` set to `disable = yes`; xinetd restarted; `unrealircd` killed and made non-executable (`chmod -x`) | 21, 1524, 6667, 6697 | `nc -vz` from Kali: Connection refused |
| VT-002 | `shell`, `login`, `exec` commented out in `/etc/inetd.conf`; xinetd restarted; `distccd` removed from startup, killed and `chmod -x`; `rmiregistry` and `ruby` killed and `chmod -x` | 512–514, 3632, 1099, 8787 | `nc -vz` from Kali: Connection refused |

**What did not go to plan.**
- The DistCC init script's `stop` returned "not implemented". Removing it from startup left the running process open (Kali still showed 3632 open). Killing the process closed it. Lesson: a startup change is not a fix until the port is tested.
- UnrealIRCd has no startup script in `/etc/init.d`. Its boot entry was not located, so the binary was made non-executable instead. Recorded as "binary disabled, startup entry not located". The re-scan after a reboot will prove whether it stays closed.
- `chmod -x` on `ruby` disables Ruby on the whole host. That is acceptable on a lab target with no Ruby workload. On a production host it would need a narrower fix.
- Metasploitable rebooted at about 15:59. The file changes survive a reboot; the killed processes do not need to, because their binaries are now non-executable.
- The pre-change snapshot (`pre-P1-fixes-2026-11-26`) is not yet confirmed in the evidence. It must be screenshotted before the remaining tickets.

**Backups kept:** `/root/inetd.conf.bak`, `/root/vsftpd.xinetd.bak`.

![Before: listening ports, including 512–514, 1099 and 1524](../evidence/2026-11-26_ms2-netstat-before-2.png)

![Before: /etc/inetd.conf, ingreslock gives a root shell on 1524](../evidence/2026-11-26_ms2-inetd-conf-before.png)

![VT-001: vsftpd set to disable = yes](../evidence/2026-11-26_ms2-vt001-vsftpd-disabled.png)

![VT-001 proof: 21 and 1524 refused from Kali](../evidence/2026-11-26_kali-vt001-ports-21-1524-refused.png)

![VT-001 proof: UnrealIRCd 6667 refused](../evidence/2026-11-26_kali-vt001-port6667-refused.png)

![VT-002: DistCC still open after the startup change only](../evidence/2026-11-26_kali-vt002-port3632-still-open.png)

![VT-002 proof: r-services refused](../evidence/2026-11-26_kali-vt002-ports-512-514-refused.png)

![VT-002 proof: RMI and dRuby refused](../evidence/2026-11-26_kali-vt002-ports-1099-8787-refused.png)

**26 Nov 2026: P1 fixes VT-003 to VT-009 (pending re-scan)**

**Bottom line.** All nine P1 tickets are fixed on the sysadmin side. Each one was proven from Kali, the attacker's position, not just from the server. None is closed until the Nessus re-scan. One gap was found: PHP-CGI (CVE-2012-1823) is in CISA KEV and was exploited by OpenVAS, but had no ticket. It is raised as VT-010.

| Ticket | Fix (type) | Proof from Kali |
|---|---|---|
| VT-003 | MySQL root, PostgreSQL, VNC and Tomcat manager passwords changed to lab-only passwords (reconfigure) | MySQL blank root: Access denied. PostgreSQL `postgres`: authentication failed. VNC `password`: Authentication failure. Tomcat `tomcat:tomcat`: HTTP 401 |
| VT-004 | AJP connector bound to 127.0.0.1 in `server.xml` (reconfigure) | 8009 refused |
| VT-005 | `/var/www/dav` made read-only; `TraceEnable off` (reconfigure) | PUT 403, TRACE 405 |
| VT-006 | `username map script` removed (the CVE-2007-2447 hook); `restrict anonymous = 2` (reconfigure, not patch) | Anonymous share list: NT_STATUS_ACCESS_DENIED |
| VT-007 | bind9 stopped and removed from startup (disable) | 53 refused |
| VT-008 | tftp off in `inetd.conf`; NFS server, nfs-common and portmap stopped and removed from startup (disable) | 111 and 2049 refused |
| VT-009 | New RSA host key made on Kali (PEM format, which OpenSSH 4.7 can read); old keys moved to `/root/oldkeys`; weak DSA key removed (replace) | Old key fingerprint captured on first connect (SHA256 BQHm5…); new key fingerprint on host differs |

**Residuals and honest notes.**
- Passwords are lab-only. The Tomcat password is a well-known Metasploitable password. It clears the scanner finding but would fail a production review.
- SMB signing is still not enforced (P3). Samba command execution is removed by config, not by patching.
- `/doc` listing and `phpinfo` from issue #6 were not addressed.
- TFTP runs over UDP and was not tested directly. The re-scan will confirm it.
- VT-009 copied the private key to the target with `scp` over the old SSH key exchange. Acceptable only on an isolated lab network.
- The old fingerprint is SHA256 (from Kali) and the new one is MD5 (OpenSSH 4.7's `ssh-keygen`). The formats differ, so the re-scan, not a side-by-side comparison, is the proof that the weak key is gone.
- Typing commands on a console without paste caused most of the delays. SSH from Kali allows paste and is faster.

![VT-003: Tomcat default login refused, HTTP 401](../evidence/2026-11-26_kali-vt003-tomcat-default-401.png)

![VT-005: TRACE refused, HTTP 405](../evidence/2026-11-26_kali-vt005-trace-405.png)

![VT-006: anonymous share list denied](../evidence/2026-11-26_kali-vt006-smb-null-share-list-denied.png)

![VT-008: portmap and NFS refused](../evidence/2026-11-26_kali-vt008-ports-111-2049-refused.png)

![VT-009 before: old weak host key fingerprint](../evidence/2026-11-26_kali-vt009-old-host-key-fingerprint.png)

![VT-009 after: new host key fingerprint](../evidence/2026-11-26_ms2-vt009-new-key-fingerprint.png)

**26 Nov 2026: VT-010 (PHP-CGI, KEV) accepted, and the "after" port list**

**Bottom line.** The fix for PHP-CGI (CVE-2012-1823, in CISA KEV) broke the training apps, so it was rolled back and the risk accepted as an amendment to RA-001. Listening ports fell from about 30 to 13.

**What happened.** `chmod -x` on `/usr/lib/cgi-bin/php5` stopped the exploit request (HTTP 500). It also stopped DVWA (HTTP 500), because the apps run PHP through the same CGI binary. The binary was restored with `chmod 755` and DVWA returned 302 to its login page. This is the production pattern in miniature: a security fix that breaks the business function gets rolled back, and the risk owner decides. RA-001 amendment 1 records the decision on the same conditions (lab-net only, egress blocked, no real data). An Apache rewrite rule that blocks query strings starting with `-` is the planned real fix.

**After state (19:44).** `sudo netstat -tlnp` shows 13 listening ports: 22, 23, 25, 80, 139, 445, 2121, 3306, 5432, 5900, 6000, 8180, and 8009 on 127.0.0.1 only. Gone: 21, 53, 111, 512–514, 953, 1099, 1524, 2049, 3632, 6667, 6697, 8787 and the RPC ports. Every remaining port is either kept on purpose (SSH for credentialed scans, the web apps under RA-001) or was fixed by a password or configuration change.

![VT-010: DVWA broken after disabling PHP-CGI](../evidence/2026-11-26_kali-vt010-dvwa-broken-500.png)

![VT-010: DVWA restored after rollback](../evidence/2026-11-26_kali-vt010-dvwa-restored-302.png)

![After: listening ports, page 1](../evidence/2026-11-26_ms2-netstat-after-1.png)

![After: listening ports, page 2](../evidence/2026-11-26_ms2-netstat-after-2.png)

**27 Nov 2026: Run 3b re-scan (NC-Nessus-MS2-rescan) and ticket closure**

**Bottom line.** The re-scan verified all nine fixed P1 tickets. Every Critical and High finding the tickets targeted is gone, and open ports fell from 28 to 12. Three Critical findings remain: the end-of-life OS (POA&M-001), SSL v2/v3 (P2/P3 issue, not ticketed), and weak Debian keys in the TLS certificates, which no ticket covered. That last one is a miss in the remediation plan, now raised as VT-011.

Run 3b: same settings as Run 3 (Basic Network Scan, all TCP ports, no credentials). 26 Nov, 20:23 to 21:36 ET.

| | Run 3 (before) | Run 3b (after) |
|---|---|---|
| Total findings | 100 | 81 |
| Critical | 7 | 3 |
| High | 4 | 1 |
| Ports found by the SYN scanner | 28 | 12 |

| Run 3 finding | Run 3b | Ticket | Result |
|---|---|---|---|
| Debian weak keys (SSH) | Gone | VT-009 | Verified |
| VNC password "password" | Gone | VT-003 | Verified |
| Ghostcat (KEV) | Gone | VT-004 | Verified |
| Bind shell backdoor | Gone | VT-001 | Verified |
| ISC BIND downgrade and 2 DoS | Gone | VT-007 | Verified |
| Samba Badlock | Gone | VT-006 | Verified |
| NFS shares world-readable | Gone | VT-008 | Verified |
| HTTP TRACE | Gone | VT-005 | Verified |
| Debian weak keys (SSL check) | **Still present**, now 2 ports | none | **New ticket VT-011** |
| End-of-life OS | Present | POA&M-001 | As planned |
| SMB signing not required | Present | VT-006 residual | Accepted as P3 |

VT-001 (vsftpd, UnrealIRCd), VT-002 (r-services, DistCC, RMI, dRuby) and the default logins in VT-003 were never reported by Nessus in Run 3; OpenVAS and Qualys found them. They are verified here by their ports being absent from the Run 3b port list, plus the Kali connection tests.

**Metrics.** All nine tickets fixed in 2 days from first detection (24 Nov to 26 Nov), against a 7-day P1 deadline. Deadline compliance 9 of 9. Fix types: 5 disable, 3 reconfigure, 1 replace; none were patches, because the OS has no updates. VT-010 (PHP-CGI, KEV) was accepted, not fixed, so it is excluded from MTTR and reported separately.

**Findings that appeared in Run 3b but not Run 3.** DROWN, FREAK, Logjam, anonymous and weak cipher suites, and SMTP STARTTLS command injection. Each SSL finding also moved from 1 port to 2. The fixes did not touch SMTP or PostgreSQL. These are old weaknesses of those services: OpenVAS reported the STARTTLS injection in Run 1 (issue #13). The likely reason they appear now is that Nessus completed its TLS checks on a second port this time (guessing); a plugin update between the runs is also possible. They are not caused by the fixes. They belong to the existing P2 TLS issues (#11, #13).

**Lesson.** A remediation plan built from ticket titles missed half a finding. "Debian weak keys" was one ticket, but the finding had two parts, SSH and TLS. The re-scan caught it. That is the reason a ticket closes only on re-scan.

![Run 3b: Critical, High and Medium findings after the fixes](../scans/non-credentialed/nessus/2026-11-27_nessus-run3b-ungrouped-1.png)

![Run 3 for comparison: Critical and High findings before the fixes](../scans/non-credentialed/nessus/2026-11-26_nessus-run3-ungrouped-1.png)

![Run 3b: 81 findings in total](../scans/non-credentialed/nessus/2026-11-27_nessus-run3b-ungrouped-4.png)

**27 Nov 2026: Run 1b OpenVAS re-scan (all TCP + top 100 UDP) and VT-003 reopened**

**Bottom line.** OpenVAS confirms most fixes, the backdoors and remote code execution findings it proved in Run 1 are gone. But it shows VT-003 was incomplete: the Linux system accounts msfadmin, postgres, service and user still log in with their default passwords over ProFTPD (2121), and SMB accepts user:user. VT-003 changed the service passwords (MySQL, PostgreSQL database, VNC, Tomcat) but not the operating-system accounts. VT-003 is reopened. Nessus could not have caught this: it never reported these logins in Run 3.

Run 1b: Full and fast, All TCP and Nmap top 100 UDP, no credentials, QoD 70 or higher. 27 Nov, 11:57 to 12:46 UTC.

| | Run 1 (24 Nov) | Run 1b (27 Nov) |
|---|---|---|
| Critical | 11 | 3 |
| High | 8 | 4 |
| Medium | 31 | 28 |
| Low | 4 | 4 |
| Total (QoD 70+) | 54 | 39 |

| Ticket | Run 1 finding | Run 1b | Result |
|---|---|---|---|
| VT-001 | vsftpd backdoor (x2), Ingreslock backdoor, UnrealIRCd | Gone | Confirmed by OpenVAS |
| VT-002 | DistCC RCE, dRuby RCE, Java RMI RCE, rexec | Gone | Confirmed by OpenVAS |
| VT-003 | PostgreSQL default credentials, VNC brute force, anonymous FTP | Gone | Confirmed |
| VT-003 | FTP default logins (21 and 2121) | **Still on 2121**: msfadmin, postgres, service, user | **Reopened** |
| VT-003 | (new in Run 1b) SMB default login | user:user accepted | **Reopened** |
| VT-004 | Ghostcat active check | Gone | Confirmed |
| VT-005 | HTTP TRACE, dangerous methods (PUT) | Gone | Confirmed |
| VT-006 | Samba MS-RPC remote shell (CVE-2007-2447) | Gone | Confirmed |
| VT-008 | (TFTP, Qualys finding) | Nothing on UDP 69 in top-100 UDP scan | Supports closure; Qualys confirms |
| VT-009 | Weak host key algorithm (SSH) | Gone | Confirmed |
| VT-010 | PHP-CGI CVE-2012-1823 active check | **Still exploitable** | Expected: accepted under RA-001 amendment 1 |
| VT-011 | (TLS certificate) | Certificate expired, RSA key under 2048 bits on 5432 | Open, fix planned |

**New in Run 1b, not in Run 1:** SMB default login (user:user), Tomcat `cal2.jsp` XSS, an expired certificate and a second cleartext-HTTP result. None is caused by the fixes. The SMB login is the same weak `user` account as the FTP finding. The full-TCP port list and a newer feed (likely) explain the rest.

**Lesson.** "Default logins" meant two different things: application accounts and operating-system accounts. The ticket fixed one. Re-scanning with the scanner that made the original finding is what caught it; one scanner's clean result would have closed the ticket wrongly.

**27 Nov 2026: VT-003 fixed again (OS accounts)**

The Linux accounts service, user and postgres were locked (`passwd -l`); locking the Linux `postgres` account does not affect the database. The Samba `user` account was disabled (`smbpasswd -d`). msfadmin keeps its default password, because the operator uses it for console and SSH access; it is blocked from FTP through `/etc/ftpusers` instead and recorded as RA-001 amendment 2. Kali tests: FTP 2121 returns 530 for msfadmin and user, SMB returns NT_STATUS_ACCOUNT_DISABLED. Fix type: reconfigure. Days to fix: 3 (24 Nov to 27 Nov), inside the 7-day deadline. A final re-scan confirms it.

![VT-003 proof: msfadmin refused on FTP 2121](../evidence/2026-11-27_kali-vt003-ftp-msfadmin-530.png)

![VT-003 proof: user refused on FTP, disabled on SMB](../evidence/2026-11-27_kali-vt003-ftp-user-530-smb-disabled.png)

**27 Nov 2026: VT-011 fixed (TLS certificate keys)**

Postfix (25) and PostgreSQL (5432) both used Ubuntu's shared "snakeoil" certificate, made with the broken 2008 Debian generator. A new 2048-bit key and self-signed certificate were generated on Kali, copied over SSH, installed in place of the snakeoil files, and both services restarted. Kali's `openssl s_client` now shows the new certificate on both ports, issued 27 Nov 2026 and valid one year. Fix type: replace. Days to fix: 1 from detection (26 Nov). The certificate is still self-signed, so the "cannot be trusted" and "self-signed" findings remain (P3, expected in a lab).

The SCP connection also showed the new SSH host key in SHA256 form (`90YF4…`), against `BQHm5…` before the fix. That is a like-for-like comparison and settles the VT-009 fingerprint question.

![VT-011 proof: new certificate on ports 25 and 5432](../evidence/2026-11-27_kali-vt011-smtp-postgres-new-cert.png)

![VT-009: new SSH host key fingerprint, SHA256](../evidence/2026-11-27_kali-vt009-new-host-key-fingerprint-sha256.png)

**27 Nov 2026: Run 2c Qualys re-scan (Lab-FullTCP)**

**Bottom line.** Qualys confirms the fixes it was needed for. BIND CVE-2015-5477 (CISA KEV) is gone, and so are the TFTP /etc/passwd theft and the Tomcat manager default login, which only Qualys had found. Confirmed findings fell from 74 to 51 and Potential from 234 to 170. No Severity 5 finding is confirmed any more.

Run 2c: 27 Nov, 11:20, 55 min 31 s, all 65,535 TCP ports, ICMP on, same profile as Run 2b.

| | Run 2b (26 Nov) | Run 2c (27 Nov) |
|---|---|---|
| Confirmed | 74 | 51 |
| Potential | 234 | 170 |
| Information gathered | 91 | 77 |
| Severity 5 confirmed | 4 | 0 |

**26 confirmed findings gone**, including DistCC (5), EOL ISC BIND (5), remote shell on 1524 (5), Tomcat manager default credentials (5), NetBIOS null session (4), NetBIOS user list (4), TFTP /etc/passwd theft (4), Ghostcat AJP (4), BIND CVE-2015-5477 (4, KEV), rexec (4), rsh, rlogin, NFS exports, TFTP traversal, the expired certificates on 25 and 5432, SSH public key too small, blank-password FTP and anonymous FTP.

**4 new confirmed findings**, all caused by the VT-011 certificate: "Improper Usage" and "Invalid Maximum Validity Date" on 25 and 5432. The replacement certificate was a bare self-signed certificate without key-usage extensions. These are Severity 2 certificate-hygiene findings (P3). A fix creates its own small findings; the re-scan is how you see them.

**Still confirmed:** TWiki command execution (Severity 4, under RA-001 as a training app), weak TLS key exchange and SSL weaknesses on 25 and 5432 (P2 TLS issues #11 and #13), deprecated SSH settings (RA-002), `/doc` listing and phpinfo (issue #6 residual).

The duration dropped from 1 h 33 min to 56 min with fewer services to probe.

**27 Nov 2026: Run 1c OpenVAS re-scan confirms VT-003 and the VT-011 certificate**

Same task and settings as Run 1b, run after the VT-003 re-fix and the VT-011 certificate replacement. Results (QoD 70+): Critical 2, High 3, Medium 26, Low 4, total 35 (Run 1b: 3, 4, 28, 4, total 39).

| Gone since Run 1b | Ticket |
|---|---|
| FTP brute force logins with default credentials (2121) | VT-003 verified |
| SMB brute force logins with default credentials | VT-003 verified |
| SSL/TLS certificate expired | VT-011 |
| Certificate signed using a weak signature algorithm | VT-011 |
| Server certificate with RSA key under 2048 bits | VT-011 |

One result returned: "Telnet Unencrypted Cleartext Login" (port 23). It was in Run 1, absent in Run 1b, and back in Run 1c. Telnet was not touched by any fix. This is detection that varies between runs, not a change on the host. Telnet stays in issue #10 (cleartext protocols, P3).

VT-003 is closed: fixed 27 Nov, 3 days from detection, inside the 7-day deadline. The last open check is the Nessus Debian weak-key test for VT-011.

**27 Nov 2026: Run 3c final Nessus re-scan. Non-credentialed cycle closed.**

**Bottom line.** The last open finding from the P1 plan, the weak Debian key in the TLS certificates, is gone. All ten fixed P1 tickets are verified by re-scan. VT-010 (PHP-CGI) stays accepted under RA-001. The non-credentialed cycle on Metasploitable 2 is closed.

Run 3c: same settings as Run 3 and 3b, 27 Nov, 1:44 to 2:57 PM ET.

| | Run 3 (before) | Run 3b (after first fixes) | Run 3c (final) |
|---|---|---|---|
| Total findings | 100 | 81 | 80 |
| Critical | 7 | 3 | 2 |
| High | 4 | 1 | 1 |
| Ports found | 28 | 12 | 12 |

The two remaining Criticals are the end-of-life OS (POA&M-001, retire by 31 Dec 2026) and SSL v2/v3 on 25 and 5432 (P2 TLS issue, not in the P1 plan). The High is SWEET32 (same TLS issue).

**Final P1 scorecard**

| Measure | Result |
|---|---|
| P1 tickets | 11 |
| Fixed and verified by re-scan | 10 |
| Accepted with signed risk acceptance | 1 (VT-010, PHP-CGI, KEV) |
| Fixed inside the 7-day deadline | 10 of 10 |
| Days from detection to fix | 0 to 3 |
| Reopened after re-scan | 1 (VT-003), fixed again in the same day |
| Missed by the plan and caught by re-scan | 1 (VT-011) |
| Fix types | Disable 4, reconfigure 4, replace 2, patch 0 |

**Note.** Nessus Essentials warned that its licence expires on 26 Dec 2026. The credentialed runs should finish before then, or the licence must be renewed from the Tenable community portal.

![Run 3c ungrouped list 1](../scans/non-credentialed/nessus/2026-11-27_nessus-run3c-ungrouped-1.png)


## Problems hit and how I fixed them

| Problem | Cause | Fix |
|----------|----------|----------|
| VirtualBox showed the Kali disk as "Inaccessible" and the VM would not boot | The old VM entry pointed at a disk VirtualBox could no longer open | Built a new VM and attached the extracted `.vdi` as an existing disk. It now shows as Normal, 80.09 GB |
| OS type was set to Oracle Linux | Wrong guess at import | Changed to Linux / Debian / Debian (64-bit) |
| `apt` returned "Invalid operation" | A typo in the command (`upodate`) | Re-ran the command correctly |
| Qualys sign-up refused a Gmail address | Vendor requires a company email; the domain has no mailbox (Google Cloud Identity, no Gmail) | Added ImprovMX forwarding instead |
| Squarespace would not offer email forwarding | An old MX record pointed at Google mail servers with no mailbox behind them | Replaced that MX record with ImprovMX's two MX records and merged ImprovMX into the existing SPF record. Left the Google verification and Brevo records untouched |
| OpenVAS web page "Unable to connect" on 127.0.0.1:9392 | The gsad web service was not listening yet after the setup check | Ran sudo gvm-start; the login page loaded |
| Qualys scanner imported with both adapters bridged to home Wi-Fi | Vendor OVA defaults | Set Adapter 1 to NAT and disabled Adapter 2 before first boot |
| Qualys scanner registered but offline the next day | First personalization stopped before the software download finished, most likely when the host was shut down | Re-entered the same code and left the VM running until the download completed |
| Metasploitable 2 adapter named Lab-net, pfSense LAN adapter named lab-net | VirtualBox internal network names are case-sensitive, so these would have been two separate networks | Picked lab-net from the dropdown instead of typing it |
| Metasploitable 2 could ping 8.8.8.8 through pfSense | pfSense default LAN rule allows all outbound traffic | easyrule block lan 10.10.10.100 on the pfSense shell; re-test showed 100% packet loss |
| dhclient: command not found on Kali | Current Kali manages networking with NetworkManager and no longer ships dhclient | Renewed the address with nmcli device disconnect eth0, then nmcli device connect eth0 |
| Qualys scanner stuck at 36%, same packages retrying (counter rose to 9); then the Windows host restarted, stopping every VM and Run 1 | Download failures not yet diagnosed; the host restarts were hard power-offs (3 in 24 hours, Kernel-Power 41 with BugcheckCode 0, no crash dump), so heat or power is suspected | Host is an HP ProDesk 600 G4 SFF (i7-8700, 6 cores / 12 threads), and the VMs had asked for 10 vCPUs. Cut Kali and the Qualys scanner from 4 to 2 vCPUs each, for 6 in total. Still open: HP hardware diagnostics, dust check, temperature check, scanner onto lab-net, resume Run 1 |
| After the crash, gvmd timed out on every start ("Can't open PID file") | PostgreSQL 18 cluster was down after the hard power-off, so gvmd could not reach its database. The crash also lost the SCAP database | systemctl start postgresql@18-main, enabled PostgreSQL at boot, re-ran gvm-start. gvmd is now accepting connections and rebuilding SCAP from the feed |
| OpenVAS task stuck at Queued; scanner could not launch | The _gvm service account was set to expire on Jan 02, 1970 (disabled), so sudo refused to run the scanner | chage -E -1 _gvm; confirmed the password is locked (L) and the shell is nologin |
| Qualys scanner came up on 192.168.1.209 (home network) on 25 Nov | Adapter 1 bridged to the host Wi-Fi again | Set Adapter 1 to Internal Network lab-net; got 10.10.10.102 from pfSense |
| Run 2 (Qualys) ended in Error after 2 minutes, 0 hosts scanned | Most likely out-of-date scanner software and signatures; the appliance page asked for an update that had not run | Restarted the scanner VM at 4 vCPU / 8 GB; portal confirmed software up to date at 17:42; relaunched; retry3 finished |
| Relaunch sent the scan to the Default scanner | Qualys Relaunch does not keep the appliance choice | Re-selected lab-qualys-scanner before launching |

Lesson: check that an extracted VM disk is the full size (several GB) before blaming the hypervisor.

## Scan plan

Every scanner runs against every target twice: first without a login (NC, non-credentialed), then logged in (CR, credentialed). Each scan is named for what it is: type, tool and target, for example `NC-Nessus-MS2`. Earlier run numbers stay in brackets, so existing filenames and screenshots still match. All scanners now use all 65,535 TCP ports, because the Qualys rerun showed port coverage changes results.

| Scan | Tool | Ports | Target | Status |
|----------------------------|-------------|--------------------|------------|--------------------|
| NC-OpenVAS-MS2 (Run 1) | OpenVAS | All IANA-assigned TCP | MS2 | Done, triaged |
| NC-Qualys-MS2 (Run 2) | Qualys | 2,800 standard TCP | MS2 | Done, triaged |
| NC-Qualys-MS2-fullTCP (Run 2b) | Qualys | All 65,535 TCP | MS2 | Done, compared |
| NC-Nessus-MS2 (Run 3) | Nessus | All 65,535 TCP | MS2 | Done: 28 findings |
| NC-Nessus-MS2-rescan (Run 3b) | Nessus | All 65,535 TCP | MS2 | Done: 81 total, 3 Critical |
| NC-OpenVAS-MS2-rescan (Run 1b) | OpenVAS | All TCP + top 100 UDP | MS2 | Done: 39 (QoD 70+) |
| NC-OpenVAS-MS2-rescan (Run 1c) | OpenVAS | All TCP + top 100 UDP | MS2 | Done: 35 (QoD 70+) |
| NC-Qualys-MS2-rescan (Run 2c) | Qualys | All 65,535 TCP | MS2 | Done: 51 confirmed |
| NC-Nessus-MS2-rescan (Run 3c) | Nessus | All 65,535 TCP | MS2 | Done: 80 total, 2 Critical |
| NC-OpenVAS-MS2-fullTCP (Run 1b) | OpenVAS | All 65,535 TCP | MS2 | Planned |
| CR-OpenVAS, CR-Qualys, CR-Nessus | All three | All 65,535 TCP | MS2, then Ubuntu | Planned |
| Wazuh | Wazuh agent | n/a | Each target | Planned |

**Targets.** Metasploitable 2 (`MS2`, 10.10.10.100) is built. Proposed for the other three: Ubuntu Server 26.04.1 LTS, fully patched (ISO downloaded and verified), as a clean baseline that shows each scanner's false-positive noise; a Windows Server evaluation, for credentialed scanning over SMB and WMI and later the AD lab; and Metasploitable 3, a modern deliberately vulnerable host. Licences cover it: Qualys CE allows 19 IPs, Nessus Essentials 16. The host cannot run every VM at once (it crashed at 10 vCPUs), so one scanner runs at a time and unused VMs stay off.

Wazuh has no credentialed or non-credentialed mode. It is not a network scanner: the agent already runs inside each machine, so it behaves like a permanent credentialed scan.

**Credentials used**

-   Linux: a dedicated `scansvc` user with SSH and sudo rights.
-   Windows: a local admin account, with Remote Registry, File and Printer Sharing and WMI allowed through the firewall.
-   All three scanners use the same accounts, so the tools are compared fairly.

**Expected result:** a findings count per host for each run. The headline number is how many more findings the credentialed scans produce.

## Roadmap

Phase 0 builds the lab, and phases 1 to 14 each prove one skill. A phase is marked done only when its evidence is in the repo.

| Phase | Skill shown                               | Proof                                                                | Status      |
|------------------|------------------|------------------|------------------|
| 0     | Lab build                                 | VMs, network diagram, dated screenshots                              | In progress |
| 1     | Asset discovery and inventory             | Nmap sweep compared with an asset sheet                              | Planned     |
| 2     | Credentialed vs non-credentialed scanning | Five-run comparison table                                            | Planned     |
| 3     | False-positive checking                   | Five findings checked by hand                                        | Planned     |
| 4     | Risk-based priority                       | CVSS vs EPSS vs CISA KEV vs SSVC ranking                             | Run 1 done     |
| 5     | Fix-deadline policy                       | One-page standard, e.g. KEV items fixed in 7 days                    | Drafted (tier policy)     |
| 6     | Patching                                  | Ansible playbook for Linux, manual updates for Windows               | Planned     |
| 7     | Re-scan to confirm                        | Before and after evidence                                            | Planned     |
| 8     | Exceptions                                | Signed risk acceptance plus a pfSense rule as a compensating control | Planned     |
| 9     | Metrics                                   | MTTR, deadline compliance, open-finding age, scan coverage           | Planned     |
| 10    | Automation                                | python-gvm and the Qualys API feeding one CSV                        | Planned     |
| 11    | Ticketing                                 | Findings opened as GitHub Issues automatically                       | Planned     |
| 12    | Configuration compliance                  | Wazuh results against the CIS benchmark                              | Planned     |
| 13    | Zero-day drill                            | Timed triage-to-fix runbook for a new critical CVE                   | Planned     |
| 14    | Regulatory mapping                        | NYDFS 500.5 and PCI DSS 11.3 mapping                                 | Planned     |

## Governance documents by role

One lab can't prove I have held eight jobs. What it can show is that I produce the documents each role is judged on. Each one is a single file in `/governance`.

| Role                                         | Document                                                                                                          | Status                        |
|------------------------|------------------------|------------------------|
| Business Information Security Officer (BISO) | One-page business brief: cost, risk reduced, business impact                                                      | Planned                       |
| Information System Security Officer (ISSO)   | SSP-lite (boundary and asset list), POA&M, continuous-monitoring schedule, NIST 800-53 RA-5 mapping               | POA&M-001 drafted (end-of-life OS, due 31 Dec 2026)                       |
| Security Architect                           | Architecture diagram, ADRs (e.g. why OpenVAS plus Qualys), STRIDE threat model                                    | Diagram drafted; rest planned |
| Vulnerability Manager                        | Scan, KEV/EPSS priority, deadline, fix, re-scan, with MTTR and deadline compliance                                | Run 1: KEV/EPSS priority and deadlines set; fix and re-scan pending                       |
| Risk Manager                                 | Risk register, treatment choice, one signed risk acceptance (the scan service accounts)                           | Risk register done; RA-001 drafted (training apps)                       |
| GRC                                          | Control mapping (NIST CSF 2.0, CIS v8, ISO 27001, NYDFS 500, NIST 800-53), one short standard, dated evidence log | Evidence log; tier policy standard drafted          |
| CISO                                         | One-page board risk report: top risks, key risk indicators, risk appetite, decisions asked for                    | Planned                       |
| Security Program Manager                     | Program plan with milestones, RACI, status report, blocker log                                                    | Planned                       |

The repo also carries a PRD and a roadmap. A DPIA is not needed: the lab holds no personal data.

## Evidence log

Every screenshot is stored in `/evidence` with the date at the start of its file name.

| Date | File | Shows |
|---------|----------------------------------|------------------------------|
| 27 Nov 2026 | 2026-11-27_nessus-run3b-grouped-1.png | Run 3b grouped list 1 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-grouped-2.png | Run 3b grouped list 2 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-grouped-3.png | Run 3b grouped list 3 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-ungrouped-1.png | Run 3b ungrouped list 1 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-ungrouped-2.png | Run 3b ungrouped list 2 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-ungrouped-3.png | Run 3b ungrouped list 3 |
| 27 Nov 2026 | 2026-11-27_nessus-run3b-ungrouped-4.png | Run 3b ungrouped list 4 |
| 27 Nov 2026 | 2026-11-27_openvas-run1b-new-target.png | Run 1b target: all TCP + top 100 UDP |
| 27 Nov 2026 | 2026-11-27_openvas-run1b-done.png | Run 1b done |
| 27 Nov 2026 | 2026-11-27_Run1b-OpenVAS-rescan-report.pdf | Run 1b OpenVAS report, 39 results |
| 27 Nov 2026 | 2026-11-27_ms2-vt003-os-accounts-locked-smb-user-disabled.png | VT-003: OS accounts locked, Samba user disabled |
| 27 Nov 2026 | 2026-11-27_ms2-vt003-msfadmin-ftpusers.png | VT-003: msfadmin added to /etc/ftpusers |
| 27 Nov 2026 | 2026-11-27_kali-vt003-smb-user-disabled-ftp-user-refused.png | VT-003: first proof attempt |
| 27 Nov 2026 | 2026-11-27_kali-vt003-ftp-user-530-smb-disabled.png | VT-003: FTP user 530, SMB disabled |
| 27 Nov 2026 | 2026-11-27_kali-vt003-ftp-msfadmin-530.png | VT-003: FTP msfadmin 530 |
| 27 Nov 2026 | 2026-11-27_kali-vt011-new-cert-generated.png | VT-011: new key and certificate generated on Kali |
| 27 Nov 2026 | 2026-11-27_kali-vt011-cert-copied.png | VT-011: certificate copied to host |
| 27 Nov 2026 | 2026-11-27_ms2-vt011-postfix-postgres-restart.png | VT-011: Postfix and PostgreSQL restarted |
| 27 Nov 2026 | 2026-11-27_kali-vt011-smtp-new-cert.png | VT-011: new certificate on 25 |
| 27 Nov 2026 | 2026-11-27_kali-vt011-smtp-postgres-new-cert.png | VT-011: new certificate on 25 and 5432 |
| 27 Nov 2026 | 2026-11-27_kali-vt009-new-host-key-fingerprint-sha256.png | VT-009: new SSH host key SHA256 90YF4 |
| 27 Nov 2026 | 2026-11-27_qualys-run2c-launch-form-wrong-ip.png | Run 2c launch form (IP corrected before launch) |
| 27 Nov 2026 | 2026-11-27_qualys-run2c-running.png | Run 2c running |
| 27 Nov 2026 | 2026-11-27_Run2c-Qualys-rescan-report.pdf | Run 2c Qualys report, 298 results |
| 27 Nov 2026 | 2026-11-27_openvas-run1c-requested.png | Run 1c requested |
| 27 Nov 2026 | 2026-11-27_Run1c-OpenVAS-rescan-report.pdf | Run 1c OpenVAS report, 35 results |
| 27 Nov 2026 | 2026-11-27_nessus-run3c-ungrouped-1.png | Run 3c ungrouped list 1 |
| 27 Nov 2026 | 2026-11-27_nessus-run3c-ungrouped-2.png | Run 3c ungrouped list 2 |
| 27 Nov 2026 | 2026-11-27_nessus-run3c-ungrouped-3.png | Run 3c ungrouped list 3 |
| 27 Nov 2026 | 2026-11-27_nessus-run3c-ungrouped-4.png | Run 3c ungrouped list 4 |
| 27 Nov 2026 | 2026-11-27_nessus-run3c-running.png | Run 3c running |
| 27 Nov 2026 | 2026-11-27_ms2-cr-scansvc-created.png | Credentialed prep: scansvc created |
| 27 Nov 2026 | 2026-11-27_ms2-cr-scansvc-admin-group.png | Credentialed prep: scansvc in admin group |
| 27 Nov 2026 | 2026-11-27_kali-cr-scansvc-sudo-all.png | Credentialed prep: scansvc sudo (ALL) ALL |
| 26 Nov 2026 | 2026-11-25_Run2-Qualys-KEV-EPSS.xlsx | 307 Qualys detections with KEV and EPSS, 17 issues, scanner comparison |
| 26 Nov 2026 | 2026-11-26_kali-vt001-port6667-refused.png | VT-001: 6667 refused from Kali |
| 26 Nov 2026 | 2026-11-26_kali-vt001-ports-21-1524-refused.png | VT-001: 21 and 1524 refused from Kali |
| 26 Nov 2026 | 2026-11-26_kali-vt002-port3632-refused.png | VT-002: 3632 refused after kill |
| 26 Nov 2026 | 2026-11-26_kali-vt002-port3632-still-open.png | VT-002: 3632 still open after startup change only |
| 26 Nov 2026 | 2026-11-26_kali-vt002-ports-1099-8787-refused.png | VT-002: 1099 and 8787 refused |
| 26 Nov 2026 | 2026-11-26_kali-vt002-ports-512-514-refused.png | VT-002: 512-514 refused |
| 26 Nov 2026 | 2026-11-26_ms2-inetd-conf-before.png | Before: inetd.conf services |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-before-tail.png | Before: listening ports (tail, first attempt) |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-ingreslock-commented.png | VT-001: ingreslock commented out |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-port1524-closed.png | VT-001: 1524 not listening |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-ports-6667-6697-closed.png | VT-001: 6667/6697 not listening |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-unrealircd-killed-chmod.png | VT-001: unrealircd killed, chmod -x |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-unrealircd-process.png | VT-001: unrealircd running as root |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-vsftpd-disabled.png | VT-001: vsftpd disable = yes |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-vsftpd-xinetd-before.png | Before: vsftpd xinetd config |
| 26 Nov 2026 | 2026-11-26_ms2-vt001-xinetd-restart.png | VT-001: xinetd restarted |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-distcc-removed.png | VT-002: distcc removed from startup |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-distccd-killed.png | VT-002: distccd killed, chmod -x |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-rmi-ruby-chmod.png | VT-002: rmiregistry and ruby chmod -x |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-rmi-ruby-killed.png | VT-002: rmiregistry and ruby killed |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-rservices-commented.png | VT-002: shell/login/exec commented out |
| 26 Nov 2026 | 2026-11-26_ms2-vt002-xinetd-restart.png | VT-002: xinetd restarted |
| 26 Nov 2026 | 2026-11-26_ms2-xinetd-d-listing.png | xinetd.d service files |
| 26 Nov 2026 | 2026-11-26_kali-vt003-mysql-blank-root-denied.png | kali vt003 mysql blank root denied |
| 26 Nov 2026 | 2026-11-26_kali-vt003-postgres-default-denied.png | kali vt003 postgres default denied |
| 26 Nov 2026 | 2026-11-26_kali-vt003-tomcat-default-401.png | kali vt003 tomcat default 401 |
| 26 Nov 2026 | 2026-11-26_kali-vt003-vnc-old-password-rejected.png | kali vt003 vnc old password rejected |
| 26 Nov 2026 | 2026-11-26_kali-vt004-port8009-refused.png | kali vt004 port8009 refused |
| 26 Nov 2026 | 2026-11-26_kali-vt005-put-403.png | kali vt005 put 403 |
| 26 Nov 2026 | 2026-11-26_kali-vt005-trace-405.png | kali vt005 trace 405 |
| 26 Nov 2026 | 2026-11-26_kali-vt006-smb-null-share-list-denied.png | kali vt006 smb null share list denied |
| 26 Nov 2026 | 2026-11-26_kali-vt007-port53-refused.png | kali vt007 port53 refused |
| 26 Nov 2026 | 2026-11-26_kali-vt008-port111-refused.png | kali vt008 port111 refused |
| 26 Nov 2026 | 2026-11-26_kali-vt008-ports-111-2049-refused.png | kali vt008 ports 111 2049 refused |
| 26 Nov 2026 | 2026-11-26_kali-vt009-new-host-key-generated.png | kali vt009 new host key generated |
| 26 Nov 2026 | 2026-11-26_kali-vt009-new-key-copied.png | kali vt009 new key copied |
| 26 Nov 2026 | 2026-11-26_kali-vt009-old-host-key-fingerprint.png | kali vt009 old host key fingerprint |
| 26 Nov 2026 | 2026-11-26_ms2-vt004-ajp-localhost-restart.png | ms2 vt004 ajp localhost restart |
| 26 Nov 2026 | 2026-11-26_ms2-vt005-trace-off-apache-restart.png | ms2 vt005 trace off apache restart |
| 26 Nov 2026 | 2026-11-26_ms2-vt006-map-script-commented.png | ms2 vt006 map script commented |
| 26 Nov 2026 | 2026-11-26_ms2-vt007-bind9-stopped-removed.png | ms2 vt007 bind9 stopped removed |
| 26 Nov 2026 | 2026-11-26_ms2-vt008-nfs-server-stopped-removed.png | ms2 vt008 nfs server stopped removed |
| 26 Nov 2026 | 2026-11-26_ms2-vt008-tftp-off-xinetd-restart.png | ms2 vt008 tftp off xinetd restart |
| 26 Nov 2026 | 2026-11-26_ms2-vt009-new-key-fingerprint.png | ms2 vt009 new key fingerprint |
| 26 Nov 2026 | 2026-11-26_ms2-vt009-sshd-restart-new-key.png | ms2 vt009 sshd restart new key |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-after-1.png | After: listening ports, page 1 |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-after-2.png | After: listening ports, page 2 |
| 26 Nov 2026 | 2026-11-26_ms2-vt008-nfs-common-removed.png | VT-008: nfs-common removed from startup |
| 26 Nov 2026 | 2026-11-26_ms2-vt010-cgi-bin-php-listing.png | VT-010: php-cgi binaries |
| 26 Nov 2026 | 2026-11-26_ms2-vt010-php-cgi-chmod.png | VT-010: php-cgi chmod -x (later rolled back) |
| 26 Nov 2026 | 2026-11-26_kali-vt010-dvwa-broken-500.png | VT-010: DVWA broken, HTTP 500 |
| 26 Nov 2026 | 2026-11-26_kali-vt010-dvwa-restored-302.png | VT-010: DVWA restored, HTTP 302 |
| 26 Nov 2026 | 2026-11-26_nessus-run3b-rescan-running.png | Run 3b re-scan running |
| 26 Nov 2026 | 2026-11-26_ms2-vt010-php5-rollback-chmod755.png | VT-010 rollback, chmod 755 |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-before-1.png | P1 before-evidence: listening ports, page 1 |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-before-2.png | P1 before-evidence: listening ports, page 2 |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-before-3.png | P1 before-evidence: listening ports, page 3 |
| 26 Nov 2026 | 2026-11-26_ms2-netstat-before-4.png | P1 before-evidence: listening ports, page 4 |
| 26 Nov 2026 | TICKETS-P1_metasploitable2.md | P1 remediation tickets VT-001 to VT-009 |
| 26 Nov 2026 | RA-002_risk-acceptance_ssh-legacy-algorithms.md | Risk acceptance, legacy SSH algorithms |
| 26 Nov 2026 | 2026-11-26_nessus-run3-results-export-blocked.png | Essentials blocks exports |
| 26 Nov 2026 | 2026-11-26_nessus-run3-ungrouped-1.png | Run 3 ungrouped list 1 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-ungrouped-2.png | Run 3 ungrouped list 2 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-ungrouped-3.png | Run 3 ungrouped list 3 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-ungrouped-4.png | Run 3 ungrouped list 4 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-list-1.png | Run 3 grouped list 1 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-plugin61708-vnc-password-exploited.png | VNC password exploited |
| 26 Nov 2026 | 2026-11-26_nessus-run3-plugin201352-eol-os.png | EOL OS plugin |
| 26 Nov 2026 | 2026-11-26_ubuntu-26.04.1-published-sha256.png | Ubuntu 26.04.1 published SHA-256 |
| 26 Nov 2026 | 2026-11-26_ubuntu-26.04.1-server-sha256-verified.png | Downloaded ISO hash matches |
| 26 Nov 2026 | 2026-11-26_ubuntu-target-vm-settings.png | Ubuntu-Target VM: 2 GB, 1 vCPU, 25 GB, lab-net |
| 26 Nov 2026 | 2026-11-26_winserver-target-vm-settings.png | WinServer_Target VM: 4 GB, 2 vCPU, 50 GB, lab-net |
| 26 Nov 2026 | 2026-11-26_nessus-run3-in-progress.png | Run 3 in progress, start 12:47 |
| 26 Nov 2026 | 2026-11-26_windows-server-eval-sha256.png | Windows Server eval ISO SHA-256 recorded (no published hash to compare) |
| 26 Nov 2026 | 2026-11-26_qualys-default-profile-standard-ports.png | Qualys default profile: Standard Scan ports, ICMP off |
| 26 Nov 2026 | 2026-11-26_qualys-profile-lab-fulltcp-icmp-on.png | Lab-FullTCP: ICMP On |
| 26 Nov 2026 | 2026-11-26_nessus-10.12.7-checksum-verified.png | Nessus 10.12.7 MD5 and SHA-256 match |
| 26 Nov 2026 | 2026-11-26_nessus-install-passed.png | Nessus install passed |
| 26 Nov 2026 | 2026-11-26_nessus-initializing.png | Nessus first start |
| 26 Nov 2026 | 2026-11-26_nessus-register-essentials.png | Essentials selected |
| 26 Nov 2026 | 2026-11-26_nessus-create-admin-account.png | Admin account step |
| 26 Nov 2026 | 2026-11-26_nessus-plugins-downloading.png | Plugins downloading |
| 26 Nov 2026 | 2026-11-26_nessus-ready.png | Nessus ready |
| 26 Nov 2026 | 2026-11-26_nessus-run3-general.png | Run 3 general settings |
| 26 Nov 2026 | 2026-11-26_nessus-run3-discovery-custom.png | Run 3 discovery Custom |
| 26 Nov 2026 | 2026-11-26_nessus-run3-port-range.png | Run 3 port range 1-65535 |
| 26 Nov 2026 | 2026-11-26_nessus-run3-running.png | Run 3 running |
| 26 Nov 2026 | Scan_Results_ndepe3lu_20261126_scan_1795707912_79306.csv / .pdf | Qualys Run 2b full-TCP results, 308 findings + 91 information-gathered |
| 26 Nov 2026 | 2026-11-26_qualys-profile-lab-fulltcp.png | Lab-FullTCP profile: TCP Full |
| 26 Nov 2026 | 2026-11-26_qualys-run2b-launch-form.png | Run 2b launch settings |
| 26 Nov 2026 | 2026-11-26_qualys-run2b-finished-308.png | Run 2b finished: 308 findings |
| 25 Nov 2026 | 2026-11-25_qualys-personalization-in-progress-REDACTED.png | Scanner console: personalization and update at 14% (code blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-console-lan-ip-192.168.1.209.png | Scanner on the home network, LAN IP 192.168.1.209 |
| 25 Nov 2026 | 2026-11-25_qualys-adapter1-bridged-wifi.png | Adapter 1 bridged to USB Wi-Fi |
| 25 Nov 2026 | 2026-11-25_qualys-appliance-connected-lab-net.png | Appliance connected at 10.10.10.102 (code blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-appliance-ready-engine-signatures.png | Engine 15.5.7-1, signatures 2.6.752-3 (code blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-appliance-preview-connected-REDACTED.png | Connected, 0 heartbeats missed, 100% capacity (code blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-add-ips-19-purchased.png | 19 IPs available, 10.10.10.100 added |
| 25 Nov 2026 | 2026-11-25_qualys-run2-launch-form.png | Run 2 launch settings |
| 25 Nov 2026 | 2026-11-25_qualys-run2-status-error.png | Run 2 status Error, 0 IPs scanned |
| 25 Nov 2026 | 2026-11-25_qualys-run2-scan-error-preview.png | Scan error on lab-qualys-scanner, 0 hosts alive |
| 25 Nov 2026 | 2026-11-25_qualys-appliance-update-still-pending-REDACTED.png | 17:27: update still pending (code blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-vm-4-cpus.png | Scanner VM at 4 CPUs |
| 25 Nov 2026 | 2026-11-25_qualys-console-after-restart.png | Console after restart on 10.10.10.102 |
| 25 Nov 2026 | 2026-11-25_qualys-appliance-up-to-date-REDACTED.png | Software up to date at 17:42 (ID blurred) |
| 25 Nov 2026 | 2026-11-25_qualys-relaunch-appliance-default.png | Relaunch reset scanner to Default |
| 25 Nov 2026 | 2026-11-25_qualys-run2-retry1-queued.png | Run 2 retry1 queued at 17:54 |
| 25 Nov 2026 | 2026-11-25_qualys-run2-retry3-finished-307.png | Run 2 retry3 finished: 1 host, 307 findings |
| 25 Nov 2026 | VM_vulns_ndepe3lu_20261125.csv | Qualys Run 2 export, 307 detections |
| 24 Nov 2026 | 2026-11-24_openvas-run1-results-summary.png | Run 1 report list: Done, CVSS 10.0, 11 critical / 8 high / 31 medium / 4 low / 76 log |
| 24 Nov 2026 | 2026-11-24_openvas-noncred-ms2-run1.csv / .pdf | Run 1 report exports |
| 24 Nov 2026 | 2026-11-24_run1_cve_kev_epss_by_cvss.csv | 77 CVEs with KEV, EPSS, percentile, Metasploit flag |
| 23 Nov 2026 | 2026-11-23_qualys-appliance-registered-offline.png | Qualys Appliances list: scanner registered, no LAN IP, engine or signatures |
| 23 Nov 2026 | 2026-11-23_qualys-scanner-update-in-progress-REDACTED.png | Scanner console: connected to the Qualys distribution server, update at 4% (code blacked out) |
| 23 Nov 2026 | 2026-11-23_openvas-feed-reload-after-reboot.png | OpenVAS reloading vulnerability tests (19%) and updating CPE data after reboot |
| 23 Nov 2026 | 2026-11-23_pfsense-lan-adapter-lab-net.png | pfSense Adapter 2 on internal network lab-net |
| 23 Nov 2026 | 2026-11-23_metasploitable2-adapter-lab-net.png | Metasploitable 2 Adapter 1 on internal network (name later corrected to lab-net) |
| 23 Nov 2026 | 2026-11-23_metasploitable2-ifconfig-10.10.10.100.png | Metasploitable 2 eth0 with DHCP address 10.10.10.100/24 from pfSense |
| 23 Nov 2026 | 2026-11-23_metasploitable2-egress-open-before-fix.png | Before the fix: Metasploitable 2 pings pfSense and 8.8.8.8, 0% loss |
| 23 Nov 2026 | 2026-11-23_pfsense-easyrule-block-metasploitable.png | pfSense shell: block rule for 10.10.10.100 on LAN already in place |
| 23 Nov 2026 | 2026-11-23_metasploitable2-egress-blocked-after-fix.png | Before and after: ping to 8.8.8.8 goes from 0% to 100% packet loss |
| 23 Nov 2026 | 2026-11-23_metasploitable2-tcp-egress-blocked.png | nc to 1.1.1.1:443 from Metasploitable 2: connection timed out |
| 23 Nov 2026 | 2026-11-23_kali-lab-net-10.10.10.101-ping-target.png | Kali eth0 at 10.10.10.101 on lab-net; ping to Metasploitable 2 at 10.10.10.100, 0% loss |
| 22 Nov 2026 | `2026-11-22_openvas-gvm-setup-done-REDACTED.png` | `gvm-setup` finished: feeds synced, default scanner confirmed, admin user created (password blacked out) |
| 22 Nov 2026 | `2026-11-22_kali-upgrade-complete.png` | `apt full-upgrade` summary: 0 upgrading, 0 installing, 0 removing |
| 22 Nov 2026 | 2026-11-22_openvas-gvm-check-setup-ok.png | gvm-check-setup: GVM 25.04.0 installation OK, gvmd and gsad active, password-policy warning |
| 22 Nov 2026 | 2026-11-22_openvas-login-page.png | OpenVAS Community Edition login page at 127.0.0.1:9392 |
| 22 Nov 2026 | 2026-11-22_openvas-dashboard-feed-syncing.png | First login: OpenVAS dashboard, feed still syncing, 0 tasks |
| 22 Nov 2026 | 2026-11-22_qualys-scanner-personalizing-REDACTED.png | Qualys Scanner Console: personalization in progress (code blacked out) |
| 21 Nov 2026 | `2026-11-21_qualys-add-virtual-scanner.png` | Qualys Add New Virtual Scanner wizard, 1 licence available |
| 21 Nov 2026 | `2026-11-21_qualys-vm-dashboard.png` | Qualys VMDR dashboard, empty before any scan |
| 21 Nov 2026 | `2026-11-21_qualys-vm-account-active.png` | Qualys Vulnerability Management welcome page after first login |
| 21 Nov 2026 | `2026-11-21_improvmx-dns-verified.png` | ImprovMX shows MX and SPF records verified |
| 21 Nov 2026 | `2026-11-21_dns-mx-spf-improvmx.png` | Final DNS records: ImprovMX MX at priorities 10 and 20, merged SPF |
| 21 Nov 2026 | `2026-11-21_kali-passwd-and-apt-update.png` | Default password changed; `apt update` completed with no errors |
| 21 Nov 2026 | `2026-11-21_kali-boot-desktop.png` | Kali VM boots to the desktop after the disk fix |
| 21 Nov 2026 | `2026-11-21_kali-grub-boot.png` | Kali GRUB menu, first successful boot |
| 21 Nov 2026 | `2026-11-21_kali-vm-settings-disk-attached.png` | Kali VM settings: 8 GB RAM, 4 CPUs, 80 GB disk attached |

Earlier evidence items 1 to 5 (pfSense and Kali image checks, 20 Nov) are already in the folder and will be added to this table.


## Appendix A: Run 1 CVEs with KEV, EPSS and CVSS

All 77 CVEs from Run 1, sorted by CVSS, highest first. CVSS is the score OpenVAS gave the finding, copied to every CVE in it, not each CVE's NVD score. KEV and EPSS as of 24 Nov 2026. The same data, with KEV dates, ransomware use and the Metasploit flag, is in the Excel workbook.

| CVE | CVSS (scanner) | KEV | EPSS | Pctl | Port(s) | Finding |
|-----------------|---------|-----|----------|-------|--------|--------------------------------|
| CVE-2008-5305 | 10.0 | N | 0.04640 | 0.922 | 80 | TWiki < 4.2.4 Multiple XSS / Command Execution Vulnerab… |
| CVE-2008-5304 | 10.0 | N | 0.02243 | 0.840 | 80 | TWiki < 4.2.4 Multiple XSS / Command Execution Vulnerab… |
| CVE-1999-0618 | 10.0 | N | 0.01908 | 0.811 | 512 | The rexec service is running |
| CVE-2020-1938 | 9.8 | Y | 0.99270 | 0.999 | 8009 | Apache Tomcat AJP RCE Vulnerability (Ghostcat) - Active… |
| CVE-2011-2523 | 9.8 | N | 0.96184 | 0.999 | 21, 6200 | vsftpd Compromised Source Packages Backdoor Vulnerabili… |
| CVE-2004-2687 | 9.3 | N | 0.87359 | 0.998 | 3632 | DistCC RCE Vulnerability (CVE-2004-2687) |
| CVE-2026-65313 | 9.0 | N | 0.00266 | 0.224 | 5900 | VNC Brute Force Login |
| CVE-2016-7144 | 8.1 | N | 0.01270 | 0.718 | 6697 | UnrealIRCd Authentication Spoofing Vulnerability (Sep 2… |
| CVE-2012-1823 | 7.5 | Y | 0.99998 | 1.000 | 80 | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - … |
| CVE-2011-3556 | 7.5 | N | 0.76405 | 0.996 | 1099 | Java RMI Server Insecure Default Configuration RCE Vuln… |
| CVE-2012-2311 | 7.5 | N | 0.69266 | 0.994 | 80 | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - … |
| CVE-1999-0502 | 7.5 | N | 0.53338 | 0.990 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2012-2336 | 7.5 | N | 0.52085 | 0.990 | 80 | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - … |
| CVE-2012-2335 | 7.5 | N | 0.33672 | 0.985 | 80 | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - … |
| CVE-2014-9198 | 7.5 | N | 0.04193 | 0.915 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-1999-0508 | 7.5 | N | 0.03560 | 0.900 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2016-8731 | 7.5 | N | 0.02645 | 0.865 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2017-8218 | 7.5 | N | 0.02055 | 0.825 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2018-19063 | 7.5 | N | 0.01995 | 0.820 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2018-19064 | 7.5 | N | 0.01995 | 0.820 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2001-1594 | 7.5 | N | 0.01679 | 0.784 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2013-7404 | 7.5 | N | 0.01679 | 0.784 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2015-7261 | 7.5 | N | 0.01598 | 0.773 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-1999-0507 | 7.5 | N | 0.01516 | 0.762 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2020-36915 | 7.5 | N | 0.01333 | 0.730 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2018-25147 | 7.5 | N | 0.01303 | 0.724 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2018-9068 | 7.5 | N | 0.01053 | 0.666 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2018-17771 | 7.5 | N | 0.00477 | 0.444 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-1999-0501 | 7.5 | N | 0.00385 | 0.361 | 21, 2121 | FTP Brute Force Logins With Default Credentials Reporti… |
| CVE-2014-0224 | 7.4 | N | 0.95326 | 0.999 | 5432 | SSL/TLS: OpenSSL CCS Man in the Middle Security Bypass … |
| CVE-2011-1575 | 6.8 | N | 0.33341 | 0.985 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-0411 | 6.8 | N | 0.15576 | 0.970 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-2165 | 6.8 | N | 0.05156 | 0.929 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-1431 | 6.8 | N | 0.04593 | 0.922 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-1926 | 6.8 | N | 0.03999 | 0.911 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-1430 | 6.8 | N | 0.03212 | 0.889 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-1506 | 6.8 | N | 0.02471 | 0.855 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2011-1432 | 6.8 | N | 0.02283 | 0.842 | 25 | Multiple Vendors STARTTLS Implementation Plaintext Arbi… |
| CVE-2009-4898 | 6.8 | N | 0.00607 | 0.521 | 80 | TWiki Cross-Site Request Forgery Vulnerability (Sep 201… |
| CVE-1999-0497 | 6.4 | N | 0.07220 | 0.947 | 21 | Anonymous FTP Login Reporting |
| CVE-2012-6708 | 6.1 | N | 0.08632 | 0.954 | 80 | jQuery < 1.9.0 XSS Vulnerability |
| CVE-2018-20212 | 6.1 | N | 0.01586 | 0.772 | 80 | TWiki < 6.1.0 XSS Vulnerability |
| CVE-2007-2447 | 6.0 | N | 0.49759 | 0.990 | 445 | Samba 3.0.0 <= 3.0.25rc3 MS-RPC Remote Shell Command Ex… |
| CVE-2009-1339 | 6.0 | N | 0.00786 | 0.588 | 80 | TWiki CSRF Vulnerability |
| CVE-2014-3566 | 5.9 | N | 0.99999 | 1.000 | 5432 | SSL/TLS: Deprecated SSLv2 and SSLv3 Protocol Detection |
| CVE-2015-4000 | 5.9 | N | 0.99860 | 1.000 | 5432 | SSL/TLS: Report Weak Cipher Suites |
| CVE-2013-2566 | 5.9 | N | 0.84424 | 0.997 | 5432 | SSL/TLS: Report Weak Cipher Suites |
| CVE-2016-0800 | 5.9 | N | 0.82112 | 0.997 | 5432 | SSL/TLS: Deprecated SSLv2 and SSLv3 Protocol Detection |
| CVE-2015-2808 | 5.9 | N | 0.73851 | 0.995 | 5432 | SSL/TLS: Report Weak Cipher Suites |
| CVE-2014-7883 | 5.8 | N | 0.37022 | 0.986 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2003-1567 | 5.8 | N | 0.25164 | 0.981 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2005-3398 | 5.8 | N | 0.13108 | 0.966 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2004-2320 | 5.8 | N | 0.02887 | 0.877 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2004-2763 | 5.8 | N | 0.02178 | 0.835 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2008-7253 | 5.8 | N | 0.02093 | 0.828 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2010-0386 | 5.8 | N | 0.01692 | 0.786 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2009-2823 | 5.8 | N | 0.01684 | 0.785 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2007-3008 | 5.8 | N | 0.01454 | 0.752 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2006-4683 | 5.8 | N | 0.01392 | 0.742 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2012-2223 | 5.8 | N | 0.01329 | 0.729 | 80 | HTTP Debugging Methods (TRACE/TRACK) Enabled |
| CVE-2008-0149 | 5.3 | N | 0.07543 | 0.948 | 80 | phpinfo() Output Reporting (HTTP) |
| CVE-2023-49282 | 5.3 | N | 0.02203 | 0.837 | 80 | phpinfo() Output Reporting (HTTP) |
| CVE-2023-49283 | 5.3 | N | 0.02203 | 0.837 | 80 | phpinfo() Output Reporting (HTTP) |
| CVE-2024-10486 | 5.3 | N | 0.00944 | 0.635 | 80 | phpinfo() Output Reporting (HTTP) |
| CVE-2011-1473 | 5.0 | N | 0.66873 | 0.993 | 5432 | SSL/TLS: Renegotiation DoS Vulnerability (CVE-2011-1473… |
| CVE-1999-0678 | 5.0 | N | 0.31408 | 0.984 | 80 | /doc directory browsable |
| CVE-2005-0283 | 5.0 | N | 0.03070 | 0.884 | 80 | QWikiwiki directory traversal vulnerability |
| CVE-2011-5094 | 5.0 | N | 0.02666 | 0.866 | 5432 | SSL/TLS: Renegotiation DoS Vulnerability (CVE-2011-1473… |
| CVE-2015-0204 | 4.3 | N | 0.98685 | 0.999 | 5432 | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detect… |
| CVE-2012-0053 | 4.3 | N | 0.82198 | 0.997 | 80 | Apache HTTP Server httpOnly Cookie Information Disclosu… |
| CVE-2011-3389 | 4.3 | N | 0.73327 | 0.995 | 5432 | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detect… |
| CVE-2011-4969 | 4.3 | N | 0.19191 | 0.975 | 80 | jQuery < 1.6.3 XSS Vulnerability |
| CVE-2010-4480 | 4.3 | N | 0.05829 | 0.936 | 80 | phpMyAdmin error.php Cross Site Scripting Vulnerability |
| CVE-2025-3200 | 4.3 | N | 0.00370 | 0.345 | 5432 | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detect… |
| CVE-2024-41270 | 4.3 | N | 0.00308 | 0.273 | 5432 | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detect… |
| CVE-2023-41928 | 4.3 | N | 0.00133 | 0.072 | 5432 | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detect… |
| CVE-1999-0524 | 2.1 | N | 0.32154 | 0.984 | general | ICMP Timestamp Reply Information Disclosure |
