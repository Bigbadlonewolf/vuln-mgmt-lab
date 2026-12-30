# One-page brief for business leaders

**Bottom line:** An exposed server that anyone on its network could take over without a password now has no known password-free way in, apart from the training web apps we chose to keep, in writing. The fixes took two days, cost nothing in licences, and every fix was checked three times.

## Situation

The lab copies a common real-world problem: an old server nobody patched, still running services from 2008.

## Complication

At the start, an attacker on the same network could:

- get full control (a root shell) without a password, in at least four different ways
- log in with factory-default passwords to the database, remote desktop and admin pages
- read the server's password file
- crash its DNS service using a flaw attackers are known to use (CISA KEV list)

## Question

How fast can these be closed, and how do we know they are really closed?

## Answer

| | Before | After |
|---|---|---|
| Ways in without a password | Many (backdoors, remote command services, default logins) | None found by three scanners, apart from the training web apps (PHP-CGI, TWiki), accepted in RA-001 |
| Critical findings (OpenVAS) | 11 | 2 |
| Open network ports | 28 | 12 |
| Urgent problems fixed inside the 7-day target | | 10 of 11, in 0 to 3 days. The other was accepted in writing |
| Average time to fix (MTTR) | | 1.6 days per ticket ([how counted](../METRICS.md)) |
| Licence cost | | $0 (free and community editions) |

**How we know:** every fix was tested from the attacker's position, then confirmed by re-scanning with the tool that first found it. That check caught two fixes that looked done but were not.

## What remains, and what we ask

| Item | Decision asked |
|---|---|
| The server runs an operating system with no updates since 2013 | Approve retirement by 31 Dec 2026 (POA&M-001) |
| One web flaw on the KEV list stays open because fixing it breaks the training sites | Already accepted and signed (RA-001). Review 22 Feb 2027 |
| Old encryption on email and database ports | Confirm the 24 Dec 2026 deadline |
| Next step: scans that log in to three servers | Approve a dedicated scan account with admin rights, lab network only |

## Money

No dollar loss estimate is given. This server holds no real data, so a FAIR estimate would be zero. On a production server holding customer data, the same before-state (password-free full control) would be the top risk on the register.
