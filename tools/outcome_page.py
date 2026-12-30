"""Builds dashboard/outcomes.html: what happened to the findings, for executives, system owners and analysts.

Run from the repo root:  python tools/outcome_page.py
"""
import csv
import datetime as dt
import json
import re
from collections import Counter
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AREAS = [("ISC BIND", r"\bBIND\b"), ("Samba and NetBIOS", r"samba|netbios|null session|WINS"), ("phpMyAdmin", r"phpmyadmin"),
         ("Training apps", r"twiki|awiki|qwikiwiki|easyphp"), ("PHP", r"\bphp|hypertext preprocessor"), ("Tomcat", r"tomcat"),
         ("SSH", r"ssh"), ("Encryption (SSL/TLS)", r"ssl|tls|certificate|sweet32|public key length|x\.509"),
         ("MySQL", r"mysql|myisam"), ("FTP", r"ftp"), ("Apache", r"apache|apr-util|web server|web director|/doc|http|cgi"),
         ("Remote access services", r"backdoor|distcc|druby|java rmi|remote (shell|execution|login)|rexec|unreal|telnet|vnc|credentials"),
         ("NFS and RPC", r"nfs|rpc|mountd|nlockmgr|tftp")]


def rows(path):
    with open(ROOT / path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def area(title):
    return next((name for name, pattern in AREAS if re.search(pattern, title, re.I)), "Other")


def days(t):
    return (dt.date.fromisoformat(t["fixed"]) - dt.date.fromisoformat(t["detected"])).days


def build():
    tickets, issues, findings = rows("data/tickets.csv"), rows("data/issue-outcomes.csv"), rows("data/findings-enriched-baseline.csv")
    fixed = [t for t in tickets if t["status"] == "fixed"]
    bars = ""
    for t in sorted(tickets, key=lambda t: (t["status"] != "fixed", days(t) if t["fixed"] else 9, t["ticket"])):
        if t["status"] == "fixed":
            n = days(t)
            bars += (f'<div class="row"><span>{esc(t["title"])}</span><i><b style="width:{max(n / 7 * 100, 1.5):.1f}%"></b></i>'
                     f'<strong>{"Same day" if n == 0 else f"{n} day" + "s" * (n > 1)}</strong></div>')
        else:
            bars += f'<div class="row none"><span>{esc(t["title"])}</span><i><em>Not fixed. Risk accepted in writing</em></i><strong></strong></div>'
    done = [i for i in issues if i["outcome"] == "Fixed"]
    gone = [i for i in issues if i["outcome"] != "Fixed"]
    table = lambda items: "".join(f'<tr><td><span class="tier">{esc(i["tier"])}</span></td><td><strong>{esc(i["title"])}</strong></td>'
                                  f'<td>{esc(i["what_happened"])}</td></tr>' for i in items)
    data = [[f["tier"], f["title"], area(f["title"]), f["severity"], float(f["cvss"]), float(f["max_epss"]), f["kev_cves"], f["cves"],
             f["scanner"], f["port"]] for f in findings]
    fill = {"N": len(tickets), "F": len(fixed), "MAX": max(map(days, fixed)), "MTTR": f"{sum(map(days, fixed)) / len(fixed):.1f}",
            "BARS": bars, "GONE": len(gone), "DONE": len(done), "ISSUES": len(issues), "TDONE": table(done), "TGONE": table(gone),
            "COUNT": len(findings), "DATA": json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"),
            "AREAS": "".join(f"<option>{esc(a)}</option>" for a, _ in Counter(d[2] for d in data).most_common())}
    parts = (ROOT / "tools/outcome_page.html").read_text(encoding="utf-8").split("%%")
    return "".join(p if i % 2 == 0 else str(fill[p]) for i, p in enumerate(parts))


if __name__ == "__main__":
    out = ROOT / "dashboard/outcomes.html"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
