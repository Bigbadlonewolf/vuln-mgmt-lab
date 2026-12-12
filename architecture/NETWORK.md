# Lab network

As of 11 December 2026.

```mermaid
flowchart LR
    internet((Internet))
    subgraph host["Host PC: VirtualBox 7.2.22"]
        nat["VirtualBox NAT"]
        admin["Windows host<br/>192.168.56.1<br/>firewall admin station"]
        subgraph mgmtnet["mgmt 192.168.56.0/24 (host-only, no lab VM attached)"]
            pfm["pfSense MGMT<br/>192.168.56.10<br/>admin interface only"]
        end
        subgraph labnet["lab-net 10.10.10.0/24 (internal only)"]
            pf["pfSense LAN<br/>10.10.10.1<br/>firewall, DHCP"]
            kali["Kali Linux<br/>10.10.10.101<br/>OpenVAS, Nessus, admin box"]
            qualys["Qualys CE appliance<br/>10.10.10.102"]
            ubu["ubuntu-target<br/>10.10.10.50<br/>target, Payments (simulated)"]
        end
    end
    internet --- nat --- pf
    pf --- kali
    pf --- qualys
    pf --- ubu
    pfm === pf
    admin -- "https admin" --> pfm
    kali -- scans --> ubu
    qualys -.->|"results to Qualys cloud (allowed out)"| pf
    ubu --x|"outbound blocked"| pf
    kali --x|"admin blocked 11 Dec 2026"| pf
    ubu --x|"admin blocked 11 Dec 2026"| pf
```

`pfSense MGMT` and `pfSense LAN` are the same firewall. The double line between them marks two interfaces on one machine, not a link between two devices.

## Rules

| Rule | Why |
|---|---|
| Targets sit only on `lab-net`, an internal VirtualBox network | A deliberately weak server must never be reachable from outside |
| pfSense blocks all outbound traffic from the targets | If a target were taken over, it could not reach the internet. *Gap found 2 Dec 2026: only Metasploitable was in the block list. Fixed and verified 6 Dec 2026 for all three hosts. Still a list of addresses rather than a default-deny subnet rule — [CONTROL-DEPENDENCY action 4](../governance/CONTROL-DEPENDENCY.md)* |
| **The firewall's admin interface is on its own network** | Added 11 Dec 2026. No host on `lab-net` can reach the control plane on 22, 80 or 443, so a compromised lab host cannot switch the egress block off. [ADR-007](adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md), closes [R-15](../governance/RISK-REGISTER.md) |
| The Qualys appliance may reach the Qualys cloud | It needs to upload results and download signatures |
| One scanner runs at a time | The host crashes above about 10 virtual CPUs |

## Interfaces

| Interface | NIC | Address | Attached to | Purpose |
|---|---|---|---|---|
| WAN | em0 | DHCP, 10.0.2.15/24 | VirtualBox NAT | Upstream for updates |
| LAN | em1 | 10.10.10.1/24 | Internal network `lab-net` | Gateway and DHCP (.100 to .200) for the lab |
| MGMT | em2 | 192.168.56.10/24 | VirtualBox host-only adapter | Firewall administration. No gateway, no DHCP server |

## No longer on the network

| System | Address | Removed |
|---|---|---|
| Metasploitable 2 | 10.10.10.100 | 10 Dec 2026, 21 days early. Closed RA-001, R-01, R-02, R-03, R-05, R-09 |
| winsrv-target | 10.10.10.51 | 10 Dec 2026, after six failed patch attempts. Closed RA-003, R-16 |

Both were drawn as live nodes on this diagram until 11 Dec 2026. [nmap confirms both hosts down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png).
