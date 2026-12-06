# Control dependency review: what every risk decision rests on

As of 2 Dec 2026. Owner: Lanre Oluokun (all roles; see R-07).

## Bottom line

Every risk acceptance in this lab relies on the same control: the pfSense firewall. On 2 Dec 2026 that control turned out weaker than the acceptances assumed. Its egress block covered one host, not the network (R-13), and its admin password was still the factory default (R-14). The accepted risks also give an attacker a foothold on the network the firewall's admin page is served on. So the risks I accepted could be used to switch off the control that made accepting them safe. Until R-14 is fixed and the test below passes, the acceptances rest on an unproven control.

## Situation

Five signed decisions keep known weaknesses open: RA-001, its two amendments, RA-002, and the interim window in POA&M-001. Each one is safe only because the target is isolated and cannot reach the internet.

## Complication

When you list what each decision depends on, one control carries all of them.

| Decision | What it keeps open | Network isolation (VirtualBox `lab-net`) | pfSense egress block | pfSense admin credential |
|---|---|---|---|---|
| RA-001 | Training apps (DVWA, Mutillidae, TWiki) | Required | Required | Assumed, not stated |
| RA-001 A1 | PHP-CGI, CVE-2012-1823 (KEV) | Required | Required | Assumed, not stated |
| RA-001 A2 | `msfadmin` default password | Required | Required | Assumed, not stated |
| RA-002 | Legacy SSH algorithms | Required | Required | Assumed, not stated |
| POA&M-001 interim | End-of-life OS, 1 to 31 Dec 2026 | Required | Required | Assumed, not stated |

Two findings from 2 Dec 2026 hit that shared control:

1. **The block was per host, not per network (R-13).** `easyrule block lan 10.10.10.100` protected Metasploitable only. Ubuntu (the simulated Payments host) and Windows joined later with internet access. The acceptances held for Metasploitable, but the control had no default-deny design, so each new host was exposed until someone remembered to add it.
2. **The firewall admin password was the factory default (R-14).** The pfSense web page is served on `lab-net` at `https://10.10.10.1` (Kali reached it on 25 Nov). pfSense's anti-lockout rule lets any LAN host reach that page, and it is evaluated before user rules (likely; to be proven by the test below).

Together they form a chain:

> Accepted PHP-CGI flaw or `msfadmin` default login → shell on Metasploitable → pfSense admin page on 10.10.10.1 → factory-default login → delete the egress block → Metasploitable reaches the internet → every condition of RA-001 fails.

Each link was rated on its own. Nobody, me included, had rated the chain.

## Question

Can the acceptances still stand, and what stops this happening again?

## Answer

| # | Action | Proof it worked | Due |
|---|---|---|---|
| 1 | Change the pfSense admin password (F-2) | Screenshot: default-password warning gone | **Done 5 Dec 2026**; screenshot due 13 Dec 2026 |
| 2 | Test whether a target can reach the admin page. From Metasploitable: `nc -zv -w 3 10.10.10.1 443` | Before/after output. Pass = connection refused or timed out | With 1 |
| 3 | If 2 connects, add a block rule (targets → 10.10.10.1 ports 80, 443, 22) above the anti-lockout rule, or move the admin page to a management interface | Repeat test 2: no connection. Kali still reaches the page | With 1 |
| 4 | Replace host rules with one subnet rule: block `lab-net` targets to any outside address, allow only the scanners' update traffic | `ping -c 3 8.8.8.8` fails from .100, .50 and .51 | **Partly done 6 Dec 2026**: all three hosts are now in the block list and the block is proven from .51. Still a per-host list, not the default-deny subnet rule, so a fourth target would again be exposed until someone remembers. Subnet rule still open |
| 5 | Add a fifth condition to RA-001 and RA-002: "pfSense admin credential is not a default, and targets cannot reach the pfSense admin interface" | Amended RA files, re-signed | After 1–3 |
| 6 | Add a trigger to every acceptance: "Re-check this acceptance when any shared compensating control changes or fails" | Amended RA files | After 1–3 |

**Interim position (2 Dec 2026 until action 3 passes):** the acceptances stay active. The only route to the firewall is from a host already on `lab-net`, and no host on `lab-net` holds real data. That is a decision I am making, not a fact I have proved, and it is recorded here so it can be challenged.

## Update, 6 Dec 2026

The credential link in the chain is broken: the pfSense password is no longer the factory default (action 1), and the egress block now covers all three targets, proven from the Windows host by a raw-address test (action 4, in part).

**The network link is still untested.** Nobody has yet run action 2, which asks whether a target can reach the firewall's admin page at all. Until that test runs, the chain is shorter but not cut: an attacker with a foothold could still reach the login page, and would now need a password instead of a published default. That is a real improvement, not a closure.

**Also still open:** action 4's proper form. The block is a list of three addresses, not a default-deny rule for the subnet, so the original failure mode remains. A fourth target added tomorrow would have internet access until someone remembered to add it. The build checklist is a reminder, not a control.

Actions 5 and 6, amending RA-001 and RA-002 with the extra condition and the re-check trigger, are unchanged and still due after action 3.

## The lesson for a real organisation

A compensating control that sits under several risk acceptances is a single point of failure. It needs its own owner, its own monitoring and its own tests, at least as strict as the risks it covers. Review each acceptance on its own and you miss this. You only see it when you line the acceptances up against the controls they share.

## Framework mapping

- **NIST CSF 2.0:** GV.RM-03 (risk management activities feed into enterprise risk), ID.RA-04 (impacts and likelihoods identified), ID.RA-06 (risk responses chosen and tracked), ID.IM-02 (improvements found through testing).
- **NIST SP 800-53 Rev. 5:** CA-7 (continuous monitoring of controls), SC-7 (boundary protection), IA-5(1) (no default authenticators), RA-3 (risk assessment covers dependencies).
- **NIST IR 8286:** shared-control dependency recorded in the risk register (R-13, R-14) and linked to the accepted risks it supports.
