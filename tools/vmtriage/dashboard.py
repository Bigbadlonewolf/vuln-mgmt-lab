"""Build the prioritisation dashboard: charts (PNG) plus a Markdown page."""
from __future__ import annotations

import csv
import datetime as dt
import os
from collections import Counter, defaultdict

TIERS = ["P1", "P2", "P3", "P4"]
TIER_COLOUR = {"P1": "#dc3c3d", "P2": "#f18a59", "P3": "#fbb315", "P4": "#b9b9b9"}
TEXT, SUB, BLUE = "#191919", "#666666", "#257de0"


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#cccccc",
        "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlecolor": TEXT, "axes.titlesize": 13,
    })
    return plt


def load_findings(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["cvss"] = float(r["cvss"] or 0)
        r["max_epss"] = float(r["max_epss"] or 0)
        r["score"] = float(r["score"] or 0)
    return rows


def dedupe(rows: list[dict]) -> list[dict]:
    """Same weakness reported by two scanners on the same host and port counts once (highest score kept)."""
    best: dict[tuple, dict] = {}
    for r in rows:
        key = (r["ip"], r["port"], r["cves"] or r["title"].lower()[:60])
        if key not in best or r["score"] > best[key]["score"]:
            best[key] = r
    return sorted(best.values(), key=lambda r: (TIERS.index(r["tier"]), -r["score"]))


def chart_tier_by_bu(rows, out_png):
    plt = _plt()
    bus = sorted({r["business_unit"] for r in rows})
    counts = {bu: Counter(r["tier"] for r in rows if r["business_unit"] == bu) for bu in bus}
    fig, ax = plt.subplots(figsize=(11, 1.2 + 0.9 * len(bus)))
    left = [0] * len(bus)
    for t in TIERS:
        vals = [counts[bu][t] for bu in bus]
        ax.barh(bus, vals, left=left, color=TIER_COLOUR[t], edgecolor="white", linewidth=2, label=t)
        for i, v in enumerate(vals):
            if v:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", fontsize=10,
                        color="white" if t in ("P1", "P2") else TEXT, fontweight="bold")
        left = [l + v for l, v in zip(left, vals)]
    ax.set_xlabel("Findings (deduplicated across scanners)")
    ax.legend(frameon=False, ncol=4, loc="lower right", bbox_to_anchor=(1, 1.0))
    ax.set_title("Findings by priority and business unit", loc="left", pad=28)
    fig.savefig(out_png, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_epss_cvss(rows, out_png):
    plt = _plt()
    pts = [r for r in rows if r["cves"]]
    fig, ax = plt.subplots(figsize=(11, 5.2))
    other = [r for r in pts if r["kev"] != "Y"]
    kev = [r for r in pts if r["kev"] == "Y"]
    ax.scatter([r["cvss"] for r in other], [r["max_epss"] for r in other], s=60, color=BLUE,
               edgecolor="white", linewidth=1.5, alpha=0.8, label="Not on KEV list")
    ax.scatter([r["cvss"] for r in kev], [r["max_epss"] for r in kev], s=140, marker="D",
               color=TIER_COLOUR["P1"], edgecolor="white", linewidth=2, label="On CISA KEV list")
    ax.axhline(0.10, color=SUB, linestyle=":", linewidth=1.5)
    ax.axvline(7.0, color=SUB, linestyle=":", linewidth=1.5)
    ax.text(10.05, 0.11, "EPSS 0.10", fontsize=9, color=SUB)
    ax.text(7.05, 1.02, "CVSS 7.0", fontsize=9, color=SUB)
    ax.set_xlim(0, 10.8); ax.set_ylim(-0.02, 1.08)
    ax.set_xlabel("CVSS (how bad)"); ax.set_ylabel("EPSS (chance of use in 30 days)")
    ax.grid(color="#eeeeee"); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Severity against likelihood: top right and KEV diamonds first", loc="left")
    fig.savefig(out_png, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_sla(tickets_table, out_png):
    plt = _plt()
    bus = sorted({t["business_unit"] for t in tickets_table})
    states = [("Yes", "Fixed on time", "#0aac23"), ("No", "Fixed late", "#dc3c3d"),
              ("Exception", "Exception (accepted / POA&M)", "#fbb315"), ("Open", "Open", "#b9b9b9")]
    fig, ax = plt.subplots(figsize=(11, 1.2 + 0.9 * len(bus)))
    left = [0] * len(bus)
    for key, label, colour in states:
        vals = [sum(1 for t in tickets_table if t["business_unit"] == bu and t["on_time"] == key) for bu in bus]
        ax.barh(bus, vals, left=left, color=colour, edgecolor="white", linewidth=2, label=label)
        for i, v in enumerate(vals):
            if v:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", fontsize=10, color=TEXT,
                        fontweight="bold")
        left = [l + v for l, v in zip(left, vals)]
    ax.set_xlabel("Remediation tickets")
    ax.legend(frameon=False, ncol=4, loc="lower right", bbox_to_anchor=(1, 1.0))
    ax.set_title("SLA status by business unit", loc="left", pad=28)
    fig.savefig(out_png, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def write_markdown(rows, metrics, bu_metrics, out_md, img_dir_rel, sources, top_n=15, note="", root_rel=".."):
    kev_open = [r for r in rows if r["kev"] == "Y"]
    tiers = Counter(r["tier"] for r in rows)
    lines = [
        "# Vulnerability prioritisation dashboard",
        "",
        f"**Generated {dt.date.today().isoformat()} by `tools/vmtriage` from:** " + ", ".join(f"`{s}`" for s in sources),
        "",
        *( [f"> {note}", ""] if note else [] ),
        f"Rules: [POL-001]({root_rel}/governance/POL-001_vulnerability-remediation-standard.md). "
        f"Owners: [asset register]({root_rel}/config/assets.csv). Metrics method: [METRICS.md]({root_rel}/METRICS.md).",
        "",
        "## Key numbers",
        "",
        "| P1 findings | P2 findings | KEV findings | MTTR | SLA compliance | Past due | Exceptions |",
        "|:---:|:---:|:---:|:---:|:---:|:---:|:---:|",
        f"| **{tiers['P1']}** | **{tiers['P2']}** | **{len(kev_open)}** | **{metrics['mttr_days']} days** | "
        f"**{metrics['deadline_compliance_pct']}%** | **{metrics['open_past_due']}** | **{metrics['exceptions']}** |",
        "",
        f"![Open findings by priority and business unit]({img_dir_rel}/tier-by-bu.png)",
        "",
        f"![CVSS against EPSS, KEV highlighted]({img_dir_rel}/epss-vs-cvss.png)",
        "",
        f"## Fix first: top {top_n}",
        "",
        "| # | Priority | Due | Business unit | Host | Port | Finding | CVSS | EPSS | KEV | Proven |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows[:top_n], 1):
        lines.append(f"| {i} | {r['tier']} | {r['due']} | {r['business_unit']} | {r['hostname'] or r['ip']} | "
                     f"{r['port']} | {r['title'][:70]} | {r['cvss']:.1f} | {r['max_epss']:.2f} | {r['kev']} | {r['proven']} |")
    lines += ["", "## SLA and MTTR by business unit", "",
              f"![SLA status by business unit]({img_dir_rel}/sla-by-bu.png)", "",
              "| Business unit | Tickets | Fixed | MTTR (days) | On time | Past due | Exceptions | Reopened |",
              "|---|---|---|---|---|---|---|---|"]
    for bu, m in bu_metrics.items():
        lines.append(f"| {bu} | {m['tickets']} | {m['fixed']} | {m['mttr_days']} | {m['deadline_compliance']} | "
                     f"{m['open_past_due']} | {m['exceptions']} | {m['reopened']} |")
    lines += ["", "## How a finding is prioritised", "",
              "1. **P1** if a CVE is on the CISA KEV list and the scanner confirmed it (not a version guess), "
              "or the scanner proved it works.",
              "2. **P2** if CVSS is 7.0 or more, or EPSS is 0.10 or more.",
              "3. **P3** if CVSS is 4.0 to 6.9. **P4** otherwise.",
              "4. **Business criticality:** a High-criticality asset moves up one tier.",
              "5. **Within a tier**, rank by: KEV, then EPSS, then CVSS, then asset criticality.",
              "6. **Duplicates** (same host, port and CVE from two scanners) count once.",
              "",
              "Qualys rows with no CVSS score in the export use a value from their severity band "
              "(3.5, 5.5, 7.5 or 9.5), which is why the scatter shows vertical columns. "
              "Proof of exploitation is detected from scanner wording, so an analyst confirms every P1 before a ticket is raised.",
              ""]
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
