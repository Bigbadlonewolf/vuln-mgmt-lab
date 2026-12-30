# Board risk report — Vulnerability Management Programme

**Final, 30 December 2026.** Drafted on 19 December for a simulated board. The lab was deleted on 20 December.

| | |
|---|---|
| **To** | Board Risk Committee (simulated) |
| **From** | Lanre Oluokun, acting CISO |
| **Date** | 30 December 2026 |
| **Decision required** | Yes — four decisions, listed at the end |

---

## Bottom line

**The programme achieved what it was chartered to do and should now close.** 10 of 11 P1 tickets were fixed and verified by a re-scan, and the other was accepted in writing. Mean time to remediate was 1.6 days against a 7-day policy, and no KEV-listed vulnerability remained open without a signed exception. No risk sat outside appetite. Two P1 issues missed their 1 December deadline and ended when the server was retired.

**The caveat the Board should hear plainly: a large share of that result came from deleting assets, not from fixing them.** Of nineteen risks on the register, ten close under **Avoid** — the asset was retired. That treatment is available to a lab and is almost never available to a bank. The remediation statistics are therefore evidence of method, not of scale.

---

## Situation

The programme ran from 20 November to 20 December 2026 across a simulated three-business-unit estate: Security Training, Payments and Retail Banking. Three scanners, seven scan runs, a written remediation standard with P1–P4 tiers, and a risk register governed under NIST IR 8286.

## Complication

Three things happened that the original plan did not anticipate.

1. **A server could not be patched.** Four attempts failed on the Retail Banking file server. It was contained and formally accepted for 30 days under RA-003, then retired at expiry.
2. **The control that made every acceptance safe was itself reachable from the assets it contained.** The firewall's administration page answered to any host on the network it policed. Rated High/High and the only risk ever recorded outside appetite. Closed 11 December, six days early.
3. **The scanning platform failed silently for up to a day** and every health indicator reported green throughout. Found 18 December.

## Question

Does the programme close, and on what terms?

## Answer

Close it, with all residual items explicitly dispositioned rather than declared resolved, and stand up a successor programme for containers.

---

## Key risk indicators

| KRI | Value | Target | Status |
|---|---|---|---|
| Mean time to remediate (per ticket) | **1.6 days** | ≤ 7 days (P1) | Green |
| Mean time to verified close | **2.4 days** | — | Green |
| P1 deadline compliance, fixed tickets | **10 of 10 (100%)** | 100% | Green |
| KEV CVEs open without signed exception | **0** | 0 | Green |
| Tickets reopened after failed re-scan | **1** (VT-003) | — | Noted |
| Risks outside appetite | **0** | 0 | Green |
| Risks closed by asset retirement (Avoid) | **10 of 19** | — | **Amber — see caveat** |
| Scanner platform availability | **One undetected outage, up to 24 hours** | — | **Amber** |

The amber items are the two the Board should ask about. The greens are not in dispute.

---

## Top risks at closure

| Risk | Treatment | Residual | Why it matters to the Board |
|---|---|---|---|
| **R-18** — the scanning platform can fail silently; a full disk stopped the database and every process-level health check still reported healthy | Mitigate | Medium / Medium | A control that reports success while doing nothing is worse than no control. The same pattern appeared three times in this programme in three different forms |
| **R-19** — the scanner appliance carries findings that can be neither patched nor inspected | Mitigate | Medium / Low | Vendor appliances inside a security estate are a blind spot by design, not by oversight |
| **R-06** — a service account holds unrestricted privilege on the Payments host, and its compensating controls cite an acceptance that has since closed | Avoid, on teardown | Closed. The rights were never reduced | Controls documented against a closed record are controls in name only |
| **R-10** — scanner licence expiry | Moot on retirement | Closed | Commercial dependency in a security toolchain. Resolved here by the estate ceasing to exist, which is not a strategy |

## Risk appetite position

All nineteen risks sit **inside** the appetite stated by each simulated business unit. One is recorded as inside with a stated limitation: the programme is run by one person with no segregation of duties between the sysadmin who fixes and the vulnerability manager who verifies. That limitation is disclosed rather than engineered away.

The only risk ever rated outside appetite, R-15, was closed on 11 December.

## Financial exposure

Risk in monetary terms is modelled under FAIR in [FAIR-R13](FAIR-R13_payments-egress.md), for the Payments egress scenario only. **The figures are illustrative.** The estate is simulated, the business units are simulated, and loss magnitudes are assumed rather than observed. They demonstrate the method; they are not a basis for any real decision.

---

## Decisions requested

1. **Approve closure** of the Vulnerability Management Programme effective 20 December 2026, on the terms in the [closure report](../reports/CLOSURE-REPORT.md) — every open item dispositioned, none declared resolved that is not.
2. **Note and accept** that ten of nineteen risks close under Avoid, and that the programme's remediation statistics are evidence of method rather than of operating at scale.
3. **Approve the retirement** of the remaining estate: the Payments host, the three scanner and firewall systems, and the lab network.
4. **Approve a successor programme** for container and pipeline scanning, as a separate initiative with its own charter, scope and risk register — not a continuation of this one.

---

## Strategy and roadmap

The successor addresses the gap this programme could not: it scanned running hosts, after deployment. Container and image scanning moves the same discipline earlier, into the build, where the economics of fixing are better and where the lab's own GitHub repositories provide a real rather than simulated estate.

Scope, charter and risk register for that programme are to be drafted separately. The control mapping, remediation standard and metric definitions from this programme carry over; the estate, the tooling and the threat model do not.

---

*Control mapping: [NIST CSF 2.0 / 800-53 Rev 5 / CIS v8 / ISO 27001:2022 / NYDFS Part 500](CONTROL-MAPPING.md). Risk treatment taxonomy: NIST IR 8286. Governance function: NIST CSF 2.0 GV.*
