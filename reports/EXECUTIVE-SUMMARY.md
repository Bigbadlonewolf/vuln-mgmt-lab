# Executive summary — Vulnerability Management Programme

| | |
|---|---|
| **To** | Executive management (simulated) |
| **From** | Lanre Oluokun, acting CISO |
| **Date** | 20 December 2026 |
| **Period** | 20 November – 20 December 2026 |
| **Decisions required** | None here. Governance decisions are in the [board risk report](../governance/CISO-BOARD-REPORT.md) |

> **What this document is.** A summary of what the programme did, what it found, and how far its results can be trusted. It is written for a reader who was not in the governance loop and wants the position in five minutes. The [board risk report](../governance/CISO-BOARD-REPORT.md) is the governance document: risk appetite, key risk indicators, and the four decisions put to the Board. This one does not repeat those.

---

## Bottom line

**The programme did what it was chartered to do, and the most valuable thing it produced is not the remediation statistics.** Every P1 finding was remediated and verified, at a mean of 1.6 days against a 7-day standard, with no KEV-listed vulnerability left open without a signed exception.

**Those numbers are the least interesting output.** They were produced on three hosts by one person who could retire an asset rather than fix it, and eight of nineteen risks closed exactly that way. The durable output is four documented failures, each one generalised into a rule a larger programme can apply.

---

## Situation

A simulated three-business-unit estate — Security Training, Payments, Retail Banking — on an isolated network. Three scanning engines, a written remediation standard with priority tiers and fixed deadlines, and a risk register governed under NIST IR 8286.

No total scan count is quoted here. The runs were numbered inconsistently across the programme, with sub-lettered reruns and one number retired unused, and no convention was ever written down. Quoting a figure would mean choosing one reading of the labels and presenting it as fact. The individual runs and their reports are in the [evidence index](../EVIDENCE.md).

## Complication

Four things went wrong. None was planned for, and each one is the reason the programme has something to say.

1. **Outside-in scanning said the Retail Banking server was clean.** Credentialed scanning of the same host, unchanged, returned 25 critical and 48 high missing updates. The exposure was always there. The measurement was not.
2. **The control that made every risk acceptance safe was reachable from the assets it contained.** The firewall's administration interface answered to any host on the network it policed. Rated High/High, the only risk ever recorded outside appetite, closed 11 December.
3. **The scanning platform failed for up to a day and every health indicator reported green.** A full disk stopped the database. All four services reported `active` while the daemon restarted in a loop.
4. **A scan was filed under a name that described the opposite of what it did.** A run recorded as non-credentialed had in fact authenticated. The name was taken as evidence; the report's own authentication section contradicted it.

## Question

What should an executive reader take from a programme this small?

## Answer

Four transferable rules, and a clear statement of what the numbers cannot support.

---

## What the programme bought

| Finding | The rule it produced |
|---|---|
| A host that is clean from outside and badly exposed once you log in | **Non-credentialed scanning measures reachability, not vulnerability.** An estate assessed only from outside has an unknown exposure, not a low one |
| Two hosts in the same estate, scanned both ways. One gained 73 critical-or-high findings on login. The other gained two mediums | **The size of the credentialed delta cannot be predicted, only measured.** A near-flat credentialed result is a real outcome on a current host — which is why it has to be earned by a scan rather than assumed from a clean external view |
| A firewall administering itself from the network it protects | **A control inside the blast radius of what it contains is not a control.** Every acceptance leaning on it inherits that |
| Four services reporting healthy while the platform did nothing | **A health check that tests process state tests nothing.** Verification has to exercise the function. A control that reports success while idle is worse than no control, because it suppresses the alarm |
| A scan filed under a name that contradicted its contents | **A scan's name is not evidence of what it did.** Read the authentication result in the report, not the label on the file |
| A non-credentialed scan that took twice as long as the credentialed scan of the same host | **Runtime distinguishes a scan that ran from one that did not. It says nothing about whether credentials were used.** The programme had used duration as a proxy for authentication and was wrong by a factor of two, in the wrong direction |

Each is written up as a decision record or a scan write-up with the evidence that forced it. Most were discovered by reading the programme's own records against each other, not by any automated control.

## What the numbers will and will not support

| Claim | Supported? |
|---|---|
| The method is sound: findings were ranked by exploitation evidence, fixed against written deadlines, and closed only on re-scan by the engine that raised them | **Yes.** Every ticket traces to a dated scan, fix and verification. One ticket failed re-scan and was correctly reopened |
| Credentialed scanning changes the picture materially | **Yes.** Demonstrated on the same host, unchanged, in both modes |
| Risk was governed, not just measured: treatments chosen, acceptances signed with expiry, exposure modelled in money | **Yes**, with the money figures labelled illustrative throughout. Inputs are assumed, not observed |
| The programme operated at scale, or the MTTR figure would survive a real estate | **No.** Three hosts, one operator, and the option to retire an asset instead of patching it. Eight of nineteen risks closed that way |
| Nothing was missed | **No.** Four measurement gaps are permanent and are stated before a reader finds them |

## What is permanently missing

Stated here because a summary that omits them is not a summary.

- **The firewall was never assessed.** Moving its administration off the lab network closed the only out-of-appetite risk and simultaneously removed the scanner's route to it. The design question was opened and never resolved.
- **The Retail Banking non-credentialed baseline was never taken.** The host was retired first.
- **One severity count from a failed scan run is permanently unrecorded.** The number existed at the time and was not captured. No figure has been reconstructed for it, and none will be.
- **Whether one scanner's package-level checks ran on the Payments host is now unanswerable.** Its credentialed scan returned no package findings above the reporting threshold, which means either a current host or checks that did not fire. Settling it needed a review of the filtered results while the host existed. It was not done.

All four follow one pattern: a measurement was available at one moment, was not taken, and could not be recovered. Each is cheap to prevent and impossible to fix late. The rule a successor carries is that when a control change alters what can be scanned, the baseline is taken before the change.

**A fourth gap was caught with hours to spare.** When this summary was first written the Payments host had a credentialed assessment and no non-credentialed baseline to compare it against — in a programme whose central comparison is exactly that delta. [Run 10](../scans/non-credentialed/README.md) took the baseline the same evening, before teardown. It is recorded here rather than quietly removed, because the gap was closed by someone noticing late, not by the process working.

## Cost

One operator, thirty days, one workstation. Commercial tooling on time-limited free tiers, which expired before closure and is recorded as a dependency risk. No licence was purchased and no budget was spent.

## Where this goes next

The successor addresses the gap this programme structurally could not: it scanned running hosts, after deployment. Container and image scanning moves the same discipline into the build, where fixes are cheaper and where real repositories replace a simulated estate. The control mapping, remediation standard and metric definitions carry over. The estate, the tooling and the threat model do not.

---

*Full record: [closure report](CLOSURE-REPORT.md) · [requirements](../PRD.md) · [risk register](../governance/RISK-REGISTER.md) · [evidence index](../EVIDENCE.md) · [how metrics are counted](../METRICS.md)*

*Structure: SCQA with BLUF. Governance function: NIST CSF 2.0 GV. Risk treatment taxonomy: NIST IR 8286. Monetary exposure modelled under FAIR and labelled illustrative.*
