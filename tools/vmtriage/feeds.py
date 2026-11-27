"""CISA KEV and FIRST EPSS lookups.

Each loader takes a local file path or a URL. Local files let the tool run
offline and make results reproducible; URLs give the latest data.
"""
from __future__ import annotations

import csv
import io
import json
import time
import urllib.request

KEV_JSON_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
KEV_MIRROR_CSV = "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.csv"
EPSS_API = "https://api.first.org/data/v1/epss"


def _read(source: str) -> str:
    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": "vmtriage/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode("utf-8", "replace")
    with open(source, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def load_kev(source: str = KEV_MIRROR_CSV) -> dict[str, dict]:
    """Return {CVE: {date_added, due_date, ransomware, name}}."""
    text = _read(source)
    out: dict[str, dict] = {}
    if text.lstrip().startswith("{"):
        for v in json.loads(text).get("vulnerabilities", []):
            out[v["cveID"].upper()] = {
                "date_added": v.get("dateAdded", ""),
                "due_date": v.get("dueDate", ""),
                "ransomware": v.get("knownRansomwareCampaignUse", ""),
                "name": v.get("vulnerabilityName", ""),
            }
        return out
    for row in csv.DictReader(io.StringIO(text)):
        cve = (row.get("cveID") or "").upper()
        if cve:
            out[cve] = {
                "date_added": row.get("dateAdded", ""),
                "due_date": row.get("dueDate", ""),
                "ransomware": row.get("knownRansomwareCampaignUse", ""),
                "name": row.get("vulnerabilityName", ""),
            }
    return out


def load_epss_file(path: str) -> dict[str, float]:
    """Any CSV with 'cve' and 'epss' columns (FIRST daily file, or a mirror)."""
    text = _read(path)
    lines = [l for l in text.splitlines() if not l.startswith("#")]
    out: dict[str, float] = {}
    for row in csv.DictReader(lines):
        cve = (row.get("cve") or row.get("CVE") or "").upper()
        try:
            out[cve] = float(row.get("epss") or row.get("EPSS") or 0)
        except ValueError:
            continue
    return out


def load_epss_api(cves: list[str], batch: int = 100, pause: float = 1.0) -> dict[str, float]:
    """Look up only the CVEs we need, in batches, from the FIRST EPSS API."""
    out: dict[str, float] = {}
    cves = sorted(set(cves))
    for i in range(0, len(cves), batch):
        chunk = cves[i:i + batch]
        data = json.loads(_read(f"{EPSS_API}?cve={','.join(chunk)}"))
        for item in data.get("data", []):
            out[item["cve"].upper()] = float(item["epss"])
        if i + batch < len(cves):
            time.sleep(pause)
    return out
