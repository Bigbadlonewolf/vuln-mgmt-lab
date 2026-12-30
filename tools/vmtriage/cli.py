"""Command line entry point.

Examples
--------
  python -m vmtriage enrich scans/run1.csv scans/run2b.csv --out data/findings-enriched.csv
  python -m vmtriage metrics data/tickets.csv
  python -m vmtriage dashboard data/findings-enriched.csv data/tickets.csv --out dashboard/
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys

from . import dashboard, feeds, metrics, parsers, prioritise, tickets, views


def _here(*parts):
    return os.path.join(os.path.dirname(__file__), "..", "..", *parts)


def cmd_enrich(a):
    policy = prioritise.load_policy(a.policy)
    assets = prioritise.load_assets(a.assets)
    findings = []
    for path in a.exports:
        got = parsers.detect_and_read(path, policy["openvas_min_qod"])
        print(f"{path}: {len(got)} findings ({got[0].scanner if got else 'none'})", file=sys.stderr)
        findings += got
    parsers.fill_nessus_cves(findings)
    kev = feeds.load_kev(a.kev)
    cves = sorted({c for f in findings for c in f.cves})
    epss = feeds.load_epss_file(a.epss) if a.epss else feeds.load_epss_api(cves)
    scan_date = dt.date.fromisoformat(a.scan_date) if a.scan_date else dt.date.today()
    rows = prioritise.enrich(findings, kev, epss, assets, policy, scan_date)
    prioritise.write_csv(rows, a.out)
    tiers = {t: sum(1 for r in rows if r["tier"] == t) for t in prioritise.TIER_ORDER}
    print(json.dumps({"findings": len(rows), "unique_cves": len(cves),
                      "kev_findings": sum(r["kev"] == "Y" for r in rows), "tiers": tiers,
                      "output": a.out}, indent=2))


def cmd_metrics(a):
    tickets = metrics.load_tickets(a.tickets)
    today = dt.date.fromisoformat(a.as_of) if a.as_of else dt.date.today()
    print(json.dumps({"overall": metrics.compute(tickets, today),
                      "by_business_unit": metrics.by_business_unit(tickets, today)}, indent=2))


def cmd_dashboard(a):
    rows = dashboard.dedupe(dashboard.load_findings(a.findings))
    tickets = metrics.load_tickets(a.tickets)
    today = dt.date.fromisoformat(a.as_of) if a.as_of else dt.date.today()
    os.makedirs(a.out, exist_ok=True)
    dashboard.chart_tier_by_bu(rows, os.path.join(a.out, "tier-by-bu.png"))
    dashboard.chart_epss_cvss(rows, os.path.join(a.out, "epss-vs-cvss.png"))
    dashboard.chart_sla(metrics.per_ticket_table(tickets), os.path.join(a.out, "sla-by-bu.png"))
    md = os.path.join(a.out, "PRIORITY-DASHBOARD.md")
    dashboard.write_markdown(rows, metrics.compute(tickets, today), metrics.by_business_unit(tickets, today),
                             md, ".", [a.findings, a.tickets], note=a.note or "",
                             root_rel=os.path.relpath(os.path.abspath(_here()), os.path.abspath(a.out)).replace(os.sep, "/"))
    print(f"wrote {md} and 3 charts ({len(rows)} deduplicated findings)")


def _rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cmd_tickets(a):
    rows = _rows(a.findings)
    made, review = tickets.build(rows, tickets.load_groups(a.groups), prioritise.load_assets(a.assets), a.scan_date)
    os.makedirs(a.out, exist_ok=True)
    tickets.write(made, os.path.join(a.out, "tickets.csv"), tickets.FIELDS)
    fields = ["ticket"] + prioritise.FIELDS
    tickets.write(review, os.path.join(a.out, "review.csv"), fields)
    tickets.write(rows, os.path.join(a.out, "findings.csv"), fields)
    print(json.dumps({"findings": len(rows), "tickets": len(made), "review": len(review),
                      "p1_tickets": sum(t["tier"] == "P1" for t in made)}, indent=2))


def cmd_views(a):
    after = parsers.latest_per_host(a.after) if a.after else None
    path = os.path.join(a.folder, "views.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(views.render(_rows(os.path.join(a.folder, "findings.csv")), _rows(os.path.join(a.folder, "tickets.csv")),
                              prioritise.load_assets(a.assets), after, _rows(a.exceptions) if a.exceptions else [],
                              a.scan_date, a.label))
    print(f"wrote {path}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="vmtriage", description="Scanner export -> KEV/EPSS -> POL-001 priority")
    sub = p.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("enrich", help="Normalise scanner exports and add KEV, EPSS, owner and priority")
    e.add_argument("exports", nargs="+")
    e.add_argument("--out", default="findings-enriched.csv")
    e.add_argument("--kev", default=feeds.KEV_MIRROR_CSV, help="KEV JSON/CSV file or URL")
    e.add_argument("--epss", help="EPSS CSV file (cve,epss). Omit to query the FIRST API")
    e.add_argument("--assets", default=_here("config", "assets.csv"))
    e.add_argument("--policy", default=_here("config", "policy.json"))
    e.add_argument("--scan-date", help="YYYY-MM-DD; due dates count from here (default today)")
    e.set_defaults(fn=cmd_enrich)

    m = sub.add_parser("metrics", help="SLA compliance and MTTR from a tickets CSV")
    m.add_argument("tickets")
    m.add_argument("--as-of")
    m.set_defaults(fn=cmd_metrics)

    d = sub.add_parser("dashboard", help="Charts and a Markdown dashboard")
    d.add_argument("findings")
    d.add_argument("tickets")
    d.add_argument("--out", default="dashboard")
    d.add_argument("--as-of")
    d.add_argument("--note", help="Line shown under the title, e.g. which scans the data comes from")
    d.set_defaults(fn=cmd_dashboard)

    t = sub.add_parser("tickets", help="Group ranked findings into one ticket per server and fix")
    t.add_argument("findings")
    t.add_argument("--scan-date", required=True)
    t.add_argument("--assets", default=_here("config", "assets.csv"))
    t.add_argument("--groups", default=_here("config", "ticket-groups.json"))
    t.add_argument("--out", default="tickets")
    t.set_defaults(fn=cmd_tickets)

    v = sub.add_parser("views", help="One page with an executive, an owner and an analyst view")
    v.add_argument("folder", help="The folder that the tickets command wrote")
    v.add_argument("--scan-date", required=True)
    v.add_argument("--assets", default=_here("config", "assets.csv"))
    v.add_argument("--after", nargs="+", help="Nessus exports taken after the fixes, oldest first. A later scan of a server replaces earlier ones")
    v.add_argument("--exceptions", help="CSV: id,server,risk,reason,accepted_by,accepted,ended")
    v.add_argument("--label", default="")
    v.set_defaults(fn=cmd_views)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
