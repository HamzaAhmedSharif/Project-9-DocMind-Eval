"""Minimum detectable effect for paired bearing-recall deltas.

Simulates paired binary fact outcomes clustered by paper at
assumed discordance rates; reports the smallest true delta whose
95% cluster-bootstrap CI excludes 0 in >= 80% of simulations.
Committed at E0 before any HOLD result exists (plan E0.4).
"""

import json

import numpy as np

SEED = 20261211
N_PAPERS = 24


def mde(n_facts: int, discordance: float, rng) -> float:
    per_paper = max(1, round(n_facts / N_PAPERS))
    for delta in np.arange(0.01, 0.31, 0.01):
        hits = 0
        for _ in range(200):
            # discordant facts split toward the better system
            p_better = 0.5 + delta / (2 * discordance) if discordance else 0.5
            p_better = min(p_better, 1.0)
            diffs = []
            for _paper in range(N_PAPERS):
                disc = rng.binomial(per_paper, discordance)
                better = rng.binomial(disc, p_better)
                diffs.append((2 * better - disc) / per_paper)
            diffs = np.array(diffs)
            boots = diffs[rng.integers(0, N_PAPERS, (2000, N_PAPERS))].mean(1)
            if np.percentile(boots, 2.5) > 0:
                hits += 1
        if hits / 200 >= 0.80:
            return round(float(delta), 2)
    return float("nan")


def main() -> None:
    with open("evaluation/prereg.json", encoding="utf-8") as f:
        prereg = json.load(f)
    rng = np.random.default_rng(SEED)
    out = {f"discordance_{d}": mde(prereg["n_facts"], d, rng) for d in (0.05, 0.10, 0.15)}
    out["n_facts"] = prereg["n_facts"]
    out["note"] = "MDE at 80% power, paired paper-cluster bootstrap"
    print(json.dumps(out, indent=2))
    with open("reports/power-sim.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
