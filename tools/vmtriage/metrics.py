"""SLA and MTTR reporting, using the per-ticket method in METRICS.md."""
from __future__ import annotations

import csv
import datetime as dt
from collections import defaultdict


def _d(text: str):
    return dt.date.fromisoformat(text) if text else None


def load_tickets(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in ("detected", "deadline", "fixed", "verified"):
            r[k] = _d(r.get(k, ""))
        r["reopened"] = int(r.get("reopened") or 0)
    return rows


def compute(tickets: list[dict], today: dt.date) -> dict:
    fixed = [t for t in tickets if t["status"] == "fixed" and t["fixed"]]
    exceptions = [t for t in tickets if t["status"] in ("accepted", "poam")]
    open_ = [t for t in tickets if t["status"] == "open"]
    ttf = [(t["fixed"] - t["detected"]).days for t in fixed]
    ttc = [(t["verified"] - t["detected"]).days for t in fixed if t["verified"]]
    on_time = [t for t in fixed if t["fixed"] <= t["deadline"]]
    past_due = [t for t in open_ if t["deadline"] < today]
    return {
        "as_of": today.isoformat(),
        "tickets": len(tickets),
        "fixed": len(fixed),
        "mttr_days": round(sum(ttf) / len(ttf), 1) if ttf else None,
        "mean_time_to_verified_close_days": round(sum(ttc) / len(ttc), 1) if ttc else None,
        "deadline_compliance": f"{len(on_time)} of {len(fixed)}",
        "deadline_compliance_pct": round(100 * len(on_time) / len(fixed)) if fixed else None,
        "open": len(open_),
        "open_past_due": len(past_due),
        "exceptions": len(exceptions),
        "reopened": sum(1 for t in tickets if t["reopened"]),
    }


def by_business_unit(tickets: list[dict], today: dt.date) -> dict[str, dict]:
    groups: dict[str, list] = defaultdict(list)
    for t in tickets:
        groups[t.get("business_unit") or "Unassigned"].append(t)
    return {bu: compute(ts, today) for bu, ts in sorted(groups.items())}


def per_ticket_table(tickets: list[dict]) -> list[dict]:
    out = []
    for t in tickets:
        out.append({
            "ticket": t["ticket"], "title": t["title"], "business_unit": t["business_unit"], "tier": t["tier"],
            "detected": t["detected"].isoformat(), "deadline": t["deadline"].isoformat(),
            "fixed": t["fixed"].isoformat() if t["fixed"] else "",
            "days_to_fix": (t["fixed"] - t["detected"]).days if t["fixed"] else "",
            "on_time": ("Yes" if t["fixed"] <= t["deadline"] else "No") if t["fixed"] else
                       ("Exception" if t["status"] in ("accepted", "poam") else "Open"),
            "status": t["status"],
        })
    return out
