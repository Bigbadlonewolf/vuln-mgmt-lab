"""Turn ranked findings into tickets: one per server and fix."""
from __future__ import annotations

import csv
import json
import re

from .prioritise import TIER_ORDER

# The first 14 columns match data/tickets.csv, so `vmtriage metrics` can read the output.
FIELDS = ["ticket", "title", "ip", "business_unit", "tier", "detected", "detected_by", "deadline", "fixed",
          "verified", "status", "reopened", "fix_type", "exception_ref",
          "hostname", "system_owner", "findings", "kev_flaws", "max_epss", "max_cvss", "why"]


def load_groups(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def fix_for(row: dict, groups: dict) -> str | None:
    """The fix a finding needs, or None when no rule covers it."""
    package = row.get("package", "")
    if package:
        return "Update " + groups["package_aliases"].get(package, package)
    return next((fix for pattern, fix in groups["rules"] if re.search(pattern, row["title"])), None)


def _why(rows: list[dict], kev: set, epss: float) -> str:
    if kev:
        return f"{len(kev)} known-exploited flaw{'s' if len(kev) > 1 else ''} (CISA KEV)"
    if any(r["proven"] == "Y" for r in rows):
        return "Scanner wording suggests it was proven. Confirm first"
    if epss >= 0.10:
        return f"{'Over 99%' if epss > 0.99 else format(epss, '.0%')} chance of attack in 30 days (EPSS)"
    return f"Severity {max(float(r['cvss']) for r in rows):.1f} (CVSS)"


def build(rows: list[dict], groups: dict, assets: dict, detected: str) -> tuple[list[dict], list[dict]]:
    """Return (tickets, review). Every finding ends up in exactly one of them, and gets a 'ticket' value."""
    grouped: dict[tuple, list] = {}
    review = []
    for r in rows:
        fix = fix_for(r, groups)
        if fix:
            grouped.setdefault((r["ip"], fix), []).append(r)
        else:
            r["ticket"] = "review"
            review.append(r)
    order = sorted(grouped.items(), key=lambda kv: (min(TIER_ORDER.index(r["tier"]) for r in kv[1]),
                                                    -max(float(r["score"]) for r in kv[1]), kv[0]))
    tickets = []
    for n, ((ip, fix), rs) in enumerate(order, 1):
        kev = {c for r in rs for c in r["kev_cves"].split()}
        epss = max(float(r["max_epss"]) for r in rs)
        name = f"T-{n:03d}"
        for r in rs:
            r["ticket"] = name
        a = assets.get(ip, {})
        tickets.append({
            "ticket": name, "title": fix, "ip": ip, "business_unit": rs[0]["business_unit"],
            "tier": min((r["tier"] for r in rs), key=TIER_ORDER.index), "detected": detected,
            "detected_by": "+".join(sorted({r["scanner"] for r in rs})), "deadline": min(r["due"] for r in rs),
            "status": "open", "reopened": 0, "hostname": a.get("hostname", ip),
            "system_owner": rs[0]["system_owner"], "findings": len(rs), "kev_flaws": len(kev),
            "max_epss": epss, "max_cvss": max(float(r["cvss"]) for r in rs), "why": _why(rs, kev, epss),
        })
    return tickets, review


def write(rows: list[dict], path: str, fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
