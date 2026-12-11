# ADR-006: Contain a server that cannot be patched, rather than leave it open

*Home-lab governance exercise, written to enterprise banking standards. The admin host referred to as 10.10.10.101 is Kali Linux, the lab's scanner and jump box.*

| Status | Date | Owner |
|---|---|---|
| Accepted | 6 Dec 2026 | Lanre Oluokun |

## Context

winsrv-target has 25 critical and 48 high findings, nearly all missing Windows updates. Four patch attempts over three days failed: the cumulative update installs to 100% and then rolls back, and the repair tool is blocked by a pending operation. The cause is not yet known (POA&M-002).

Meanwhile the server was in the worst possible state: unpatched **and** reachable. Preparing the patch exposed two control gaps. The pfSense egress block listed only the original target, so Windows and Ubuntu had open internet access from the day they were built, and the firewall still had its factory admin password.

Patching is the real fix, but it was not available. Something had to hold the risk in the meantime.

## Decision

Contain the server with layered controls and accept the residual risk for a fixed 30 days (RA-003), while patching continues under POA&M-002.

Two controls now, both verified:

1. **No internet access.** 10.10.10.51 added to the pfSense egress-block alias.
2. **Inbound limited to the admin box.** Windows Firewall default inbound action set to Block, and the File and Printer Sharing rules scoped to 10.10.10.101 so the scanner can still work.

Three more as the target state, in this order:

3. **Its own network segment.** A second pfSense interface and internal network (`winsrv-net`, 10.10.20.0/24), with the server moved onto it. Today `lab-net` is one flat network, so pfSense cannot filter traffic between machines on it; the Windows Firewall is doing that job instead, which puts the control on the host it is protecting.
4. **A jump box with just-in-time access.** Kali already acts as the admin box. Once the segment exists, a pfSense rule allows RDP from the jump box only, attached to a schedule so the window opens for a couple of hours when needed and closes itself.
5. **Monitoring.** Phase 1: pfSense firewall logs plus Windows Security event logs. Phase 2: a SIEM agent such as Wazuh, so blocked attempts are seen rather than merely refused.

## Consequences

**Good**
- The severe findings are no longer reachable from anywhere except one machine.
- The controls are testable, and each was tested in both directions: the allowed machine gets in, the other does not.
- The design matches how real teams handle an unpatchable system: segment it, restrict who can reach it, watch it, and keep a dated plan to fix it.

**Bad, and accepted**
- **The containment is what blocks the patch.** With no internet access, Windows Update cannot download anything; it now fails with "update files are missing". Patching has to be done by copying the package in by hand. This is a deliberate trade, not an oversight.
- Controls 3 to 5 are not built yet, so the current protection rests on the host firewall and the pfSense egress block.
- Containment hides the problem from the network but not from the host. The findings are still there. The acceptance is time-limited for exactly that reason.

**Neutral**
- The host firewall change narrows the File and Printer Sharing rules to one address. Any future scanner would have to be added to that scope, or the credentialed scan will silently fail. Worth remembering, because a scan that cannot log in looks like a clean server.

## Options rejected

- **Leave it open until patching works.** Rejected: four failures over three days, with no end in sight, is not a waiting period, it is an open risk.
- **Remove the server from the lab.** Rejected: it is the strongest finding in the credentialed work, and patching a Windows server is ordinary work in the banking environments this lab is modelled on.
- **Allow internet access only to Microsoft's addresses.** Rejected: Windows Update runs on content-delivery networks with changing addresses, and a pfSense alias cannot hold wildcard hostnames. A rule wide enough to work would be close to open access.
- **Rebuild the server from a current image.** The right answer in production, and still the fallback if POA&M-002 fails. Rejected for now because a failed patch that gets diagnosed is more useful than a rebuild that hides the problem.

## Framework mapping

- **NIST CSF 2.0:** PR.IR-01 (network protection), PR.AA-05 (access permissions), DE.CM-01 (network monitoring), GV.RM-06.
- **NIST SP 800-53 Rev. 5:** SC-7 (Boundary Protection), SC-7(5) (deny by default), AC-17 (Remote Access), AC-2(11) (conditions for use), SI-4 (System Monitoring), RA-7.
- **CIS Controls v8:** 12.2 (secure network architecture), 4.4 (host firewall deny by default), 13.1 (network monitoring).
- **ISO/IEC 27001:2022:** A.8.20, A.8.22 (segregation of networks), A.8.16 (monitoring).

---

## Outcome, 10 December 2026 — containment held, the asset was retired

This ADR chose containment over patching for a host that would not take its updates, and set out a target state of network segmentation, a jump box with just-in-time access, and monitoring.

**The containment worked.** From 6 December to 10 December the egress block and the inbound restriction held, both verified by test rather than assertion, and both failed their first test before being fixed and re-verified. No condition of RA-003 was breached.

**The patch never landed.** Six attempts, the last using the offline route this ADR anticipated — the package copied in from the admin host so the egress block never had to be lifted. The build number never moved off 20348.587.

**The decision taken on 10 December was to retire the asset rather than continue.** That supersedes the target state in this ADR: there is no longer a server to segment, no jump box to build for it, and nothing on that address to monitor.

### What stands

The reasoning in this ADR is not withdrawn. Containment was the right call for a host that could not be patched and could not be deleted yet, and the trade-off it names — *the same controls that contain the risk are what stop Windows Update working* — was borne out exactly. The offline patch route was the correct way to respect that trade-off rather than break it.

### What the follow-on work exposed

One element of the target state turns out to matter more than this ADR gave it credit for. The containment depends on pfSense, and on 10 December a test confirmed that **pfSense's own management interface is reachable from any host on `lab-net`** — see the finding under R-15 in the [risk register](../../governance/RISK-REGISTER.md).

So the containment described here was enforced by a device that the contained host could have reached and reconfigured. That does not invalidate the controls, which were real and tested, but it does mean this ADR understated its own dependency. A containment architecture is only as strong as the administrative isolation of the thing enforcing it. That is the lesson to carry into the next design, and it is why the jump-box element of the target state should survive into any future lab even though this particular server is gone.
