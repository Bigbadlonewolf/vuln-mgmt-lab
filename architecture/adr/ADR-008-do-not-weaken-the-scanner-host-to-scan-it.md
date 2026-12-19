# ADR-008: Do not weaken the scanner host in order to scan it

**Status:** Accepted
**Date:** 18 December 2026
**Decision owner:** Lanre Oluokun

## Context

POL-001 puts the lab's own infrastructure in scope: the scanners and the firewall are assets like any other. Until December they had never been scanned. Run 6 (Nessus, 12 Dec) and Run 7 (OpenVAS, 18 Dec) closed the non-credentialed half of that gap. Run 8 was to be the credentialed half, against the same two hosts.

It cannot be run as designed, and the reason is worth more than the scan.

**10.10.10.101, the Kali scanner host.** A credentialed scan needs a login service. Kali has none exposed. Checked on 18 Dec:

```
$ ss -tlnp | grep -v 127.0.0.1
State  Recv-Q Send-Q  Local Address:Port   Peer Address:Port
LISTEN 0      200     [::1]:5432           [::]:*
LISTEN 0      100     [::1]:1883           [::]:*
```

Two listeners, both on IPv6 loopback: PostgreSQL and the MQTT broker that `ospd-openvas` uses. Nothing is bound to `0.0.0.0` or to `10.10.10.101`. There is no `sshd`. A credentialed scan of this host would require starting one.

**10.10.10.102, the Qualys scanner appliance.** A sealed vendor image. Its console offers network setup, proxy, reset, shutdown and reboot, and nothing else. There is no general-purpose shell and no account to authenticate with.

## Decision

**Run 8 is closed as not applicable.** No credentialed scan of the lab's scanner infrastructure will be performed under the current design.

`sshd` will not be enabled on 10.10.10.101 for the purpose of scanning it.

## Options considered

| Option | What it buys | What it costs |
|---|---|---|
| **Enable `sshd` on Kali, run Run 8** | A credentialed inventory of the scanner host | Opens a remote login service on the host that runs all three scanners, holds the gvmd database, and stores every scan result and credential in the programme |
| **Run 8 as a partial, Kali only after enabling SSH; skip the appliance** | Half the comparison | Same cost as above, for half the value |
| **Close Run 8 as not applicable** (chosen) | The limitation is recorded and reasoned | No credentialed view of the infrastructure hosts |

## Rationale

The lab already has this decision on record in another form. [ADR-007](ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md) moved the firewall's administration off the network it polices, because a control that can be reached from what it contains is not a control. R-15 was the only risk in the register rated outside appetite, and closing it meant accepting that the firewall became harder to scan.

Enabling SSH on the scanner host to assess the scanner host is the same trade in reverse: it would create the exposure in order to measure the absence of exposure. The host currently has no network attack surface at all. Opening one to confirm that would make the finding false.

The appliance needs no argument. There is nothing to log in to.

## Consequences

**Good**

- The scanner host keeps a measured network attack surface of zero, verified by Run 7 and by `ss` on the host itself.
- The limitation is stated rather than hidden behind an empty report.
- No new credential, service or firewall exception is introduced to serve a scan.

**Bad, and accepted**

- There is no credentialed software inventory of 10.10.10.101 from OpenVAS. The nearest equivalent is Nessus Run 6, which authenticated to the same host on 12 Dec and returned 65 findings, all but one group informational. That is a different scanner with a different plugin set, so it is indicative, not a controlled comparison.
- There is no view of 10.10.10.102 beyond what the network shows. Patch level, installed software and configuration of the appliance are unknown and will stay unknown. Any finding on it is therefore network-observable only — which is what Run 7's single result is.
- If the appliance carries a vulnerability that only a local check would reveal, this programme will not find it. That is a scope limit of the design, not an oversight.

**Neutral**

- The decision is specific to the current topology. If a host on lab-net ever needs a login service for its own reasons, a credentialed scan of it becomes available at no extra cost, and Run 8 can be reopened.

## Review trigger

Revisit if any infrastructure host gains a listening login service for an operational reason, or if the Qualys appliance is replaced by one with an administrative API or shell.
