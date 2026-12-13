"""Track Riccioli's Bologna prediction through the clock and solar tables."""

import argparse
import calendar
import csv
import math
import sqlite3
from contextlib import closing
from datetime import date
from fractions import Fraction as F
from pathlib import Path

if __package__:
    from . import bologna_noons as b
else:
    import bologna_noons as b

FOCUS = "1656-03-23"
FORMS = ("circular", "elliptical")
CLOCKS = (
    "Table 13 interpolated",
    "Table 12",
    "Table 13 for 1736",
    "Nearest minute",
    "No time adjustment",
    "Reverse adjustment",
)
SENSITIVITY = ("Lower folded degree", "Upper folded degree", "Common year")


def observed(db, control):
    """Keep both accounts of the observation separate from the prediction."""

    def load(ids):
        return [
            F(
                db.execute(
                    "SELECT value_exact FROM catalogue WHERE id=?", (identifier,)
                ).fetchone()[0]
            )
            for identifier in ids
        ]

    labels = ("lower_tangent", "center_zenith_distance", "declination", "gnomon_longitude")
    chap3 = [
        "assertion-sriccioli-astronomia-reformata-" + suffix
        for suffix in (
            "26b89127e272ec34711c",
            "e929e867ebf54f29812e",
            "edf4d891404ff3c7bde6",
            "f4184925f05b8aada6a3",
        )
    ]
    output = []
    for page, ids in [(14, chap3), (27, [control[key]["quantity_id"] for key in labels])]:
        lower, center, dec, longitude = load(ids)
        zenith = math.degrees(math.atan(float(lower) / 100000)) * 3600
        implied = 44 * 3600 + 30 * 60 + 20 - center
        eps = math.radians((23 * 3600 + 30 * 60 + 20) / 3600)
        x = math.sin(math.radians(float(dec) / 3600)) / math.sin(eps)
        output.append(
            dict(
                page=page,
                ids=" ".join(ids),
                lower_tangent=lower,
                tangent_angle_arcsec=round(zenith, 3),
                center_arcsec=center,
                implied_declination_arcsec=implied,
                declination_arcsec=dec,
                printed_longitude_arcsec=longitude,
                from_declination_arcsec=round(3600 * math.degrees(math.asin(x)), 3),
            )
        )
    return output


def increment(seconds, table):
    """Use the printed hour column divided by 60 and 3600, including its rounding."""
    minutes, remain = divmod(abs(seconds), 60)
    amount = (table["hour", minutes][0] / 60 if minutes else 0) + (
        table["hour", remain][0] / 3600 if remain else 0
    )
    return -amount if seconds < 0 else amount


def trace(day, form, table, clocks, perpetual, control):
    base, adjust, mean, apogee, _, _ = b.predict(day, form, table, clocks)
    target = b.original.longitude(control["prediction"])
    base_mean = (mean - increment(adjust, table)) % b.TURN
    _, other, *_ = b.predict(day, form, table, clocks, perpetual)

    def position(seconds):
        loc = (base_mean + increment(seconds, table)) % b.TURN
        return loc + b.equation(loc - apogee, form, lambda *k: table[k][0])

    # Diagnostic inverse only. Use the local slope at the calculated place,
    # never the printed target to choose a setting or a table row.
    speed = b.difference(position(adjust + 60), position(adjust - 60)) / 120
    shift = b.difference(target, base) / speed
    cases = list(
        zip(
            CLOCKS,
            [
                adjust,
                other,
                round(b.equal_time(base, 1736, clocks)),
                60 * round(adjust / 60),
                0,
                -adjust,
            ],
            strict=True,
        )
    )
    cases.extend(
        (name, adjust) for name in SENSITIVITY if name != "Common year" or day.year == 1656
    )
    for name, seconds in cases:
        ids = set()

        def get(*key, source=table, touched=ids):
            value, uid = source[key]
            touched.add(uid)
            return value

        m = (
            get("epoch", "mean Sun")
            + get("year", day.year - 1601, "mean Sun")
            + get("day", day.day)
        )
        m += get("month", day.month - 1, calendar.isleap(day.year) and name != "Common year")
        aps = (
            get("epoch", "Sun apogee")
            + get("year", day.year - 1601, "Sun apogee")
            + (day.month - 1) * get("apogee per month")
        )
        offset = increment(seconds, table)
        for n in divmod(abs(seconds), 60):
            if n:
                get("hour", n)
        loc = (m + offset) % b.TURN
        simple = (loc - aps) % b.TURN
        folded = min(simple, b.TURN - simple) / 3600
        sign = int(folded // 30)
        degree = int(folded % 30)
        first, last = get(form, sign, degree), get(form, sign, degree + 1)
        equation = b.equation(simple, form, get)
        if name in SENSITIVITY[:2]:
            equation = (first if name == SENSITIVITY[0] else last) * (
                -1 if simple < b.TURN / 2 else 1
            )
        result = (loc + equation) % b.TURN
        if name == CLOCKS[0] and result != base:
            raise ValueError(f"Different reconstruction on {day}")

        def decimal(x):
            return round(float(x), 4)

        yield dict(
            date=day.isoformat(),
            form=form,
            trial=name,
            seconds_from_noon=seconds,
            mean_before_clock_arcsec=decimal(m % b.TURN),
            motion_from_clock_arcsec=decimal(offset),
            mean_arcsec=decimal(loc),
            apogee_arcsec=aps,
            anomaly_arcsec=decimal(simple),
            folded_degrees=decimal(folded),
            first_degree=int(folded),
            first_equation_arcsec=first,
            next_equation_arcsec=last,
            signed_equation_arcsec=decimal(equation),
            calculated_arcsec=decimal(result),
            printed_prediction_arcsec=target,
            calculation_minus_printed_arcsec=decimal(b.difference(result, target)),
            change_from_reference_arcsec=decimal(b.difference(result, base)),
            reference_clock_equivalent_shift_s=decimal(shift) if name == CLOCKS[0] else "",
            prediction_id=control["prediction"]["quantity_id"],
            solar_cell_ids=" ".join(sorted(ids)),
        )


def study(db):
    controls = b.original.inputs(db)
    table = b.solar_tables(db)
    almanac = b.clock.study(db)
    clocks = {
        (r["year"], b.clock.SIGNS.index(r["zodiac_sign"]), r["degree"]): r["adopted_signed_seconds"]
        for r in almanac
    }
    components = b.clock.components(db)
    trials = []
    for day, row in sorted(controls.items()):
        for form in FORMS:
            trials.extend(trace(date.fromisoformat(day), form, table, clocks, components, row))
    return trials, observed(db, controls[FOCUS])


def plot(rows, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.85))
    fig.subplots_adjust(left=0.111, right=0.979, wspace=0.545, top=0.79, bottom=0.173)
    ink = "#143447"
    fig.text(
        0.067,
        0.913,
        "Bologna  ·  What changes the March 23 prediction?",
        color=ink,
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.067,
        0.85,
        "Differences from Riccioli's printed predictions, in arcseconds of longitude. Zero indicates agreement.",
        color=ink,
        fontsize=11.5,
    )
    for ax, title in zip(axes, ["Ten selected noons", "March 23, 1656 only"], strict=True):
        ax.set_title(title, loc="left", color=ink, weight="bold", fontsize=13)
        ax.set_facecolor("#f6f8f9")
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dde4e9")
        ax.spines[:].set_visible(False)
        ax.axvline(0, color="#384b59", ls=":", lw=1)
        ax.tick_params(length=0, pad=6, labelcolor=ink)
        ax.set_xlabel("Calculation minus print (arcseconds)")
    for i, (form, color) in enumerate(zip(FORMS, ["#1d6894", "#ab4d20"], strict=True)):
        by_date = [r for r in rows if r["form"] == form and r["trial"] == CLOCKS[0]]
        on_day = [
            r
            for r in rows
            if r["form"] == form and r["date"] == FOCUS and r["trial"] != "Common year"
        ]
        for ax, selection, labels in [
            (axes[0], by_date, [r["date"] for r in by_date]),
            (
                axes[1],
                on_day,
                [
                    "Table 13, both years",
                    "Table 12",
                    "Table 13, 1736",
                    "Nearest minute",
                    "No adjustment",
                    "Reverse sign",
                    "Lower degree",
                    "Upper degree",
                ],
            ),
        ]:
            ax.set_yticks(range(len(labels)), labels, fontsize=10)
            ax.set_ylim(len(labels) - 0.45, -0.55)
            ax.scatter(
                [r["calculation_minus_printed_arcsec"] for r in selection],
                [j + (i - 0.5) * 0.3 for j in range(len(labels))],
                c=color,
                marker=["o", "^"][i],
                label=form.capitalize(),
                s=49,
                zorder=4,
            )
    n = [r["date"] for r in by_date].index(FOCUS)
    axes[0].axhspan(n - 0.45, n + 0.45, color="#f3e4c4")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.savefig(path, dpi=166)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=b.FIGURES)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows, observation = study(db)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, items in [("bologna-arguments", rows), ("bologna-arguments-observed", observation)]:
        with (args.output / (name + ".csv")).open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(items[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(items)
    plot(rows, args.output / "bologna-arguments.png")


if __name__ == "__main__":
    main()
