# ADR-007: Move the firewall's admin interface off the network it protects

*Home-lab governance exercise, written to enterprise banking standards. The admin host referred to as 10.10.10.101 is Kali Linux, the lab's scanner and jump box.*

| Status | Date | Owner |
|---|---|---|
| Accepted | 11 Dec 2026 | Lanre Oluokun |

## Context

The pfSense admin page was served on `lab-net`, the same network as the machines pfSense polices. Any host on that network could open `https://10.10.10.1` and log in.

That was tested on 10 December from Metasploitable. Ports 443 and 80 both answered. The test was written to clear the concern and instead confirmed it ([evidence](../../evidence/2026-12-10_metasploitable-reaches-pfsense-admin-443-80.png)). It is recorded as R-15, the only risk in the register outside appetite.

Why it mattered more than an open port usually does. The pfSense egress block is the control that makes every risk acceptance in this lab safe: the targets are deliberately weak, and what keeps that tolerable is that they cannot reach the internet. A host that can reach the admin page can delete that rule. So the control depended on the good behaviour of the assets it was controlling.

The chain, in one line:

> foothold on a lab host → pfSense admin page on 10.10.10.1 → log in → delete the egress block → the weak host reaches the internet → every acceptance condition fails.

Changing the admin password on 5 December (CONTROL-DEPENDENCY action 1) made the chain shorter. It did not cut it. An attacker on `ubuntu-target` holds the `scansvc` account with `(ALL : ALL) ALL` sudo (R-06) and can read every file on that host, so a password stored or reused anywhere on it is not a control. Authentication and reachability are different layers, and only one of them had been addressed.

Four options were considered:

| Option | What it does | Why not |
|---|---|---|
| Block rule, Kali still permitted | Closes the path from the targets | Makes Kali a single point of failure. Defensible as a jump-host pattern, but a narrowing rather than a closure |
| Block rule, everything blocked | Closes it from the network | Admin only from the VirtualBox console. Likely to be quietly reversed the first time it is inconvenient |
| **Separate management interface** | Removes the path rather than filtering it | **Chosen** |
| Accept, with the password as the control | No work | Rests on the same control class that failed on 2 December |

## Decision

Give pfSense a third network adapter on a VirtualBox host-only network and serve the admin interface there.

```
WAN   em0   DHCP 10.0.2.15/24      VirtualBox NAT
LAN   em1   10.10.10.1/24          lab-net - targets and scanners
MGMT  em2   192.168.56.10/24       host-only - Windows host only
```

Three changes, in this order, each verified before the next:

1. **MGMT interface added.** Adapter 3 attached to the VirtualBox host-only adapter, assigned as OPT1, renamed MGMT, static `192.168.56.10/24`, no gateway, no DHCP server. A pass rule on MGMT permits `MGMT subnets` to `This Firewall (self)` on a port alias holding 22, 80 and 443.
2. **LAN admin access blocked.** A block rule at the top of the LAN ruleset: `LAN subnets` to `This Firewall (self)`, same port alias, logged.
3. **Anti-lockout rule disabled.** pfSense's built-in anti-lockout rule permits any LAN host to reach the admin ports and is evaluated before every user rule. Until it is off, the block rule in step 2 does nothing.

Two details that look like style choices and are not:

**The block destination is `This Firewall (self)`, not `LAN address`.** pfSense is the lab's default gateway and has a directly connected route to `192.168.56.0/24`. A rule naming only the LAN address would have let a lab host route straight to the new management address, and the move would have achieved nothing.

**The management network has no lab VM attached to it.** The path is not filtered, it does not exist. That is the difference between this and the block-rule options.

## Consequences

**Good**

- No host on `lab-net` can reach the control plane on 22, 80 or 443. Verified from both remaining hosts, not inferred.
- The firewall still has a working admin GUI, from the Windows host at `https://192.168.56.10`.
- This is the out-of-band management pattern real networks use. It answers "did you fix the class of problem", not just "did you fix the finding".
- It partly realises the second-interface design named but never built in [ADR-006](ADR-006-contain-a-server-that-cannot-be-patched.md), target state 3 — applied to the control plane instead of to a target.

**Bad, and accepted**

- **Anti-lockout is off.** If a future rule change goes wrong there is no safety net. Recovery is the VirtualBox console: option 8 (Shell), `pfctl -d`, fix, `pfctl -e`. That path was confirmed available before anti-lockout was disabled.
- **Management now depends on the VirtualBox host-only adapter.** If that adapter is removed or disabled in Windows, the GUI is unreachable and the console is the only way in.
- **The Windows host is now part of the management path.** [SSP-LITE](../../governance/SSP-LITE.md) records the host PC as outside the system boundary. It still is for the targets, but it is now the only admin station for the firewall. The boundary section has been updated to say so. In a real organisation that host would need its own hardening standard; here it is a documented limitation, not a solved problem.
- **Kali lost its admin route to the firewall.** The verification criterion in [CONTROL-DEPENDENCY](../../governance/CONTROL-DEPENDENCY.md) action 3 said *"Kali still reaches the page"*. That criterion was wrong — it assumed a block rule with an exception, not a moved interface — and has been corrected rather than quietly met.

**Neutral**

- Scanning `10.10.10.1` from Kali will now report 22, 80 and 443 filtered. That is the expected result and makes better evidence than a screenshot: a third-party scanner confirming the control plane is unreachable from the lab network.
- DNS and DHCP are unaffected. The block covers TCP 22, 80 and 443 only, so UDP 53 and DHCP still pass. Confirmed after the change ([evidence](../../evidence/2026-12-11_kali-dns-working-after-change.png)).

## What went wrong during the build

Recorded because the repo records failed tests elsewhere and a clean account would be a false one.

1. **The management address was set on WAN by mistake.** At the console's interface-selection prompt, WAN was chosen instead of OPT1, which replaced the NAT DHCP client with a static `192.168.56.10/24` and cut the firewall's upstream ([evidence](../../evidence/2026-12-11_pfsense-wan-address-set-in-error.png), [banner](../../evidence/2026-12-11_pfsense-banner-wan-wrong-opt1-unset.png)). Caught by reading the console banner, which names each interface and its address. Reverted by setting WAN back to DHCP ([evidence](../../evidence/2026-12-11_pfsense-wan-restored-to-dhcp.png)).
2. **`em2` showed `(down)` before the interface was enabled** ([evidence](../../evidence/2026-12-11_pfsense-interface-list-em2-down.png)). A newly assigned optional interface stays disabled until it is enabled in the GUI. Ticking **Enable interface** brought it up.

Neither reached production state, because every step was verified before the next one was made and the LAN path was kept open until the MGMT path was proven working.
