# Risk appetite and key risk indicators (simulated)

As of 2 Dec 2026. Business units, owners and data are simulated; see [ownership](OWNERSHIP-AND-APPROVALS.md).

## Bottom line

Three key risk indicators are outside appetite today. Two P1 acceptances run longer than policy allows. A security control still has a default password. Two servers could reach the internet. All three were found by the lab's own checks, and each has an action and a date.

## Appetite statements

Appetite is set by the business unit that owns the system, inside limits set by the CISO.

| Business unit | Criticality | Appetite | In practice |
|---|---|---|---|
| Payments | High | **Minimal.** No tolerance for paths that let customer financial data leave the network | No KEV item open without a fix plan. No internet egress from the host. No P1 acceptances without executive risk committee sign-off |
| Retail Banking | Medium | **Low.** Short exceptions allowed if a compensating control is proven | P1 acceptances need the business-unit head and CISO, 30 days at most |
| Security Training | Low | **Moderate**, inside a contained network. Vulnerable-by-design targets allowed | Training flaws may be accepted, only while isolation and egress controls are proven |
| All | — | **Zero** for default credentials on security controls | Firewalls, scanners and admin consoles never run with vendor defaults |

## Key risk indicators

Green is inside appetite. Amber needs attention this month. Red is outside appetite and goes to the CISO.

| KRI | Green | Amber | Red | Value on 2 Dec 2026 | Status | Source |
|---|---|---|---|---|---|---|
| KEV items confirmed and open without a signed exception | 0 | — | ≥1 | 0 | Green | [METRICS](../METRICS.md) |
| P1 fixes past deadline | 0 | 1 | ≥2 | 0 | Green | [METRICS](../METRICS.md) |
| Fixes that failed re-scan (reopened), last 30 days | 0 | 1 | ≥2 | 1 (VT-003) | Amber | [METRICS](../METRICS.md) |
| Acceptances running past the policy cap for their priority | 0 | — | ≥1 | 2 (RA-001 A1, A2: 90 days against a 30-day P1 cap) | **Red** | [approval log](../data/risk-approvals.csv) |
| Security controls with default credentials | 0 | — | ≥1 | 1 (pfSense admin, R-14) | **Red** | [SSP-lite](SSP-LITE.md) |
| Targets able to reach the internet | 0 | — | ≥1 | 2 (Ubuntu .50, Windows .51, R-13) | **Red** | [SSP-lite](SSP-LITE.md) |
| Active acceptances whose conditions were last verified more than 30 days ago | 0 | 1 | ≥2 | 0 (last verified 23 to 27 Nov) | Green | RA-001, RA-002 |
| Assets in inventory scanned in the last 30 days | 100% | 90–99% | <90% | 100% non-credentialed; credentialed incomplete | Amber | [assets](../config/assets.csv), [scans](../scans/) |

## Decisions asked for

| KRI in red | Decision | Owner (simulated) | By |
|---|---|---|---|
| Acceptances past cap | Bring RA-001 A1 and A2 review forward to 26 Dec 2026, or close them when Metasploitable retires on 31 Dec 2026 | Head of Security Training + CISO | 9 Dec 2026 |
| Default credential on firewall | Change it, then prove targets cannot reach the admin page ([control dependency review](CONTROL-DEPENDENCY.md)) | Vulnerability Manager | Now |
| Targets reaching the internet | Move to one default-deny rule for the target subnet; retest all three hosts | Payments Platform Owner, Branch IT Manager | Before the next credentialed scan |

## How this is reported

KRIs are refreshed with each scan cycle and summarised monthly to the CISO. Any red KRI on the Payments host goes to the executive risk committee in the same month, per the escalation table in [ownership](OWNERSHIP-AND-APPROVALS.md).

## Framework mapping

- **NIST CSF 2.0:** GV.RM-02 (risk appetite and tolerance set and communicated), GV.RM-06 (standard method for calculating and prioritising risk), GV.OV-03 (performance is evaluated).
- **NIST IR 8286:** appetite and tolerance expressed per business unit; KRIs used to monitor risk against tolerance.
- **NYDFS 23 NYCRR 500:** 500.4 (CISO reporting to senior governing body).
