"""Illustrative FAIR estimate for R-13 (Payments host could reach the internet).

Every input below is an assumption for a simulated business unit, not a benchmark.
Standard library only. Run: python tools/fair/fair_r13.py
"""
import math
import random
import statistics

SEED = 13
TRIALS = 100_000

# Loss magnitude per event, USD: (min, most likely, max). Assumed.
LOSS_MAGNITUDE = (50_000, 400_000, 3_000_000)

# Loss event frequency, events per year: (min, most likely, max). Assumed.
SCENARIOS = {
    "Egress open (as found 2 Dec 2026)": (0.02, 0.10, 0.50),
    "Egress blocked (after F-1 fix)": (0.005, 0.02, 0.10),
}


def pert(rng, lo, ml, hi, lam=4):
    a = 1 + lam * (ml - lo) / (hi - lo)
    b = 1 + lam * (hi - ml) / (hi - lo)
    return lo + rng.betavariate(a, b) * (hi - lo)


def poisson(rng, lam):
    # Knuth's method; fine for the small rates used here.
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def run(lef_range):
    rng = random.Random(SEED)
    losses, any_loss = [], 0
    for _ in range(TRIALS):
        events = poisson(rng, pert(rng, *lef_range))
        loss = sum(pert(rng, *LOSS_MAGNITUDE) for _ in range(events))
        any_loss += events > 0
        losses.append(loss)
    losses.sort()
    return statistics.fmean(losses), any_loss / TRIALS, losses[int(0.95 * TRIALS)]


if __name__ == "__main__":
    print("ILLUSTRATIVE ONLY: inputs are assumptions for a simulated business unit.")
    for name, lef in SCENARIOS.items():
        mean, p_any, p95 = run(lef)
        print(f"{name}: annual loss expectancy ${mean:,.0f} | "
              f"chance of any loss in a year {p_any:.1%} | 95th percentile ${p95:,.0f}")
