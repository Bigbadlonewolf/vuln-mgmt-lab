# RA-001 — Risk Acceptance: Deliberately Vulnerable Training Apps

| Field | Value |
|---|---|
| ID | RA-001 |
| Issue | #7, Deliberately vulnerable apps (Mutillidae, DVWA); amended 26 Nov 2026 to add PHP-CGI argument injection, CVE-2012-1823 (issue #5, ticket VT-010) |
| Asset | Metasploitable 2, `10.10.10.100`, lab network `lab-net` |
| Found by | OpenVAS Run 1 (NC-OpenVAS-MS2), 24 Nov 2026 |
| Policy tier without acceptance | P1, fix within 7 days |
| Treatment | **Accept** |
| Risk owner | Lanre Oluokun |
| Approver | Lanre Oluokun (see limitation below) |
| Accepted on | 26 Nov 2026 |
| Review by | ~~22 Feb 2027~~ — not reached |
| Status | **CLOSED 10 Dec 2026 — asset decommissioned** |
| Closure reason | The accepted risks were properties of Metasploitable 2. The host was removed from the lab on 10 Dec 2026, so the risks are treated by **Avoid**, not by acceptance. See [POA&M-001 M3](POAM-001_eol-os_metasploitable2.md) |

## Bottom line

The training apps stay vulnerable on purpose. They are the targets the scanners are tested against, so fixing them would defeat the lab. The risk is accepted for 90 days because the host cannot reach the internet and holds no real data.

## Risk

Mutillidae and DVWA expose file inclusion, path traversal and injection flaws by design. On a reachable network, anyone could use them to run code on the host and move to other machines.

## Why it is accepted

- The apps exist to be scanned and attacked. Removing them removes the lab's purpose.
- The host holds no real or personal data.
- The cost of exposure is limited to a lab VM that can be restored from a snapshot.

No dollar loss is estimated: the asset has no business value and no data, so a FAIR estimate would be zero by construction.

## Amendment 1 (26 Nov 2026): PHP-CGI, CVE-2012-1823

- **What:** PHP-CGI argument injection. In CISA KEV. Exploited by OpenVAS in Run 1. Policy tier without acceptance: P1, due 1 Dec 2026.
- **Fix tried:** `chmod -x` on `/usr/lib/cgi-bin/php5` (VT-010). The exploit request then failed (HTTP 500), but DVWA also returned 500: the training apps run their PHP through the same CGI binary. The change was rolled back the same evening (`chmod 755`); DVWA returned 302 to its login page.
- **Decision:** Accept under this RA, on the same conditions. Removing PHP-CGI removes the training apps, which is what this RA exists to keep.
- **Why a KEV item can be accepted here:** KEV means attackers use it in the wild. The exposure here is limited to `lab-net`, with outbound traffic blocked at pfSense and no real data on the host.
- **Better fix, not yet done:** an Apache rewrite rule that refuses query strings starting with `-` would block the attack and keep the apps running. Planned when it can be applied over SSH. If applied and proven, this amendment closes.
- **Evidence:** `2026-11-26_ms2-vt010-php-cgi-chmod.png`, `2026-11-26_kali-vt010-dvwa-broken-500.png`, `2026-11-26_kali-vt010-dvwa-restored-302.png`.

## Amendment 2 (27 Nov 2026): msfadmin keeps its default password

- **What:** The Linux account msfadmin keeps the published default password msfadmin (found by OpenVAS Run 1b over FTP 2121).
- **Why:** It is the operator's console and SSH login for the lab.
- **Limits:** Blocked from FTP through `/etc/ftpusers` (proved: FTP 530 on 27 Nov). Other default accounts (service, user, postgres) are locked, not accepted.
- **Residual:** Anyone on `lab-net` can still log in over SSH as msfadmin. Covered by the conditions below.

## Conditions (acceptance is void if any fails)

1. The host stays on the internal network `lab-net` only. Never NAT or bridged.
2. pfSense blocks all outbound traffic from `10.10.10.100`. Rule `easyrule block lan 10.10.10.100`, verified 23 Nov 2026: `ping -c 3 8.8.8.8` from the host returned 0 of 3.
3. No real or personal data is placed on the host.
4. The host is never exposed to the home network or the internet.

## Compensating controls

| Control | Evidence |
|---|---|
| Network isolation: internal network only | VirtualBox Adapter 1 = Internal Network `lab-net` |
| Egress block at the firewall | pfSense rule; before/after ping screenshot, 23 Nov 2026 |
| Restore point | VirtualBox snapshot |

## Triggers for early review

- Any condition above fails.
- The host is moved, re-imaged, or given a new network adapter.
- A scan shows the host reaching the internet.

## Framework mapping

- **NIST CSF 2.0:** ID.RA-06 (risk responses chosen, tracked and communicated); GV.RM (risk management strategy).
- **NIST SP 800-53 Rev. 5:** RA-7 (Risk Response), SC-7 (Boundary Protection).
- **NIST IR 8286:** recorded as an accepted risk in the register, with owner and review date.

## Limitation

In a one-person lab the risk owner and approver are the same person. In an organisation these roles are separate, and the approver would sit at the level that owns the risk appetite. This is stated so the document is not read as showing segregation of duties.

## Sign-off

Risk owner: Lanre Oluokun   Date: 27 Nov 2026

Approver: Lanre Oluokun   Date: 27 Nov 2026

*Signed electronically by typing the name above. Owner and approver are the same person in this one-person lab; see the limitation above.*
