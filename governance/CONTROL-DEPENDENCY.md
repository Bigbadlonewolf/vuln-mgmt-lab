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
| 1 | Change the pfSense admin password (F-2) | Screenshot: default-password warning gone | **CLOSED 6 Dec 2026.** Password changed 5 Dec; [evidence](../evidence/2026-12-06_pfsense-dashboard-no-default-password-warning.png) filed 6 Dec, 7 days early |
| 2 | Test whether a target can reach the admin page. From Metasploitable: `nc -zv -w 3 10.10.10.1 443` | Before/after output. Pass = connection refused or timed out | **RUN 10 Dec 2026 — FAILED.** Ports 443 and 80 both returned open ([evidence](../evidence/2026-12-10_metasploitable-reaches-pfsense-admin-443-80.png)). The test confirmed the gap rather than clearing it. Run from Metasploitable hours before it was decommissioned; the same path exists from ubuntu-target at `10.10.10.50` |
| 3 | If 2 connects, add a block rule (targets → 10.10.10.1 ports 80, 443, 22) above the anti-lockout rule, or move the admin page to a management interface | ~~Repeat test 2: no connection. Kali still reaches the page~~ → **corrected 11 Dec 2026:** repeat test 2 from every host on `lab-net`, Kali included: no connection. The admin page is reachable from the management network only | **CLOSED 11 Dec 2026, six days early.** Taken by the second option on this line — the admin page moved to a dedicated interface ([ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md)). Verified from [ubuntu-target](../evidence/2026-12-11_ubuntu-target-blocked-from-pfsense-admin.png) and [Kali](../evidence/2026-12-11_kali-blocked-from-pfsense-admin.png); admin [served from MGMT](../evidence/2026-12-11_pfsense-login-served-from-mgmt-interface.png). [R-15](RISK-REGISTER.md) closed |
| 4 | Replace host rules with one subnet rule: block `lab-net` targets to any outside address, allow only the scanners' update traffic | `ping -c 3 8.8.8.8` fails from .100, .50 and .51 | **Partly done 6 Dec 2026**: all three hosts are now in the block list and the block is proven from .51. Still a per-host list, not the default-deny subnet rule, so a fourth target would again be exposed until someone remembers. Subnet rule still open |
| 5 | Add a fifth condition to RA-001 and RA-002: "pfSense admin credential is not a default, and targets cannot reach the pfSense admin interface" | Amended RA files, re-signed | **Overtaken by events, 10 Dec 2026.** Both named acceptances are now closed — RA-001 and RA-002 went with Metasploitable. The condition was never added to either. Carry it to the next acceptance written instead |
| 6 | Add a trigger to every acceptance: "Re-check this acceptance when any shared compensating control changes or fails" | Amended RA files | **Still open and still needed.** No live acceptance carries this trigger. RA-001, RA-002 and RA-003 are all closed, so there is nothing to amend today — which is exactly why it must be written into the template before the next one is signed |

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

## Update, 10 Dec 2026 — the test ran, and the chain is not cut

**Action 2 was run and it failed.** From Metasploitable, `nc -zv -w 3 10.10.10.1` returned **open** on both 443 and 80. A host on `lab-net` can reach the firewall's management interface. The question this document was written to answer on 2 December now has an answer, and it is the bad one.

Set that against the timeline. The firewall ran on its **published factory default password from 23 November to 5 December** — twelve days — while being the single shared control underneath four risk acceptances. For those twelve days, anything with a foothold on any lab host could have reached a login page whose credentials are in the vendor documentation, and switched the egress block off. The interim position recorded on 2 December said the acceptances could stay active because reaching the firewall required a foothold. That reasoning held. What it did not say, because nobody had tested it, was that the foothold was sufficient.

**Decommissioning does not fix this.** Metasploitable and the Windows server are gone, but `ubuntu-target` remains at `10.10.10.50` on the same network with the same path. Removing two of three hosts narrowed the exposure; it did not close it.

**Where the six actions now stand.** 1 closed. 2 run and failed. 3 is live and dated 17 December. 4 partly done and still wrong in form — a list of addresses rather than a default-deny subnet rule, now down to one address, which makes the flaw easier to miss rather than less real. 5 overtaken: both acceptances it named are closed, and the condition was never added to either. 6 still open, with nothing left to amend.

**The structural lesson, which outlives this lab.** Five signed decisions rested on one firewall. The firewall's own weaknesses — a default credential, and a management interface reachable from the systems it contained — were discovered by looking at the firewall, not by any control attached to those five decisions. Every acceptance named its compensating controls. None of them required anyone to go and check that those controls were themselves sound. Action 6 exists to fix that, and it is the action still outstanding.

That is the finding worth carrying out of this project: an acceptance is only as good as the control it leans on, and almost nobody audits the control.

---

## Update, 11 December 2026 — action 3 closed, and the chain is cut

**The network link is gone.** The pfSense admin interface was moved onto its own network. No host on `lab-net` can reach it. Tested from `ubuntu-target` and from Kali, on 22, 80 and 443: every port timed out. The chain written on 2 December now breaks at its second link.

> ~~foothold on a lab host → **pfSense admin page on 10.10.10.1** → log in → delete the egress block~~

A foothold on a lab host no longer reaches an admin page at all. Credentials stopped being the last line of defence and went back to being one layer among several, which is where they belong.

**The verification criterion in action 3 was wrong, and is corrected rather than quietly met.** It read *"Kali still reaches the page"*. That sentence assumed the fix would be a block rule with an exception carved out for the jump box. Under that design Kali becomes the new single point of failure: compromise the admin box and the path reopens. The fix taken was the other option on the same line — move the interface — and under that design Kali is blocked like everything else. Marking the action closed against the original wording would have recorded a pass on a test the work deliberately fails. The criterion has been struck through and replaced above.

**That option had been written down since 2 December.** It sat in the same table cell as the weaker one for nine days. The lesson is small and not flattering: when an action offers two fixes, the document should say which one is preferred and why, or the easier one wins by default.

**Where the six actions now stand.**

| # | Status |
|---|---|
| 1 | Closed 6 Dec — password changed and verified |
| 2 | Run 10 Dec, failed — the test that produced R-15 |
| 3 | **Closed 11 Dec, six days early** — admin interface moved out of band ([ADR-007](../architecture/adr/ADR-007-move-the-firewall-admin-interface-off-the-network-it-protects.md)) |
| 4 | **Still open in form.** The egress block is a list of addresses, not a default-deny subnet rule. Now down to one address, which makes the flaw easier to miss rather than less real |
| 5 | Overtaken — both acceptances it named are closed, and the condition was never added to either. Carry it to the next acceptance written |
| 6 | **Still open and still needed.** No live acceptance carries the re-check trigger. It must go into the template before the next acceptance is signed |

**What is left is the governance half, not the technical half.** Actions 1, 2 and 3 were things to build and test, and they are done. Actions 4, 5 and 6 are things to write down so the next person inherits the reasoning. Those are the ones still open, which is the usual way round — and the reason this document exists at all.
