"""Read scanner exports into one common finding format.

Supported: OpenVAS / Greenbone CSV results, Qualys "Scan Results" CSV,
Nessus CSV export (for paid editions; Essentials cannot export).
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field

CVE_RE = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)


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


def _cves(text: str) -> list[str]:
    return sorted({c.upper() for c in CVE_RE.findall(text or "")})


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


def detect_and_read(path: str, min_qod: int = 70) -> list[Finding]:
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.read(4096)
    if "NVT OID" in head:
        return read_openvas(path, min_qod)
    if '"QID"' in head or ",QID," in head or "Scan Results" in head:
        return read_qualys(path)
    if "Plugin ID" in head:
        return read_nessus(path)
    raise ValueError(f"{path}: unrecognised scanner export")
