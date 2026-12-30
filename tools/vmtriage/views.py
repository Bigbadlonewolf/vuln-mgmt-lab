"""One HTML page with three views of the same data: executive, system owner, analyst."""
from __future__ import annotations

import datetime as dt
import json
import os
from collections import Counter
from html import escape as esc


def _date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


def _serious(findings, get) -> int:
    return sum(1 for f in findings if get(f, "scanner") == "Nessus" and get(f, "severity") in ("Critical", "High"))


def render(findings, tickets, assets, after, exceptions, scan_date, label) -> str:
    name = {ip: a["hostname"] for ip, a in assets.items()}
    p1 = Counter(name.get(f["ip"], f["ip"]) for f in findings if f["tier"] == "P1")
    for ip in {f["ip"] for f in findings}:
        p1.setdefault(name.get(ip, ip), 0)
    ranked = p1.most_common()
    total = sum(p1.values())
    top, top_n = ranked[0]
    share = round(100 * top_n / total) if total else 0
    p1_t = [t for t in tickets if t["tier"] == "P1"]
    review = [f for f in findings if f["ticket"] == "review"]

    bars = "".join(f'<div class="bar{" lead" if s == top else ""}"><span>{esc(s)}</span>'
                   f'<i><b style="width:{100 * n / max(top_n, 1):.1f}%"></b></i><strong>{n}</strong></div>' for s, n in ranked)
    first = "".join(f'<li><strong>{esc(t["title"])}</strong><span>Covers {t["findings"]} findings. '
                    f'{esc(t["why"])}</span></li>'
                    for t in sorted((t for t in p1_t if t["hostname"] == top), key=lambda t: -int(t["findings"]))[:4])
    result = ""
    if after is not None:
        before_n, after_n = _serious(findings, lambda f, k: f[k]), _serious(after, getattr)
        result = (f'<div class="fact"><b>{before_n} to {after_n}</b><p>Critical and High findings in Nessus, before and '
                  f'after the fixes. Other scanners are not in this count.</p></div>')
    accepted = "".join(f'<tr><td>{esc(e["server"])}</td><td>{esc(e["risk"])}</td><td>{esc(e["reason"])}</td>'
                       f'<td>{esc(e["accepted_by"])}, {_date(e["accepted"])}</td>'
                       f'<td>{"Ended " + _date(e["ended"]) if e["ended"] else "Open"}</td></tr>' for e in exceptions)

    owners = ""
    for ip in sorted({t["ip"] for t in tickets}, key=lambda i: -p1[name.get(i, i)]):
        mine = [t for t in tickets if t["ip"] == ip]
        a = assets.get(ip, {})
        rows = "".join(f'<tr><td><span class="tier {t["tier"]}">{t["tier"]}</span></td><td>{_date(t["deadline"])}</td>'
                       f'<td><strong>{esc(t["title"])}</strong></td><td>{esc(t["why"])}</td><td>{t["findings"]}</td>'
                       f'<td>{t["ticket"]}</td></tr>' for t in mine)
        n1 = sum(t["tier"] == "P1" for t in mine)
        owners += (f'<section class="owner" data-server="{esc(name.get(ip, ip))}"><h2>{esc(name.get(ip, ip))}</h2>'
                   f'<p>{esc(a.get("system_owner", "No owner"))}, {esc(a.get("business_unit", ""))}. '
                   f'{len(mine)} tickets, {n1} urgent.</p><div class="scroll"><table class="stack"><thead><tr><th>Priority'
                   f'</th><th>Fix by</th><th>What to do</th><th>Why</th><th>Findings</th><th>Ticket</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></div></section>')

    data = [[f["tier"], name.get(f["ip"], f["ip"]), f["scanner"], f["title"], float(f["cvss"]), float(f["max_epss"]),
             f["kev_cves"], f["ticket"], f["raw_id"], f["severity"]] for f in findings]
    fill = {
        "LABEL": esc(label), "DATE": _date(scan_date), "SHARE": f"{share}%", "TOP": esc(top), "TOPN": str(top_n),
        "P1": str(total), "BARS": bars, "N": str(len(findings)), "T": str(len(tickets)), "P1T": str(len(p1_t)),
        "R": str(len(review)), "FIRST": first, "RESULT": result,
        "ACCEPTED": f'<h2>Risks accepted</h2><div class="scroll"><table class="stack"><thead><tr><th>Server</th><th>Risk</th>'
                    f'<th>Reason</th><th>Accepted by</th><th>Status</th></tr></thead><tbody>{accepted}</tbody></table></div>'
                    if accepted else "",
        "OWNERS": owners, "SERVERS": "".join(f"<option>{esc(s)}</option>" for s, _ in ranked),
        "DATA": json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"),
    }
    with open(os.path.join(os.path.dirname(__file__), "views_template.html"), encoding="utf-8") as fh:
        parts = fh.read().split("%%")          # text, KEY, text, KEY, ... so inserted values are never re-scanned
    return "".join(p if i % 2 == 0 else fill[p] for i, p in enumerate(parts))
