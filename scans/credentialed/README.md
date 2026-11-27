# Credentialed scans

**Status: planned.**

Same three scanners, run one at a time, against three targets at once:

| Target | Address | Login |
|---|---|---|
| Metasploitable 2 (Security Training, Low) | 10.10.10.100 | SSH, account `scansvc` with sudo (ready) |
| Ubuntu Server 26.04.1 (Payments, High) | TBD | SSH, account `scansvc` with sudo |
| Windows Server (Retail Banking, Medium) | TBD | SMB/Windows, local admin `scansvc` |

Rule: no change to any target between the three runs, so the comparison is fair.

Results will go in `openvas/`, `qualys/` and `nessus/`, with a comparison against the non-credentialed baseline in `../non-credentialed/`.

Each export is run through [vmtriage](../../tools/) to add KEV, EPSS, owner and priority.
