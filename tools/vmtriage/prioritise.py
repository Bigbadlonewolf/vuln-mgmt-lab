"""Apply POL-001: enrich each finding with KEV/EPSS, owner and priority tier."""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
from dataclasses import asdict

from .parsers import Finding

TIER_ORDER = ["P1", "P2", "P3", "P4"]


def load_policy(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_assets(path: str) -> dict[str, dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["ip"].strip(): r for r in csv.DictReader(fh)}


def proven(f: Finding, policy: dict) -> bool:
    text = (f.title + " " + f.evidence).lower()
    return f.confirmed and any(re.search(p, text) for p in policy["proof_patterns"])


def base_tier(f: Finding, kev_hit: bool, epss: float, is_proven: bool, policy: dict) -> str:
    if kev_hit and f.confirmed or is_proven:
        return "P1"
    if f.cvss >= policy["cvss_high"] or epss >= policy["epss_threshold"]:
        return "P2"
    if f.cvss >= policy["cvss_medium"]:
        return "P3"
    return "P4"


def uplift(tier: str, criticality: str, policy: dict) -> str:
    steps = policy["criticality_uplift"].get(criticality, 0)
    return TIER_ORDER[max(0, TIER_ORDER.index(tier) - steps)]


def score(row: dict) -> float:
    """Ranking score inside a tier: KEV first, then EPSS, then CVSS, then asset criticality."""
    crit = {"High": 3, "Medium": 2, "Low": 1}.get(row["criticality"], 0)
    return round((1000 if row["kev"] == "Y" else 0) + row["max_epss"] * 100 + row["cvss"] * 5 + crit, 2)


def enrich(findings: list[Finding], kev: dict, epss: dict, assets: dict, policy: dict,
           scan_date: dt.date) -> list[dict]:
    rows = []
    for f in findings:
        kev_cves = [c for c in f.cves if c in kev]
        max_epss = max((epss.get(c, 0.0) for c in f.cves), default=0.0)
        is_proven = proven(f, policy)
        # Version-only matches (not confirmed) on the KEV list are flagged but not P1:
        # POL-001 needs KEV plus a confirmed detection, or proof.
        bt = base_tier(f, bool(kev_cves), max_epss, is_proven, policy)
        a = assets.get(f.ip, {})
        crit = a.get("criticality", "Unknown")
        tier = uplift(bt, crit, policy)
        due = scan_date + dt.timedelta(days=policy["tiers"][tier]["days"])
        row = {
            **{k: v for k, v in asdict(f).items() if k not in ("cves", "evidence")},
            "cves": " ".join(f.cves),
            "kev": "Y" if kev_cves else "N",
            "kev_cves": " ".join(kev_cves),
            "kev_ransomware": "Y" if any(kev[c]["ransomware"].lower() == "known" for c in kev_cves) else "N",
            "max_epss": round(max_epss, 5),
            "proven": "Y" if is_proven else "N",
            "business_unit": a.get("business_unit", "Unassigned"),
            "system_owner": a.get("system_owner", ""),
            "risk_approver": a.get("risk_approver", ""),
            "criticality": crit,
            "base_tier": bt,
            "tier": tier,
            "due": due.isoformat(),
        }
        row["score"] = score(row)
        rows.append(row)
    rows.sort(key=lambda r: (TIER_ORDER.index(r["tier"]), -r["score"]))
    return rows


FIELDS = ["tier", "score", "base_tier", "due", "business_unit", "criticality", "ip", "hostname", "port",
          "scanner", "title", "cvss", "severity", "confirmed", "proven", "kev", "kev_cves", "kev_ransomware",
          "max_epss", "cves", "system_owner", "risk_approver", "raw_id", "package"]


def write_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
