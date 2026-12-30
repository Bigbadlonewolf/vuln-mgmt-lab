"""Read scanner exports into one common finding format.

Supported: OpenVAS / Greenbone CSV results, Qualys "Scan Results" CSV,
Nessus CSV export (for paid editions; Essentials cannot export), and the
summary CSV that cloud-vuln-lab/scripts/nessus_html.py makes from a Nessus HTML report.
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field

CVE_RE = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)
ADVISORY_RE = re.compile(r"\b(?:DSA-\d+|DLA-\d+|KB\d+)", re.IGNORECASE)


@dataclass
class Finding:
    scanner: str
    ip: str
    hostname: str
    port: str
    title: str
    cvss: float
    severity: str
    cves: list[str] = field(default_factory=list)
    confirmed: bool = True       # detected directly, not inferred from a version number
    evidence: str = ""           # text the scanner returned, used to spot proven exploitation
    raw_id: str = ""             # NVT OID / QID / plugin ID
    package: str = ""            # Debian package to update, when the scanner names it


def _cves(text: str) -> list[str]:
    return sorted({c.upper() for c in CVE_RE.findall(text or "")})


def _first(pattern: str, text: str) -> str:
    m = re.search(pattern, text or "")
    return m[1] if m else ""


def _float(text: str) -> float:
    try:
        return float(str(text).strip())
    except (TypeError, ValueError):
        return 0.0


def read_openvas(path: str, min_qod: int = 70) -> list[Finding]:
    out: list[Finding] = []
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            if not row.get("IP"):
                continue
            qod = int(_float(row.get("QoD", "0")))
            if qod < min_qod:
                continue
            port = row.get("Port", "")
            proto = row.get("Port Protocol", "")
            out.append(Finding(
                scanner="OpenVAS",
                ip=row["IP"].strip(),
                hostname=row.get("Hostname", "").strip(),
                port=f"{port}/{proto}" if port else "general",
                title=row.get("NVT Name", "").strip(),
                cvss=_float(row.get("CVSS")),
                severity=row.get("Severity", "").strip(),
                cves=_cves(row.get("CVEs", "")),
                confirmed=qod >= 95,
                evidence=(row.get("NVT Name", "") + " " + row.get("Specific Result", "")),
                raw_id=row.get("NVT OID", ""),
                package=_first(r"Debian '([^']+)' package", row.get("Summary", "")),
            ))
    return out


def read_qualys(path: str) -> list[Finding]:
    """Qualys puts a report header above the table; find the row that starts with IP."""
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        rows = list(csv.reader(fh))
    start = next((i for i, r in enumerate(rows) if r and r[0] == "IP"), None)
    if start is None:
        raise ValueError(f"{path}: no Qualys results table found")
    header = rows[start]
    out: list[Finding] = []
    for r in rows[start + 1:]:
        if not r or not r[0].startswith(tuple("0123456789")):
            continue
        row = dict(zip(header, r))
        kind = row.get("Type", "")
        if kind == "Ig":            # information gathered, not a vulnerability
            continue
        port = row.get("Port", "")
        sev = row.get("Severity", "")
        out.append(Finding(
            scanner="Qualys",
            ip=row["IP"].strip(),
            hostname=row.get("DNS", "").strip(),
            port=f"{port}/{row.get('Protocol', '').lower()}" if port else "general",
            title=row.get("Title", "").strip(),
            cvss=_qualys_cvss(row, sev),
            severity=f"Sev {sev}",
            cves=_cves(row.get("CVE ID", "")),
            confirmed=(kind == "Vuln"),
            evidence=row.get("Title", "") + " " + row.get("Results", "")[:500],
            raw_id=row.get("QID", ""),
        ))
    return out


def _qualys_cvss(row: dict, sev: str) -> float:
    for key in ("CVSS3.1 Base", "CVSS3 Base", "CVSS Base"):
        if row.get(key):
            v = _float(row[key].split()[0])
            if v:
                return v
    # No CVSS column in this export: map Qualys severity 1-5 to a CVSS band midpoint.
    return {"5": 9.5, "4": 7.5, "3": 5.5, "2": 3.5, "1": 1.0}.get(str(sev).strip(), 0.0)


def read_nessus(path: str) -> list[Finding]:
    out: list[Finding] = []
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            if row.get("Risk", "None") in ("None", ""):
                continue
            port = row.get("Port", "")
            out.append(Finding(
                scanner="Nessus",
                ip=row.get("Host", "").strip(),
                hostname="",
                port=f"{port}/{row.get('Protocol', '')}" if port and port != "0" else "general",
                title=row.get("Name", "").strip(),
                cvss=_float(row.get("CVSS v3.0 Base Score") or row.get("CVSS")),
                severity=row.get("Risk", ""),
                cves=_cves(row.get("CVE", "")),
                confirmed=True,
                evidence=row.get("Name", "") + " " + row.get("Plugin Output", "")[:500],
                raw_id=row.get("Plugin ID", ""),
            ))
    return out


def read_nessus_summary(path: str) -> list[Finding]:
    """HTML reports carry no port, no plugin output and no CVE column. CVEs come from the title only."""
    # No score in the report: use the bottom of the severity band.
    floor = {"Critical": 9.0, "High": 7.0, "Medium": 4.0, "Low": 0.1}
    out: list[Finding] = []
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            sev = row["severity"].strip()
            if sev == "Info":
                continue
            title = row["name"].strip()
            out.append(Finding(
                scanner="Nessus",
                ip=row["host"].strip(),
                hostname="",
                port="general",
                title=title,
                cvss=_float(row["cvss3"]) or floor[sev],
                severity=sev,
                cves=_cves(title),
                confirmed=True,
                evidence=title,
                raw_id=row["plugin"].strip(),
                package=_first(r"^Debian \S+ : (\S+) (?:- )?(?:\S+ )?security update", title),
            ))
    return out


def _advisories(text: str) -> set[str]:
    return {a.upper() for a in ADVISORY_RE.findall(text)}


def fill_nessus_cves(findings: list[Finding]) -> None:
    """Nessus often names an update, not its CVEs. Copy the CVEs OpenVAS lists for the same update."""
    known: dict[str, set] = {}
    for f in findings:
        if f.scanner == "OpenVAS":
            for a in _advisories(f.title):
                known.setdefault(a, set()).update(f.cves)
    for f in findings:
        if f.scanner == "Nessus":
            f.cves = sorted(set(f.cves).union(*(known.get(a, set()) for a in _advisories(f.title))))


def latest_per_host(paths: list[str]) -> list[Finding]:
    """Nessus exports, oldest first. Each server keeps only its last scan, even when that scan came back clean."""
    by_host: dict[str, list] = {}
    for path in paths:
        with open(path, newline="", encoding="utf-8", errors="replace") as fh:
            for row in csv.DictReader(fh):
                by_host[(row.get("host") or row.get("Host") or "").strip()] = []
        for f in detect_and_read(path):
            by_host[f.ip].append(f)
    return [f for fs in by_host.values() for f in fs]


def detect_and_read(path: str, min_qod: int = 70) -> list[Finding]:
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.read(4096)
    if "NVT OID" in head:
        return read_openvas(path, min_qod)
    if '"QID"' in head or ",QID," in head or "Scan Results" in head:
        return read_qualys(path)
    if "Plugin ID" in head:
        return read_nessus(path)
    if head.startswith("host,severity,cvss3,"):
        return read_nessus_summary(path)
    raise ValueError(f"{path}: unrecognised scanner export")
