# Business-unit ownership and risk approval (simulated)

In a company, security finds and tracks problems, but the **business unit that owns the system** fixes them and decides on any risk it keeps. This lab simulates three business units so that ownership, escalation and approval can be shown. All names are roles, not real people.

## Who owns what

Source of truth: [config/assets.csv](../config/assets.csv). The enrichment tool reads it and stamps every finding with its owner and approver.

| System | Business unit | System owner | Risk approver | Criticality | Data held |
|---|---|---|---|---|---|
| Metasploitable 2 (10.10.10.100) | Security Training | Training Platform Lead | Head of Security Training | Low | None |
| Ubuntu Server (planned) | Payments | Payments Platform Owner | Head of Payments | **High** | Customer financial data (simulated) |
| Windows Server (planned) | Retail Banking | Branch IT Manager | Head of Retail Banking | Medium | Internal documents (simulated) |

**Criticality changes the deadline.** Under POL-001 a High-criticality system moves every finding up one priority. A P3 weakness on the Payments server is treated as P2, with 30 days instead of 90.

## Who does what (RACI)

R = does the work · A = accountable · C = consulted · I = informed

| Activity | Vulnerability Manager | System Owner | Risk Approver | CISO |
|---|---|---|---|---|
| Scan and prioritise | R, A | I | I | I |
| Raise remediation ticket | R, A | I | I | |
| Plan and apply the fix (change control) | C | R, A | I | |
| Verify by re-scan, close ticket | R, A | I | I | |
| Request risk acceptance | C | R | A | C |
| Approve risk acceptance | C | C | A (within limits below) | A (above limits) |
| Monthly metrics report | R | I | I | A |

## Who may accept a risk

No one accepts a risk on their own system above their level. A risk acceptance needs a reason, conditions, compensating controls and a review date ([RA-001](RA-001_risk-acceptance_training-apps.md) is an example).

| Priority | Low or Medium criticality | High criticality | Longest acceptance before review |
|---|---|---|---|
| P1 (KEV or proven) | Business-unit head + CISO | CISO + business-unit head + executive risk committee | 30 days |
| P2 | Business-unit head | Business-unit head + CISO | 90 days |
| P3 | System owner | Business-unit head | 180 days |
| P4 | System owner | System owner | 365 days |

**Escalation when a deadline is about to be missed:**

| Days past due | Who is told |
|---|---|
| 0 (deadline reached) | System owner and business-unit head |
| 7 | CISO |
| 30 | Executive risk committee, in the monthly report |

## How this lab's past decisions map

| Decision | Priority | System | Who should approve | Who did approve | Gap |
|---|---|---|---|---|---|
| RA-001 amendment 1: PHP-CGI (KEV) kept | P1 | Low | Head of Security Training + CISO | Lanre Oluokun (all roles) | One person; recorded in R-07 |
| RA-001 amendment 2: msfadmin default password | P1 | Low | Head of Security Training + CISO | Lanre Oluokun | Same |
| RA-002: old SSH encryption | P3 | Low | System owner | Lanre Oluokun | None under this matrix |

RA-001 amendment 1 runs 90 days, but this matrix caps P1 acceptances at 30 days. **Action:** bring its review forward to 26 Dec 2026, or replace the acceptance with a fix when the host is retired on 31 Dec 2026, whichever comes first.

## Approval log

Every approval is recorded in [data/risk-approvals.csv](../data/risk-approvals.csv): the request, the approver role, the decision, the date and the review date.
