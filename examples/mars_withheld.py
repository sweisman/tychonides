"""Predict Mars longitudes after withholding each whole opposition from a two-angle refit."""

import argparse
import sqlite3
from collections import Counter
from contextlib import closing
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import longomontanus_mars as mars
import longomontanus_mars_select as selection
import mars_1600
import mars_model as mm
from printed_predictions import write_csv

FIGURES = mars.HERE.parent / "docs" / "figures"
CAMPAIGNS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
# XII p. 453 gives this intermediate and its explicitly parallax-corrected successor.
BEFORE_PARALLAX = "assertion-v12-f9acb381e9dd52684f3f"


def select():
    """Use the date and reduction reviews before looking at any calculated longitude."""
    mean_dates = {
        (r["opposition"], r["reported_julian_date"])
        for r in mars.read("mars-opposition-reduction-epochs.csv")
        if r["reported_julian_date"]
    }
    tenth = {
        r["longitude_id"]: r for r in mars_1600.sessions() if r["scenario"] == "source reading"
    }
    repeats = {r["repeat_id"] for r in tenth.values() if r["repeat_id"]}
    late_cache = {r["jd_ut"]: float(r["longitude_degrees"]) for r in mars.read(mars_1600.CACHE)}
    cache = mars.load_ephemeris()
    selected, excluded = [], []
    for src in mars.observations():
        campaign = src["opposition"]
        if not campaign:
            continue
        identifier = src["longitude_id"]
        date = src["julian_date"]
        row = {
            k: src[k]
            for k in (
                "opposition",
                "source_id",
                "printed_page",
                "longitude_id",
                "longitude_expression",
                "longitude_degrees_exact",
                "role",
                "epoch_id",
                "epoch_expression",
            )
        }
        reason = ""
        if campaign == "X":
            if identifier in repeats:
                reason = "repeated in the March summary"
            else:
                session = tenth[identifier]
                date = session["julian_epoch_date"]
                if session["epoch_basis"] != "printed hour":
                    reason = session["epoch_basis"]
        elif (campaign, date) in mean_dates:
            reason = "date of a calculated mean opposition"
        elif src["source_id"] == "tycho-oo-12" and src["printed_page"] == "291":
            reason = "1593 collected positions with separate date and clock conventions"
        elif not src["time_basis"].startswith("printed"):
            reason = src["time_basis"]
        elif identifier == BEFORE_PARALLAX:
            reason = "apparent intermediate before the printed parallax correction"
        row["selection_date"] = src["julian_date"]
        if reason:
            excluded.append(row | {"reason": reason})
            continue
        if campaign == "X":
            jd = session["instants"][1]
            modern = late_cache[f"{jd:.6f}"]
            local_hour = session["start_hour"]
            basis = session["calendar"] + " date, printed hour at " + session["meridian"]
        else:
            jd = src["jd_ut"]
            modern, _ = mars.cached(cache, identifier, jd)
            local_hour = str(mm.clock(src["daypart"], src["epoch_seconds"])[0])
            basis = src["time_basis"] + ", Uraniborg meridian assumed"
        selected.append(
            row
            | {
                "julian_date": date,
                "local_hours_from_midnight": local_hour,
                "time_basis": basis,
                "jd_ut": jd,
                "observed": float(Fraction(src["longitude_degrees_exact"])),
                "de441": modern,
            }
        )
    return selected, excluded


def weights(rows):
    """Each campaign weighs one. Its dates share that weight, as do the rows of one date."""
    dates = Counter((r["opposition"], r["julian_date"]) for r in rows)
    counts = Counter(campaign for campaign, _ in dates)
    return np.array(
        [1 / (counts[r["opposition"]] * dates[r["opposition"], r["julian_date"]]) for r in rows]
    )


def predict(days, delta):
    theory = mars.Theory(mars.items(), mars.sun())
    theory.longitude0 += delta[0]
    theory.apogee0 += delta[1]
    return np.array([theory.place(d)["longitude"] for d in days])


def differences(prediction, observation):
    return mm.wrapped(prediction - observation) * 60


def fit(training, start=(0.0, 0.0)):
    days = [mars.table_days(r["jd_ut"]) for r in training]
    observed = np.array([r["observed"] for r in training])
    scale = np.sqrt(weights(training))

    def residuals(delta):
        return scale * differences(predict(days, delta), observed)

    def jacobian(delta):
        # A fixed step sidesteps roundoff in the 1,600-year mean-motion calculation.
        step = 0.001
        return np.column_stack(
            [
                (residuals(delta + axis) - residuals(delta - axis)) / (2 * step)
                for axis in np.eye(2) * step
            ]
        )

    result = least_squares(residuals, start, jac=jacobian, bounds=(-5, 5))
    if not result.success or np.any(result.active_mask) or np.linalg.matrix_rank(result.jac) != 2:
        raise ValueError("Two independent interior epoch adjustments were not obtained")
    return result.x, float(np.linalg.cond(result.jac))


def rms(residuals, w):
    return float(np.sqrt(np.average(np.square(residuals), weights=w)))


def fold(rows, withheld):
    training = [r for r in rows if r["opposition"] != withheld]
    testing = [r for r in rows if r["opposition"] == withheld]
    delta, condition = fit(training)
    summary = dict(
        opposition=withheld,
        mean_longitude_shift_arcmin=60 * delta[0],
        apogee_shift_arcmin=60 * delta[1],
        jacobian_condition=condition,
    )
    predicted_rows = []
    for group, sample in (("training", training), ("withheld", testing)):
        w = weights(sample)
        days = [mars.table_days(r["jd_ut"]) for r in sample]
        obs = np.array([r["observed"] for r in sample])
        refit = predict(days, delta)
        published = predict(days, (0, 0))
        modern = np.array([r["de441"] for r in sample])
        summary[group + "_rows"] = len(sample)
        summary[group + "_dates"] = len({r["julian_date"] for r in sample})
        for key, prediction in (("printed", published), ("refitted", refit), ("de441", modern)):
            diff = differences(prediction, obs)
            summary[group + "_" + key + "_rms_arcmin"] = rms(diff, w)
            if group == "withheld":
                summary["withheld_" + key + "_mean_arcmin"] = float(np.average(diff, weights=w))
        if group == "withheld":
            for r, weight, fixed, fitted in zip(sample, w, published, refit, strict=True):
                record = {k: v for k, v in r.items() if k not in ("observed", "de441")}
                record.update(campaign_weight=weight)
                for name, value in (
                    ("printed", fixed),
                    ("refitted", fitted),
                    ("de441", r["de441"]),
                ):
                    record[name + "_longitude_deg"] = value
                    record[name + "_minus_log_arcmin"] = differences(value, r["observed"])
                predicted_rows.append(record)
    return summary, predicted_rows


def verify_catalog(db, rows):
    found, _, _ = selection.observations(db)
    by_id = {r["longitude_id"]: r for r in found}
    near = {r["longitude_id"] for r in found if r["opposition"]}
    if {r["longitude_id"] for r in rows} != near:
        raise ValueError("Catalog opposition selection differs from the study inputs")
    for r in rows:
        src = by_id[r["longitude_id"]]
        keys = (
            "source_id",
            "printed_page",
            "opposition",
            "longitude_expression",
            "longitude_degrees_exact",
            "role",
            "epoch_id",
            "epoch_expression",
        )
        if any(str(src[k]) != r[k] for k in keys) or str(src["julian_date"]) != r["selection_date"]:
            raise ValueError("Source mismatch for " + r["longitude_id"])


def write_tables(output, db=None, figure=False):
    rows, exclusions = select()
    if db is not None:
        verify_catalog(db, rows + exclusions)
    folds, predictions = [], []
    for campaign in CAMPAIGNS:
        stats, values = fold(rows, campaign)
        folds.append(stats)
        predictions.extend(values)
    output.mkdir(exist_ok=True, parents=True)
    for name, records in (
        ("folds", folds),
        ("predictions", predictions),
        ("exclusions", exclusions),
    ):
        table = [
            {k: f"{v:.8f}" if isinstance(v, float) else v for k, v in row.items()}
            for row in records
        ]
        write_csv(output / f"mars-withheld-{name}.csv", table[0].keys(), table)
    if figure:
        from matplotlib import pyplot as plt

        fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
        years = {r["number"]: r["year"] for r in mars.read("mars-oppositions.csv")}
        x = np.arange(len(folds))
        for offset, name, title, marker, color in (
            (-0.2, "printed", "Printed epochs", "s", "#845126"),
            (0, "refitted", "Epochs fitted to nine other campaigns", "o", "#186878"),
            (0.2, "de441", "DE441", "^", "#515267"),
        ):
            ax.scatter(
                x + offset,
                [r["withheld_" + name + "_rms_arcmin"] for r in folds],
                label=title,
                marker=marker,
                color=color,
            )
        ax.set_xticks(x, [years[r["opposition"]] for r in folds])
        ax.set(
            xlabel="Withheld opposition", ylabel="Longitude RMS difference (arcmin)", ylim=(0, None)
        )
        ax.grid(axis="y", alpha=0.25)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncols=3, fontsize=8)
        fig.savefig(output / "mars-withheld-rms.png", dpi=160)
        plt.close(fig)
    return folds, predictions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    if args.catalog:
        with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            write_tables(args.output, db, args.figure)
    else:
        write_tables(args.output, figure=args.figure)
