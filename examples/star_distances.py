"""Distances between fixed stars in Tycho's logs and the Progymnasmata, beside modern ones.

Runs offline from the files written by star_distances_select.py and
star_distances_catalog.py.

    python examples/star_distances.py --output docs/figures

The modern distance of two stars is the angle between their Hipparcos places
carried to the date by proper motion. For a dated log reading both places are
displaced by the annual aberration of that date. A printed distance has no
date: it is set beside the distance at the start of 1589, and the table gives
the range through which aberration moves that distance in a year.

Refraction raises both stars and brings them closer. Under the tangent law,
refraction K / tan(altitude), two stars at altitudes h1 and h2 that stand d
apart are seen closer by

    K * (sin h1 / sin h2 + sin h2 / sin h1 - 2 cos d) / sin d,

which is least when the altitudes are equal, 2 K tan(d / 2), whatever that
altitude is. A sextant distance carries no clock, so the altitudes are not
known. The least refraction needs none: a distance read through the air is
shorter than the modern one by at least that much. K is Bennett's refraction
at 45 degrees, 1010 hPa, and 10 degrees Celsius.

A night counts once for a pair of stars: the mean of its readings.
"""

import argparse
import csv
import functools
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
from meridian_stars import error_of, kept_of, shown
from refraction_tables import bennett
from solstice_altitudes import write_csv

HERE = Path(__file__).resolve().parent
K = float(bennett(45.0))  # Arcseconds.
GATE_ARCSEC = 600.0  # A value farther than 10 minutes from the modern distance is set aside.
EPOCH = mm.jd_ut(date(1589, 1, 1), 12)  # For the printed distances, which carry no date.
CIRCUITS = 217  # The last page of the circuits of reference stars.
TEST_PAIR = "alf Ari, alf Tau"
READINGS = ("recorded_reading", "repeated_reading")
ROW_FIELDS = [
    "id",
    "source_id",
    "printed_page",
    "julian_date",
    "period",
    "role",
    "pair",
    "first",
    "second",
    "expression",
    "logged_arcsec",
    "modern_arcsec",
    "minus_modern_arcsec",
    "least_refraction_arcsec",
    "after_least_refraction_arcsec",
    "status",
]
PRINTED_FIELDS = [
    "pair",
    "first",
    "second",
    "printed",
    "expression",
    "pages",
    "roles",
    "catalog_rows",
    "group",
    "printed_arcsec",
    "modern_arcsec",
    "minus_modern_arcsec",
    "aberration_low_arcsec",
    "aberration_high_arcsec",
    "least_refraction_arcsec",
    "after_least_refraction_arcsec",
    "status",
]
SUMMARY_FIELDS = [
    "set",
    "readings",
    "nights",
    "pairs",
    "median_arcsec",
    "mean_arcsec",
    "scatter_arcsec",
    "error_arcsec",
    "median_after_least_arcsec",
    "mean_after_least_arcsec",
    "longer_than_least",
]
PAIR_FIELDS = [
    "pair",
    "distance_degrees",
    "least_refraction_arcsec",
    "log_readings",
    "log_nights",
    "log_years",
    "log_periods",
    "log_median_arcsec",
    "log_mean_arcsec",
    "log_scatter_arcsec",
    "printed_values",
    "printed_mean_arcsec",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


@functools.cache
def stars():
    return {row["hip"]: row for row in read("star-distances-catalog.csv")}


def separation(first, second, jd, apparent=True):
    """Degrees between two stars at a date, displaced by aberration unless told otherwise."""
    found = [base.star_direction(stars()[str(hip)], jd) for hip in (first, second)]
    if apparent:
        found = [base.of_date(direction, jd) for direction in found]
    return float(np.rad2deg(np.arccos(np.clip(found[0] @ found[1], -1.0, 1.0))))


def contraction(first_height, second_height, distance):
    """Arcseconds by which refraction shortens a distance between stars at two altitudes."""
    first, second = (np.sin(np.deg2rad(height)) for height in (first_height, second_height))
    apart = np.deg2rad(distance)
    return float(K * (first / second + second / first - 2 * np.cos(apart)) / np.sin(apart))


def least_refraction(distance):
    """The least such shortening, that of two stars at one altitude."""
    return float(2 * K * np.tan(np.deg2rad(distance / 2)))


def dms(arcseconds):
    """An angle in degrees, minutes, and seconds to a tenth of a second."""
    tenths = round(float(arcseconds) * 10)
    degrees, rest = divmod(tenths, 36000)
    minutes, rest = divmod(rest, 600)
    return f"{degrees}° {minutes}′ {rest / 10:g}″"


def status_of(gap):
    return "kept" if abs(gap) <= GATE_ARCSEC else "set aside"


def row_records(rows):
    """Each log reading beside the modern distance of its date."""
    lines = []
    for row in rows:
        jd = mm.jd_ut(date.fromisoformat(row["julian_date"]), 24)
        modern = separation(row["first_hip"], row["second_hip"], jd) * 3600
        logged = float(Fraction(row["separation_arcseconds_exact"]))
        least = least_refraction(modern / 3600)
        lines.append(
            {field: row[field] for field in ROW_FIELDS[:10]}
            | {
                "logged_arcsec": shown(logged),
                "modern_arcsec": shown(modern),
                "minus_modern_arcsec": shown(logged - modern),
                "least_refraction_arcsec": shown(least),
                "after_least_refraction_arcsec": shown(logged - modern + least),
                "status": status_of(logged - modern),
            }
        )
    return lines


def aberration_range(first, second):
    """The least and greatest change that aberration makes in a distance through a year."""
    changes = [
        (separation(first, second, jd) - separation(first, second, jd, apparent=False)) * 3600
        for jd in EPOCH + np.arange(0.0, 366.0, 5.0)
    ]
    return min(changes), max(changes)


def printed_records(rows):
    """Each distinct printed distance of a pair beside the modern distance at the start of 1589."""
    groups = {}
    for row in rows:
        groups.setdefault((row["pair"], row["separation_arcseconds_exact"]), []).append(row)
    lines = []
    for (pair, value), members in groups.items():
        head = members[0]
        pages = sorted({int(member["printed_page"]) for member in members})
        modern = separation(head["first_hip"], head["second_hip"], EPOCH, apparent=False) * 3600
        low, high = aberration_range(head["first_hip"], head["second_hip"])
        stated = float(Fraction(value))
        least = least_refraction(modern / 3600)
        lines.append(
            {
                "pair": pair,
                "first": head["first"],
                "second": head["second"],
                "printed": dms(stated),
                "expression": head["expression"],
                "pages": "; ".join(str(page) for page in pages),
                "roles": "; ".join(sorted({member["role"] for member in members})),
                "catalog_rows": len(members),
                "group": "circuits" if pages[0] <= CIRCUITS else "other",
                "printed_arcsec": shown(stated),
                "modern_arcsec": shown(modern),
                "minus_modern_arcsec": shown(stated - modern),
                "aberration_low_arcsec": shown(low),
                "aberration_high_arcsec": shown(high),
                "least_refraction_arcsec": shown(least),
                "after_least_refraction_arcsec": shown(stated - modern + least),
                "status": status_of(stated - modern),
            }
        )
    return lines


def units(lines, by_night=True):
    """The difference and the difference after the least refraction, by pair and night or by pair."""
    found = {}
    for line in kept_of(lines):
        key = (line["pair"], line.get("julian_date", ""))
        values = (float(line["minus_modern_arcsec"]), float(line["after_least_refraction_arcsec"]))
        found.setdefault(key, []).append(values)
    means = {key: np.mean(values, axis=0) for key, values in found.items()}
    if by_night:
        return means
    pairs = {}
    for (pair, _night), value in means.items():
        pairs.setdefault(pair, []).append(value)
    return {pair: np.mean(values, axis=0) for pair, values in pairs.items()}


def measure(name, lines, by_night=True):
    """Counts of the kept rows of a set and the differences of its nights, or of its pairs."""
    kept = kept_of(lines)
    found = np.array(list(units(lines, by_night).values())).reshape(-1, 2)
    gaps, after = found[:, 0], found[:, 1]
    some = len(gaps) > 0
    return {
        "set": name,
        "readings": len(kept),
        "nights": len(gaps) if by_night else "",
        "pairs": len({line["pair"] for line in kept}),
        "median_arcsec": shown(float(np.median(gaps))) if some else "",
        "mean_arcsec": shown(float(np.mean(gaps))) if some else "",
        "scatter_arcsec": shown(float(np.std(gaps, ddof=1))) if len(gaps) > 1 else "",
        "error_arcsec": shown(error_of(gaps)),
        "median_after_least_arcsec": shown(float(np.median(after))) if some else "",
        "mean_after_least_arcsec": shown(float(np.mean(after))) if some else "",
        "longer_than_least": int(np.sum(after > 0)),
    }


def summary_rows(lines, printed):
    """The sets of log readings, by night, and of printed distances, by pair."""
    hven = [line for line in lines if line["period"] == "Hven"]
    test = [line for line in hven if line["pair"] == TEST_PAIR]
    sets = [("logs: every kept reading", lines)]
    sets += [
        (f"logs: {period}", [line for line in lines if line["period"] == period])
        for period in ("before Hven", "Hven", "after Hven")
    ]
    sets += [
        ("logs on Hven: readings", [line for line in hven if line["role"] in READINGS]),
        (
            "logs on Hven: tests of an instrument",
            [line for line in hven if line["role"] not in READINGS],
        ),
        (f"logs on Hven: {TEST_PAIR}", test),
        ("logs on Hven: other pairs", [line for line in hven if line["pair"] != TEST_PAIR]),
    ]
    sets += [
        (
            f"logs on Hven: {TEST_PAIR}, {year}",
            [line for line in test if line["julian_date"][:4] == year],
        )
        for year in sorted({line["julian_date"][:4] for line in kept_of(test)})
    ]
    rows = [measure(name, chosen) for name, chosen in sets if kept_of(chosen)]
    circuits = [line for line in printed if line["group"] == "circuits"]
    others = [line for line in printed if line["group"] == "other"]
    for name, chosen in (
        ("printed: every kept distance", printed),
        ("printed: circuits of reference stars", circuits),
        ("printed: other distances", others),
        (f"printed: {TEST_PAIR}", [line for line in printed if line["pair"] == TEST_PAIR]),
    ):
        if kept_of(chosen):
            rows.append(measure(name, chosen, by_night=False))
    return rows


def pair_rows(lines, printed):
    """Each pair of stars: its log nights and its printed values."""
    rows = []
    for pair in sorted({line["pair"] for line in kept_of(lines) + kept_of(printed)}):
        logged = [line for line in kept_of(lines) if line["pair"] == pair]
        stated = [line for line in kept_of(printed) if line["pair"] == pair]
        first, second = (stars_by_name()[name] for name in pair.split(", "))
        distance = separation(first, second, EPOCH, apparent=False)
        found = measure(pair, logged)
        years = sorted({line["julian_date"][:4] for line in logged})
        rows.append(
            {
                "pair": pair,
                "distance_degrees": shown(distance, 3),
                "least_refraction_arcsec": shown(least_refraction(distance)),
                "log_readings": found["readings"] or "",
                "log_nights": found["nights"] or "",
                "log_years": (years[0] if years[0] == years[-1] else f"{years[0]}–{years[-1]}")
                if years
                else "",
                "log_periods": "; ".join(sorted({line["period"] for line in logged})),
                "log_median_arcsec": found["median_arcsec"],
                "log_mean_arcsec": found["mean_arcsec"],
                "log_scatter_arcsec": found["scatter_arcsec"],
                "printed_values": "; ".join(line["printed"] for line in stated),
                "printed_mean_arcsec": measure(pair, stated, by_night=False)["mean_arcsec"],
            }
        )
    return rows


@functools.cache
def stars_by_name():
    return {row["star"]: row["hip"] for row in stars().values()}


@functools.cache
def study():
    lines = row_records(read("star-distances-readings.csv"))
    printed = printed_records(read("star-distances-printed.csv"))
    return {
        "rows": (ROW_FIELDS, lines),
        "printed": (PRINTED_FIELDS, printed),
        "summary": (SUMMARY_FIELDS, summary_rows(lines, printed)),
        "pairs": (PAIR_FIELDS, pair_rows(lines, printed)),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"star-distances-{name}.csv", fields, rows)
    return tables


def year_of(day):
    when = date.fromisoformat(day)
    return when.year + (when.timetuple().tm_yday - 1) / 365.25


def plot(plt, output, tables):
    """Every pair against its distance, and the pair Tycho tests his sextants on by date."""
    ink, quiet, blue, red, gold = "#263445", "#89939f", "#00699a", "#c8553d", "#b7791f"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 5.6), layout="constrained")
    lines, printed = tables["rows"][1], tables["printed"][1]
    span = np.linspace(2.0, 100.0, 200)
    left.plot(span, [-least_refraction(apart) for apart in span], color=ink, lw=1.4)
    left.axhline(0, color=quiet, lw=0.8, ls="--")
    for period, color, fill, name in (
        ("Hven", blue, blue, "Log nights on Hven"),
        ("before Hven", quiet, "none", "Log nights before and after Hven"),
        ("after Hven", quiet, "none", None),
    ):
        chosen = [line for line in lines if line["period"] == period]
        found = units(chosen)
        far = {
            (line["pair"], line["julian_date"]): float(line["modern_arcsec"]) / 3600
            for line in kept_of(chosen)
        }
        left.plot(
            [far[key] for key in found],
            [value[0] for value in found.values()],
            "o",
            ms=5.5,
            mfc=fill,
            mec=color,
            mew=1.1,
            alpha=0.85,
            label=name,
        )
    stated = kept_of(printed)
    left.plot(
        [float(line["modern_arcsec"]) / 3600 for line in stated],
        [float(line["minus_modern_arcsec"]) for line in stated],
        "s",
        ms=5.5,
        mfc=red,
        mec="white",
        mew=0.8,
        label="Printed in the Progymnasmata",
    )
    left.annotate(
        "least refraction",
        (68, -least_refraction(68)),
        xytext=(0, -16),
        textcoords="offset points",
        color=ink,
        fontsize=9,
    )
    left.set_xlabel("Modern distance of the two stars (degrees)")
    left.set_ylabel("Tycho's distance minus the modern distance (arcseconds)")
    left.set_title("Distances between named stars", loc="left", fontsize=11, color=ink)
    left.legend(frameon=False, fontsize=9, loc="upper right")

    test = [
        line for line in kept_of(lines) if line["pair"] == TEST_PAIR and line["period"] == "Hven"
    ]
    right.plot(
        [year_of(line["julian_date"]) for line in test],
        [float(line["minus_modern_arcsec"]) for line in test],
        "o",
        ms=3.5,
        color=quiet,
        alpha=0.7,
        label="Readings",
    )
    found = units(test)
    right.plot(
        [year_of(night) for _pair, night in found],
        [value[0] for value in found.values()],
        "o",
        ms=6.5,
        mfc=blue,
        mec="white",
        mew=0.8,
        label="Night means",
    )
    least = float(np.mean([float(line["least_refraction_arcsec"]) for line in test]))
    right.axhline(0, color=quiet, lw=0.8, ls="--")
    right.axhline(-least, color=ink, lw=1.4)
    years = right.get_xlim()
    for line in stated:
        if line["pair"] == TEST_PAIR:
            right.axhline(float(line["minus_modern_arcsec"]), color=gold, lw=1.2)
    right.annotate(
        "least refraction",
        (years[0], -least),
        xytext=(4, -12),
        textcoords="offset points",
        color=ink,
        fontsize=9,
    )
    right.annotate(
        "modern distance",
        (years[0], 0),
        xytext=(4, 4),
        textcoords="offset points",
        color=quiet,
        fontsize=9,
    )
    right.plot([], [], color=gold, lw=1.2, label="Printed in the Progymnasmata")
    right.set_xlabel("Year")
    right.set_ylabel("Reading minus the modern distance (arcseconds)")
    right.set_title("Aldebaran and the bright star of Aries", loc="left", fontsize=11, color=ink)
    right.legend(frameon=False, fontsize=9, loc="upper left")
    for axis in (left, right):
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.grid(axis="y", color="#e3e6ea", lw=0.6)
    fig.savefig(output / "star-distances.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    whole = tables["summary"][1][0]
    dates = {row["julian_date"] for row in kept_of(tables["rows"][1])}
    print(
        f"{whole['readings']} log readings of {whole['pairs']} pairs on {len(dates)} dates "
        f"({whole['nights']} pair/date groups): "
        f"median {whole['median_arcsec']}″ from the modern distance, "
        f"{whole['median_after_least_arcsec']}″ after the least refraction"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
