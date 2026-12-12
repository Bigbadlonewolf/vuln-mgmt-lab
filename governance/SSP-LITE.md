# System security plan (lite)

## System

| Field | Value |
|---|---|
| Name | Vulnerability Management Lab |
| Purpose | Practise and prove a full scan, rank, fix, verify cycle |
| Owner | Lanre Oluokun |
| Data held | None real. Training data only |
| Impact level | Low (no real data, no business service) |

## Boundary

Everything on the internal VirtualBox network `lab-net` (10.10.10.0/24), plus the pfSense firewall that joins it to the host's NAT network. The host PC and the internet are outside the boundary. pfSense blocks all outbound traffic from the targets. **Gap found 2 Dec 2026:** the block covered only Metasploitable (10.10.10.100), so Ubuntu and Windows could reach the internet. **Fixed and verified 6 Dec 2026** for all three (see [credentialed scans, F-1](../scans/credentialed/README.md#a-control-gap-found-while-preparing-the-patch)).

**Boundary change, 11 Dec 2026.** The system now has a second network. pfSense has a third interface, `MGMT` at `192.168.56.10/24`, on a VirtualBox host-only adapter with no lab VM attached to it. The firewall's admin interface is served there and nowhere else; `lab-net` is blocked from the firewall's admin ports ([ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md), closes [R-15](RISK-REGISTER.md)).

This changes where the boundary sits, and the change is not purely an improvement. The host PC remains outside the boundary for the targets, but it is now the **only** administrative station for the firewall — the control that every other control in this lab rests on. In a real organisation that host would fall inside the boundary and need its own hardening standard, patching schedule and access control. Here it has none of those, and the limitation is recorded rather than solved. The second route in is the VirtualBox console, which is also the recovery path now that the anti-lockout rule is disabled.

## Inventory

| System | Role | Address | OS | Status |
|---|---|---|---|---|
| pfSense 2.9.2 | Firewall, DHCP (.100 to .200), egress block | LAN 10.10.10.1 · **MGMT 192.168.56.10** · WAN DHCP | FreeBSD 16.0-CURRENT | Running; **upgraded 10 Dec 2026** from 2.8.1 ([before](../evidence/2026-12-10_pfsense-2-8-1-before-upgrade-2-9-2-available.png), [after](../evidence/2026-12-10_pfsense-2-9-2-after-upgrade-freebsd16.png)). **Third interface added 11 Dec 2026** for out-of-band administration; admin unreachable from `lab-net` ([ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md), [banner](../evidence/2026-12-11_pfsense-banner-three-interfaces-final.png)). This row previously read *pfSense 2.7.2*, which was wrong before the upgrade as well — see [the correction](REMEDIATION-REGISTER.md#correction-to-the-record) |
| Kali Linux 2026.3 | OpenVAS and Nessus scanner, admin box | 10.10.10.101 | Debian-based | Running |
| Qualys CE scanner appliance | Qualys scanner | 10.10.10.102 | Vendor appliance | Running when scanning |
| ~~Metasploitable 2~~ | Target | 10.10.10.100 | Ubuntu 8.04 (end of life) | **DECOMMISSIONED 10 Dec 2026**, 21 days early. VM removed from VirtualBox (files retained 90 days); [nmap confirms host down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png). Closes RA-001, R-02, R-05, R-09 |
| Ubuntu Server 26.04.1 | Target, Payments (simulated) | 10.10.10.50 (fixed) | Ubuntu 26.04.1 | Running; credentialed scan done 30 Nov 2026 |
| ~~Windows Server 2022 **Standard Evaluation**~~ | Target, Retail Banking (simulated) | 10.10.10.51 (fixed) | Windows Server 2022, build 20348.587 (Feb 2022) | **DECOMMISSIONED 10 Dec 2026** after six failed patch attempts; [nmap confirms host down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png). Final credentialed scan run before removal (POA&M-002 M4). Closes RA-003 and R-16. Note: this was an **evaluation** edition, a lab artifact rather than a licensed install |
| Host PC | Runs VirtualBox 7.2.22; **from 11 Dec 2026, the firewall's only admin station** | Outside boundary for targets · 192.168.56.1 on the management network | Windows | i7-8700, 64 GB memory. Not hardened, not patched to a schedule, no access control of its own — see the boundary note above |

## Network services on the target after the fixes

22 SSH, 23 Telnet, 25 SMTP, 80 HTTP, 139/445 SMB, 2121 FTP, 3306 MySQL, 5432 PostgreSQL, 5900 VNC, 6000 X11, 8180 Tomcat. AJP 8009 listens on localhost only. Source: `netstat` 26 Nov 2026 and Nessus Run 3c.

## Accounts with privileged access

| Account | Where | Purpose | Control |
|---|---|---|---|
| msfadmin | Target | Operator login | Default password kept (RA-001 amendment 2); blocked from FTP |
| scansvc | Target | Credentialed scanning | Full sudo; unique lab-only password; blocked from FTP |
| admin | pfSense | Firewall admin | Factory default until 5 Dec 2026; **password changed 5 Dec 2026, verified 6 Dec 2026** — dashboard shows no default-password warning ([screenshot](../evidence/2026-12-06_pfsense-dashboard-no-default-password-warning.png)) |

## Continuous monitoring

| Activity | How often |
|---|---|
| Non-credentialed scan, all three scanners | After every change, and monthly |
| Credentialed scan, all three scanners | Monthly, once set up |
| CISA KEV and EPSS check of open findings | Weekly |
| Review of risk acceptances | By each review date (90 days maximum) |
| POA&M milestone check | At each milestone date |

## Related records

[POL-001](POL-001_vulnerability-remediation-standard.md) · [Risk register](RISK-REGISTER.md) · [Control mapping](CONTROL-MAPPING.md) · [Remediation register](REMEDIATION-REGISTER.md) · [Threat model](../architecture/THREAT-MODEL-STRIDE.md)
