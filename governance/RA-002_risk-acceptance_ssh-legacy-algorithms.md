# RA-002 — Risk Acceptance: Legacy SSH Algorithms on Metasploitable 2

| Field | Value |
|---|---|
| ID | RA-002 |
| Issue | #12 (part), SSH weak algorithms: CBC ciphers, weak key exchange, weak MACs |
| Asset | Metasploitable 2, `10.10.10.100`, port 22 (OpenSSH 4.7p1), lab network `lab-net` |
| Found by | OpenVAS Run 1, Qualys Run 2/2b, Nessus Run 3 (all three scanners) |
| Not covered | The weak Debian host key (CVE-2008-0166). That part of #12 is fixed by replacing the keys, not accepted |
| Policy tier without acceptance | P3/P4 (configuration weakness, low impact) |
| Treatment | **Accept** |
| Risk owner | Lanre Oluokun |
| Approver | Lanre Oluokun (see limitation below) |
| Accepted on | 26 Nov 2026 |
| Review by | **24 Feb 2027** (90-day review interval) |
| Status | **CLOSED 10 Dec 2026 — asset decommissioned** (see the closure note at the end) |

## Bottom line

SSH stays on, with its old algorithms, because the credentialed scans log in over it. OpenSSH 4.7 has almost no modern algorithms to fall back on. Removing the weak ones would probably stop the scanners connecting. The risk is accepted for 90 days because the host is isolated and the attacks need someone already on lab-net.

## Risk

CBC-mode ciphers, weak key exchange and weak MACs make SSH traffic easier to attack in transit. An attacker on the same network could, in theory, recover parts of a session. The practical attacks are hard and slow. They need an attacker who can watch or sit in the middle of lab-net traffic.

## Why it is accepted

- Credentialed scans (planned: scan account `scansvc`) need SSH to log in.
- Modern scanner clients may only reach OpenSSH 4.7 through these legacy algorithms (likely; to be confirmed on the first credentialed scan).
- The host holds no real data and can be restored from a snapshot.

No dollar loss is estimated: the asset has no business value and no data, so a FAIR estimate would be zero by construction.

## Conditions (acceptance is void if any fails)

1. All conditions of RA-001 hold: `lab-net` only, pfSense egress block, no real data, never exposed.
2. The weak Debian host key is replaced before the first credentialed scan. Before and after fingerprints are recorded.
3. The scan account uses a lab-only password, not reused anywhere else.
4. Only the scanners and Kali connect to port 22.

## Compensating controls

| Control | Evidence |
|---|---|
| Network isolation and egress block | As RA-001 |
| Host key replaced (keys made on Kali) | Before/after `ssh-keygen -lf` screenshots; Nessus re-scan clear of the weak-key finding |
| Lab-only scan credential | Recorded in the scan plan; never stored in the repo |

## Triggers for early review

- Any condition above fails.
- The credentialed scans prove they can connect without the legacy algorithms. Then remove them and close this acceptance.
- Metasploitable is retired or replaced (POA&M-001, M3 by 31 Dec 2026). This acceptance closes with it.

## Framework mapping

- **NIST CSF 2.0:** ID.RA-06; GV.RM.
- **NIST SP 800-53 Rev. 5:** RA-7 (Risk Response), SC-8 (Transmission Confidentiality and Integrity), SC-7 (Boundary Protection), RA-5(5) (privileged access for scanning).
- **NIST IR 8286:** recorded as an accepted risk in the register, with owner and review date.

## Limitation

In a one-person lab the risk owner and approver are the same person. In an organisation these roles are separate. This is stated so the document is not read as showing segregation of duties.

## Sign-off

Risk owner: Lanre Oluokun   Date: 27 Nov 2026

Approver: Lanre Oluokun   Date: 27 Nov 2026

*Signed electronically by typing the name above. Owner and approver are the same person in this one-person lab; see the limitation above.*

---

## Closure, 10 December 2026 — asset decommissioned

Metasploitable 2 was removed from VirtualBox on 10 December 2026 and [nmap confirms the host is down](../evidence/2026-12-10_nmap-both-targets-down-after-decommission.png). This acceptance named one asset — `10.10.10.100`, port 22 — so it closes with that host.

**It ran 14 days of its 90.** Accepted 26 November, closed 10 December, 76 days before the 24 February 2027 review. Unlike RA-001 and RA-003 it was never near a policy cap: this was a P3/P4 configuration weakness on a 90-day interval, which is what the standard allows.

**Nothing here was remediated.** The weak ciphers, key exchange and MACs were still enabled when the host was deleted. The treatment moves from **Accept** to **Avoid**, and no part of it counts toward the remediation figures. The one piece of real work inside issue #12, replacing the weak Debian host key (VT-009, 26 Nov, verified by Nessus Run 3c), was never covered by this acceptance and stands on its own.

**What this acceptance was carrying for other records, and where that now rests.**

Two other entries leaned on RA-002's conditions rather than stating their own:

- **R-06** (`scansvc` holds full sudo) cited "RA-002 conditions" for its compensating controls. That account still exists on ubuntu-target at `10.10.10.50`. The risk is live and the controls it pointed at are now closed, so R-06 has been re-scoped to Payments and flagged: its compensating controls are currently undocumented.
- **R-07** (no separation of duties) lists RA-002 among the places the limitation is stated. Two of those three documents are now closed. The limitation has not changed, but it is increasingly recorded only in retired paperwork.

This is the quiet failure mode of closing an acceptance: the risk it named goes away, and the conditions other records borrowed from it go away too, without anyone noticing that something still depends on them. Both items above were found by reading the register against the inventory on 10 December, not by a control that would have caught it.

**Ubuntu's SSH was never in scope.** No acceptance covers it, and its algorithm set has not been assessed. Ubuntu Server 26.04 ships a modern default, so this is unlikely to be a finding — but "unlikely" is not the same as checked, and it has not been checked.
