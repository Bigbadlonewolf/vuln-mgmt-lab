# FAIR estimate: R-13, Payments host could reach the internet

**Illustrative only.** The Payments business unit, its data and every input below are simulated assumptions, not benchmarks. The point is the method and the before/after comparison, not the dollar figure.

## Bottom line

Closing the egress gap on the Payments host cuts expected annual loss from about **$120,000 to about $24,000**, a reduction of about **$96,000 a year** (illustrative). The fix is one firewall rule and costs nothing. This is the only risk in the lab where a dollar estimate means anything. It is the only system with (simulated) data worth stealing.

## Situation

The Ubuntu server is the simulated Payments API host: High criticality, holding customer financial data (simulated). It joined the lab after Metasploitable and was not added to the pfSense egress block. Found 2 Dec 2026 (F-1).

## Complication

Egress alone does not cause a breach. It is what turns a breach into data loss. Without a path out, an attacker who gets in cannot easily send data or receive commands. With one, both are easy.

## Question

What is open egress worth in risk terms, and is it worth fixing before the credentialed scans?

## Answer

### Loss scenario

Threat: an external attacker gets code execution on the Payments host. Event: they send customer financial data out over the unblocked internet path. Asset: simulated customer financial records.

### Inputs (all assumed)

| Input | Min | Most likely | Max | Reasoning |
|---|---|---|---|---|
| Loss events per year, egress open | 0.02 | 0.10 | 0.50 | High-criticality host, not yet credential-scanned, with an open path out |
| Loss events per year, egress blocked | 0.005 | 0.02 | 0.10 | Data theft still possible (for example over DNS or via another host) but much harder |
| Loss per event (USD) | 50,000 | 400,000 | 3,000,000 | Response, forensics, customer notification, regulator engagement (NYDFS 500.17, 72 hours), fraud losses. Not benchmarked |

Ranges use PERT distributions. Event counts per year are Poisson. 100,000 trials, fixed seed so the result repeats.

### Result

| | Annual loss expectancy | Chance of any loss in a year | 95th percentile year |
|---|---|---|---|
| Egress open (as found) | $119,826 | 14.1% | $965,000 |
| Egress blocked (after fix) | $23,662 | 3.0% | $0 |
| **Reduction** | **≈ $96,000 / year** | **−11 points** | |

Reproduce: `python tools/fair/fair_r13.py` (standard library only). Output of the run that produced this table:

```
ILLUSTRATIVE ONLY: inputs are assumptions for a simulated business unit.
Egress open (as found 2 Dec 2026): annual loss expectancy $119,826 | chance of any loss in a year 14.1% | 95th percentile $965,000
Egress blocked (after F-1 fix): annual loss expectancy $23,662 | chance of any loss in a year 3.0% | 95th percentile $0
```

### Decision

Fix before the next credentialed scan. Control cost is zero, so any positive reduction justifies it. The estimate matters more for the conversation than the decision: it lets the Payments owner see the risk in the same units as the rest of their budget.

## What this estimate does not do

- It does not use real loss data. A real version would calibrate loss per event against the firm's own incident history and industry loss data.
- It does not model the chain in the [control dependency review](CONTROL-DEPENDENCY.md). An attacker who disables the firewall would reopen this path even after the fix.
- Metasploitable and Windows get no estimate. Metasploitable holds no data, so the loss would be zero by construction (see RA-001).

## Framework mapping

- **FAIR (Open Group O-RA / O-RT):** loss event frequency × loss magnitude, as ranges.
- **NIST CSF 2.0:** ID.RA-04 (likelihood and impact), ID.RA-05 (threats, vulnerabilities, likelihood and impact used to understand risk and set priorities).
- **NIST IR 8286A:** quantitative risk estimate recorded against a register entry.
