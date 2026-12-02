"""Fit and inject Venus parallax at seven recap pairs and four reconstructed pairs."""

import argparse
import math
from pathlib import Path

import numpy as np

from planetary_parallax_recovery import (
    CRITICAL,
    NORMAL,
    SEED,
    TRIALS,
    venus_design_and_reductions,
    weights,
)
from printed_predictions import write_csv
from venus_1590_campaign import FIGURES, late_pair_terms

READING_SD = 60.0
SETUP_SD = 30.0
PAIR_SD = math.sqrt(2) * math.hypot(READING_SD, SETUP_SD)


def design():
    baseline, terms = venus_design_and_reductions()
    rows = []
    for obs, t in zip(baseline, terms, strict=True):
        rows.append(
            dict(
                day=t["day"],
                basis="printed recap",
                instruments="recap",
                meridian_jd_ut=obs["jd_ut"],
                evening_jd_ut=obs["second_jd_ut"],
                factor=obs["factor"],
                altitude_change=t["change_from_altitudes"],
                ring_change=t["change_by_armillae"],
                motion=t["modern_motion"],
                refraction=t["refraction_bennett"],
                dated_modern=obs["dated_modern"],
                historical_850=obs["historical_reference"],
            )
        )
    for day, alternatives in late_pair_terms().items():
        for label, t in alternatives.items():
            rows.append(
                dict(
                    day=day,
                    basis="daily log",
                    instruments=label,
                    meridian_jd_ut=t["meridian_jd_ut"],
                    evening_jd_ut=t["evening_jd_ut"],
                    factor=t["factor"],
                    altitude_change=t["change_from_altitudes"],
                    ring_change=t["change_by_armillae"],
                    motion=t["modern_motion"],
                    refraction=t["refraction_bennett"],
                    dated_modern=t["modern_parallax"],
                    historical_850=t["parallax_850"],
                )
            )
    return rows


def experiment(rows, late_instruments, calibration, groups, pair_errors):
    factors = [r["factor"] for r in rows]
    w = weights(factors, groups)
    se = float(np.linalg.norm(w)) * PAIR_SD
    half_width = CRITICAL * se
    power80 = (CRITICAL + NORMAL.inv_cdf(0.8)) * se
    noise = pair_errors @ w
    result = dict(
        nights=len(rows),
        late_instruments=late_instruments,
        calibration=calibration,
        fitted_offsets=0 if groups is None else len(set(groups)),
        horizontal_se=se,
        horizontal_95_half_width=half_width,
        linear_horizontal_power80=power80,
        trials=TRIALS,
        trial_coverage=float(np.mean(np.abs(noise) <= half_width)),
        trial_false_positive_either_sign=float(np.mean(np.abs(noise) > half_width)),
        trial_power_at_linear_power80=float(np.mean(power80 + noise > half_width)),
    )
    for method in ("altitude", "ring"):
        observed = [r[method + "_change"] - r["motion"] - r["refraction"] for r in rows]
        result[method + "_horizontal_fit"] = float(w @ observed)
    for injection in ("dated_modern", "historical_850"):
        effective = float(w @ [r[injection] for r in rows])
        result[injection + "_effective_horizontal"] = effective
        result[injection + "_trial_detection"] = float(np.mean(effective + noise > half_width))
        result[injection + "_gaussian_detection"] = NORMAL.cdf(effective / se - CRITICAL)
    return result


def study():
    data = design()
    days = sorted({r["day"] for r in data})
    # Draw differences of two reading and two setup errors per afternoon. All
    # instrument/offset alternatives use the same draws at the same epochs.
    rng = np.random.default_rng(SEED)
    errors = rng.normal(0, PAIR_SD, (TRIALS, len(days)))
    recap = [r for r in data if r["basis"] == "printed recap"]
    instruments = dict.fromkeys(r["instruments"] for r in data if r["basis"] == "daily log")
    designs = {"recap only": recap}
    for label in instruments:
        designs[label] = recap + [r for r in data if r["instruments"] == label]
    results = []
    for label, rows in designs.items():
        dates = [r["day"] for r in rows]
        err = errors[:, [days.index(d) for d in dates]]
        for calibration, groups in (
            ("known zero", None),
            ("one fitted zero", ["all"] * len(rows)),
            (
                "two fitted zeros",
                ["before March 16" if d < 16 else "after March 17" for d in dates],
            ),
        ):
            results.append(experiment(rows, label, calibration, groups, err))
    return data, results


def plot(rows, path):
    import matplotlib.pyplot as plt

    colors = {"known zero": "#006b76", "one fitted zero": "#923f28", "two fitted zeros": "#65528a"}
    fig, ax = plt.subplots(figsize=(6.6, 3.8), layout="constrained")
    x = np.linspace(0, 800, 201)
    for r in rows:
        if r["late_instruments"] == "portable mean":
            power = [NORMAL.cdf(p / r["horizontal_se"] - CRITICAL) for p in x]
            key = r["calibration"]
            ax.plot(
                x,
                power,
                color=colors[key],
                label=key.capitalize(),
                linestyle={"known zero": "-", "one fitted zero": "--", "two fitted zeros": ":"}[
                    key
                ],
            )
        if r["nights"] == 7 and r["calibration"] == "known zero":
            ax.plot(
                x,
                [NORMAL.cdf(p / r["horizontal_se"] - CRITICAL) for p in x],
                color="0.45",
                ls="-.",
                label="Seven recap pairs, known zero",
            )
    ax.axhline(0.8, color="0.6", lw=0.7)
    ax.set(
        xlim=(0, 800),
        ylim=(0, 1),
        xlabel="Injected horizontal parallax (arcseconds)",
        ylabel="Probability of positive detection",
    )
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=FIGURES)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    data, results = study()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("design", data), ("recovery", results)):
        path = args.output / f"venus-1590-parallax-{name}.csv"
        write_csv(path, list(rows[0]), rows)
    if args.figure:
        plot(results, args.output / "venus-1590-parallax-recovery.png")
