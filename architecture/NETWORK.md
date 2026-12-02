# Lab network

```mermaid
flowchart LR
    internet((Internet))
    subgraph host["Host PC: VirtualBox 7.2.22"]
        nat["VirtualBox NAT"]
        subgraph labnet["lab-net 10.10.10.0/24 (internal only)"]
            pf["pfSense 2.7.2<br/>10.10.10.1<br/>firewall, DHCP"]
            kali["Kali Linux<br/>10.10.10.101<br/>OpenVAS, Nessus"]
            qualys["Qualys scanner<br/>10.10.10.102"]
            ms2["Metasploitable 2<br/>10.10.10.100<br/>target"]
            ubu["Ubuntu Server<br/>planned target"]
            win["Windows Server<br/>planned target"]
        end
    end
    internet --- nat --- pf
    pf --- kali
    pf --- qualys
    pf --- ms2
    pf -.- ubu
    pf -.- win
    kali -- scans --> ms2
    qualys -- scans --> ms2
    qualys -.->|"results to Qualys cloud (allowed out)"| pf
    ms2 --x|"outbound blocked"| pf
```

| Rule | Why |
|---|---|
| Targets sit only on `lab-net`, an internal VirtualBox network | The deliberately weak server must never be reachable from outside |
| pfSense blocks all outbound traffic from the targets | If a target were taken over, it could not reach the internet. *Gap found 2 Dec 2026: only Metasploitable was in the block list; Ubuntu and Windows being added (F-1)* |
| The Qualys appliance may reach the Qualys cloud | It needs to upload results and download signatures |
| One scanner runs at a time | The host crashes above about 10 virtual CPUs |

Dashed lines are planned targets for the credentialed scans.
