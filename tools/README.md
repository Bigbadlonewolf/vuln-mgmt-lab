# vmtriage

A small Python tool that turns raw scanner exports into a ranked, owned, deadline-stamped work list, then reports SLA compliance and MTTR.

```
scanner CSV ──► normalise ──► + CISA KEV ──► + FIRST EPSS ──► + owner and criticality ──► POL-001 tier ──► ranked CSV
                                                                                                           │
tickets CSV ─────────────────────────────────────────────────────────────────────────► SLA / MTTR ─────────┴──► dashboard
```

## What it does

| Step | Detail |
|---|---|
| Read | OpenVAS/Greenbone CSV, Qualys "Scan Results" CSV, Nessus CSV (paid editions; Essentials cannot export), Nessus summary CSV made from an HTML report by cloud-vuln-lab's `nessus_html.py`. The format is detected automatically |
| Enrich | Adds every CVE's CISA KEV status (with ransomware flag) and EPSS score |
| Own | Stamps each finding with business unit, system owner, risk approver and criticality from [config/assets.csv](../config/assets.csv) |
| Prioritise | Applies [POL-001](../governance/POL-001_vulnerability-remediation-standard.md): P1 to P4, due date, and one tier up for High-criticality systems. Rules live in [config/policy.json](../config/policy.json), not in code |
| Rank | Within a tier: KEV first, then EPSS, then CVSS, then criticality |
| Report | SLA compliance, MTTR, time to verified close, exceptions and reopens, overall and per business unit, using the [METRICS.md](../METRICS.md) method |
| Visualise | Writes charts and a Markdown dashboard |

## Use

From the repo root, with Python 3.9 or newer:

```bash
# 1. Enrich scanner exports (downloads KEV and EPSS if no files given)
python -m vmtriage enrich scans/non-credentialed/openvas/2026-11-24_Run1-OpenVAS-MS2.csv \
       scans/non-credentialed/qualys/2026-11-26_Run2b-Qualys-MS2-fullTCP.csv \
       --scan-date 2026-11-24 --out data/findings-enriched-baseline.csv

# 2. SLA and MTTR from the ticket log
python -m vmtriage metrics data/tickets.csv

# 3. Dashboard (needs matplotlib)
python -m vmtriage dashboard data/findings-enriched-baseline.csv data/tickets.csv --out dashboard/priority
```

Tickets and the three-view page, run on any ranked findings file:

```bash
# 4. One ticket per server and fix. Findings no rule covers go to review.csv
python -m vmtriage tickets ranked.csv --scan-date 2026-12-28 --assets assets.csv --out out

# 5. out/views.html: executive, system owner and analyst views of the same data
python -m vmtriage views out --scan-date 2026-12-28 --assets assets.csv --after rescan.csv --exceptions exceptions.csv
```

Grouping rules live in [config/ticket-groups.json](../config/ticket-groups.json).

Run these with `PYTHONPATH=tools`, or `cd tools` and adjust the paths.

Offline or reproducible runs: pass `--kev <file>` (KEV CSV or JSON) and `--epss <file>` (any CSV with `cve,epss` columns).

## Tests

```bash
python -m unittest discover -s tools/tests
```

Nineteen tests cover parsing, ticket grouping, the views page, KEV and EPSS lookups, tiering, the criticality uplift, ranking order and the published metrics. The metrics test checks that the tool reproduces the hand-calculated figures in METRICS.md: MTTR 1.6 days, 2.4 days to verified close, 10 of 10 on time.

## How well it matches manual triage

On the baseline scans (OpenVAS Run 1 and Qualys Run 2b), the tool marked at least one finding P1 for **every** P1 ticket that came from those scanners (9 of 9). It missed four individual findings that the manual review raised to P1: VNC default password, the r-services (rexec, rlogin), anonymous FTP and NFS exports. These were confirmed by the scanner but are worded in a way the proof patterns do not catch, or have a QoD below 95. That is why **an analyst confirms every P1 before a ticket is raised**. The tool sorts the list; it does not make the final call.

## Limits

- "Proven" is inferred from scanner wording (patterns in `policy.json`), not from running exploits.
- Qualys exports without a CVSS column get a value from the severity band.
- Duplicate detection matches host, port and CVE list. Findings worded differently by two scanners may still appear twice.
- EPSS changes daily. A run is a snapshot: keep the date.
