"""Inject diurnal parallax at the recorded Mars and Venus epochs; run offline."""

import argparse
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np

import mars_parallax_1583 as early
import mars_parallax_1583_extension as extension
import mars_parallax_1587 as late
import planetary_parallax as planets
from printed_predictions import write_csv

HERE = Path(__file__).resolve().parent
TRIALS = 8192
SEED = 15821590
NORMAL = NormalDist()
CRITICAL = NORMAL.inv_cdf(0.975)


def mars_design(rows, sky, evaluate):
    design = []
    for r in evaluate(sky, rows):
        raw = r["row"]
        jd, hip = r["jd"], raw["hip"]
        nominal = r["geocentric"] + r["refraction"]
        shifted = sky.distance(jd + 10 / 1440, hip)
        design.append(
            dict(
                id=raw["id"],
                day=r["key"][0],
                jd_ut=jd,
                second_jd_ut="",
                offset="/".join(r["group"]),
                setup="/".join([*r["key"], hip]),
                factor=r["factor"],
                refraction=r["refraction"],
                clock_error=shifted - nominal,
                dated_modern=sky.distance(jd, hip, parallax=None) - nominal,
                historical_reference=sky.distance(jd, hip, parallax=sky.tycho_parallax) - nominal,
            )
        )
    return design


def venus_design():
    pairs, ephem = planets.load_pairs(), planets.load_ephemeris()
    tables = planets.load_refraction()
    reductions = planets.venus_pairs(
        planets.load_inputs(),
        pairs,
        ephem,
        tables["Tycho", "Sun", ""],
        tables["Tycho", "fixed stars", ""],
    )
    ids = {
        int(r["day"]): r["quantity_id"]
        for r in planets.read("parallax-venus-pairs.csv")
        if r["measure"] == "evening_declination_from_altitude"
    }
    instants = dict((k, jd) for k, _, jd in planets.instants(planets.load_inputs(), pairs))
    design = []
    for r in reductions:
        day = r["day"]
        key = f"venus-1590-{day:02d}"
        high, low = (pairs[day][f"{t}_altitude"] for t in ("meridian", "evening"))
        noon, dusk = (ephem[f"{key}-{t}"][0] for t in ("meridian", "evening"))

        # Derivative of the spherical declination shift at zero horizontal parallax.
        def factor(dec, height):
            d, h = np.deg2rad([dec, height])
            return (np.sin(d) * np.sin(h) - np.sin(planets.LATITUDE)) / np.cos(d)

        design.append(
            dict(
                id=ids[day],
                day=f"1590-03-{day:02d}",
                jd_ut=instants[key + "-meridian"],
                second_jd_ut=instants[key + "-evening"],
                offset="evening minus meridian",
                setup=str(day),
                factor=factor(dusk, low) - factor(noon, high),
                refraction=r["refraction_bennett"],
                clock_error=r["motion_change_clocks_plus_15_minutes"],
                dated_modern=r["modern_parallax"],
                historical_reference=r["parallax_850"],
            )
        )
    return design


def weights(factors, offsets):
    """OLS slope weights after fitting one intercept per supplied group."""
    x = np.asarray(factors, dtype=float).copy()
    if offsets is not None:
        labels = np.asarray(offsets)
        for label in np.unique(labels):
            selection = labels == label
            x[selection] -= x[selection].mean()
    if x @ x < 1e-15:
        raise ValueError("Parallax is indistinguishable from the fitted offsets")
    return x / (x @ x)


def measure_weights(w, setups):
    """Load of each shared setup error on the fitted slope."""
    labels = np.asarray(setups)
    return np.array([w[labels == key].sum() for key in np.unique(labels)])


def experiment(label, rows, is_pair, free_zero, rng):
    w = weights([r["factor"] for r in rows], [r["offset"] for r in rows] if free_zero else None)
    cluster = measure_weights(w, [r["setup"] for r in rows])
    # Each Venus difference contains two independent readings and two setups.
    # For a pair their Gaussian differences each have sqrt(2) times the input SD.
    multiplicity = math.sqrt(2) if is_pair else 1.0
    independent = multiplicity * (rng.standard_normal((TRIALS, len(w))) @ w)
    shared = multiplicity * (rng.standard_normal((TRIALS, len(cluster))) @ cluster)
    iw = multiplicity * np.linalg.norm(w)
    sw = multiplicity * np.linalg.norm(cluster)
    refs = {
        k: float(w @ [r[k] for r in rows])
        for k in ("refraction", "clock_error", "dated_modern", "historical_reference")
    }
    rows_out = []
    scenarios = [
        ("independent 30", 30, 0, False, 0),
        ("independent 60", 60, 0, False, 0),
        ("independent 90", 90, 0, False, 0),
        ("shared setup", 60, 30, True, 0),
        ("shared setup 120", 60, 120, True, 0),
        ("shared setup ignored", 60, 30, False, 0),
        ("20 percent excess refraction", 60, 30, True, 0.2 * refs["refraction"]),
        ("late clock", 60, 30, True, refs["clock_error"]),
    ]
    if is_pair:
        scenarios.append(("evening zero +30", 60, 30, True, 0 if free_zero else 30 * w.sum()))
    factors = np.array([r["factor"] for r in rows])
    injections = [
        (f"constant {p}" if p else "zero", p * factors, p) for p in (0, 12, 60, 120, 240, 300)
    ]
    for title, field in (
        ("dated DE441", "dated_modern"),
        ("historical scale", "historical_reference"),
    ):
        injections.append((title, np.array([r[field] for r in rows]), refs[field]))
    for scenario, reading_sd, setup_sd, include_setup, unmodeled in scenarios:
        error = reading_sd * independent + setup_sd * shared + unmodeled
        true_sd = math.hypot(reading_sd * iw, setup_sd * sw)
        se = math.hypot(reading_sd * iw, setup_sd * sw if include_setup else 0)
        half = CRITICAL * se
        # Classical power for a positive shift: the lower two-sided limit is > 0.
        calibrated = include_setup or setup_sd == 0
        limit = (half + NORMAL.inv_cdf(0.8) * true_sd) if calibrated and unmodeled == 0 else None
        base = dict(
            campaign=label,
            scenario=scenario,
            n=len(rows),
            trials=TRIALS,
            reading_sd=reading_sd,
            setup_sd=setup_sd,
            quoted_se=f"{se:.3f}",
            sampling_sd=f"{true_sd:.3f}",
            expected_bias=f"{unmodeled:.3f}",
            mean_recovery_error=f"{error.mean():.3f}",
            coverage_95=f"{(np.abs(error) <= half).mean():.5f}",
            false_positive_at_zero=f"{(np.abs(error) > half).mean():.5f}",
            linear_power80_horizontal_arcsec="" if limit is None else f"{limit:.3f}",
        )
        for name, injected, signal in injections:
            fitted = (w @ injected) + error
            rows_out.append(
                dict(
                    **base,
                    injection=name,
                    effective_horizontal_arcsec=f"{signal:.3f}",
                    positive_detection=f"{(fitted > half).mean():.5f}",
                    expected_positive_detection=f"{NORMAL.cdf((signal + unmodeled - half) / true_sd):.5f}",
                )
            )
    return rows_out


def study():
    earlier = early.read("mars-parallax-1583-readings.csv")
    earlier.extend(
        r for r in early.read("mars-parallax-1583-extension.csv") if r["use"] == "parallax"
    )
    mars1 = mars_design(earlier, extension.extend_sky(), early.evaluate)
    mars2 = mars_design(late.read("mars-parallax-readings.csv"), late.Sky(), late.evaluate)
    venus = venus_design()
    design = [
        dict(campaign=name, **r)
        for name, rows in (("Mars 1582-83", mars1), ("Mars 1587", mars2), ("Venus 1590", venus))
        for r in rows
    ]
    rng = np.random.default_rng(SEED)
    outputs = []
    for label, rows, pair, free in (
        ("Mars 1582-83", mars1, False, True),
        ("Mars 1587", mars2, False, True),
        ("Venus calibrated", venus, True, False),
        ("Venus free zero", venus, True, True),
    ):
        outputs.extend(experiment(label, rows, pair, free, rng))
    return design, outputs


def plot(path, results):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.7), sharey=True, layout="constrained")
    for ax, names, xmax, title in zip(
        axes,
        (("Mars 1582-83", "Mars 1587"), ("Venus calibrated", "Venus free zero")),
        (320, 800),
        ("Mars star distances", "Venus declination pairs"),
        strict=True,
    ):
        x = np.linspace(0, xmax, 301)
        for name, color in zip(names, ("#006b76", "#923f28"), strict=True):
            r = next(
                r for r in results if r["campaign"] == name and r["scenario"] == "shared setup"
            )
            se = float(r["quoted_se"])
            power = [NORMAL.cdf(t / se - CRITICAL) for t in x]
            ax.plot(x, power, color=color, label=name.removeprefix("Mars ").removeprefix("Venus "))
        ax.axhline(0.8, color="0.55", lw=0.8, ls="--")
        ax.set(
            xlim=(0, xmax), ylim=(0, 1.02), title=title, xlabel="Horizontal parallax (arcseconds)"
        )
        ax.legend(frameon=False, loc="lower right")
    axes[0].set_ylabel("Probability of a positive detection")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs/figures")
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    design, results = study()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("design", design), ("recovery", results)):
        write_csv(args.output / f"planetary-parallax-{name}.csv", list(rows[0]), rows)
    if args.figure:
        plot(args.output / "planetary-parallax-recovery.png", results)


if __name__ == "__main__":
    main()
