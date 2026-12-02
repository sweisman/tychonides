"""Set the meridian altitudes of named stars in Tycho's logs beside their modern places.

The readings come from meridian-stars-altitudes.csv and Tycho's statement
about Spica from meridian-stars-inputs.csv, which meridian_stars_select.py
builds from the catalog. The modern places come from
meridian-stars-catalog.csv, which meridian_stars_catalog.py caches from the
Hipparcos new reduction. The Sun's noon altitudes are those of sun_year.py.

    python examples/meridian_stars.py --output docs/figures

A star on the meridian stands at an altitude that its declination and the
latitude of the observer fix, with no clock. The rules below were fixed before
any difference was computed.

1. The declination of each star is that of the date of the reading: the
   Hipparcos place carried back by its proper motion, precessed to the equator
   of date, with nutation and annual aberration.
2. The modern altitude is the meridian altitude of that declination at the
   modern latitude of Uraniborg, raised by the refraction of Bennett at
   standard conditions. A star crosses south of the zenith when its
   declination is less than the latitude and north of it otherwise. A heading
   that says "minimum" is the crossing below the pole.
3. All source-selected Hven altitudes enter the comparison.
4. The latitude that a row gives is the one at which the modern declination
   and a table of refraction return its altitude.

The readings of a star on one night count as one value, their mean.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
import functools
from datetime import date
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
import sun_year
from moon_parallax import refracted
from planetary_parallax import LATITUDE
from refraction_tables import COLD, bennett
from solstice_altitudes import printed, write_csv

HERE = Path(__file__).parent
J2000 = 2451545.0
BASE_LATITUDE = 55 + 54 / 60  # Latitudes are given in seconds past 55° 54′.
SPICA = "65474"
SPICA_BEFORE = "1586-03"  # Tycho's statement is of "around the beginning of the year 1586".
LOW = 20.0  # Tycho's table of the stars' refraction ends at this altitude.
BANDS = (
    (0, 25, "below 25°"),
    (25, 45, "25° to 45°"),
    (45, 60, "45° to 60°"),
    (60, 91, "above 60°"),
)
SIDES = ("south", "north", "below the pole")
SIDE_NAMES = {
    "south": "south of the zenith",
    "north": "north of the zenith",
    "below the pole": "below the pole",
}
ROW_FIELDS = [
    "id",
    "julian_date",
    "source_id",
    "printed_page",
    "subject",
    "star",
    "hip",
    "culmination",
    "side",
    "instrument",
    "altitude_degrees",
    "declination_degrees",
    "refraction_arcsec",
    "modern_altitude_degrees",
    "log_minus_modern_arcsec",
    "latitude_seconds",
    "status",
]
SUMMARY_FIELDS = [
    "set",
    "rows",
    "nights",
    "stars",
    "dates",
    "median_arcsec",
    "mean_arcsec",
    "scatter_arcsec",
    "error_arcsec",
    "mean_of_stars_arcsec",
    "within_30_arcsec",
    "within_60_arcsec",
    "latitude_seconds",
]
STAR_FIELDS = [
    "hip",
    "star",
    "names",
    "side",
    "rows",
    "rows_kept",
    "nights",
    "first_year",
    "last_year",
    "altitude_degrees",
    "median_arcsec",
    "mean_arcsec",
    "scatter_arcsec",
    "error_arcsec",
]
SUN_FIELDS = [
    "set",
    "star_rows",
    "star_nights",
    "stars",
    "star_median_arcsec",
    "star_error_arcsec",
    "sun_days",
    "sun_median_arcsec",
    "sun_error_arcsec",
]
SHIFT_FIELDS = [
    "years",
    "stars_shared",
    "star_shift_arcsec",
    "star_shift_error_arcsec",
    "sun_shift_arcsec",
    "sun_shift_error_arcsec",
]
SPICA_FIELDS = [
    "quantity",
    "tycho_arcsec",
    "log_arcsec",
    "log_rows",
    "modern_arcsec",
    "tycho_minus_modern_arcsec",
]
LATITUDE_FIELDS = [
    "set",
    "rows",
    "nights",
    "latitude_seconds",
    "error_seconds",
    "latitude_tycho_table_seconds",
]
LOW_FIELDS = [
    "julian_date",
    "star",
    "side",
    "instrument",
    "altitude_degrees",
    "log_minus_modern_arcsec",
    "shown_refraction_arcsec",
    "modern_refraction_arcsec",
    "cold_refraction_arcsec",
    "tycho_table_arcsec",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def nutation(jd):
    """Nutation in longitude and in obliquity in arcseconds, from the four largest terms.

    Meeus, Astronomical Algorithms, chapter 22.
    """
    centuries = (jd - J2000) / 36525
    node = np.deg2rad(125.04452 - 1934.136261 * centuries)
    sun = np.deg2rad(280.4665 + 36000.7698 * centuries)
    moon = np.deg2rad(218.3165 + 481267.8813 * centuries)
    longitude = (
        -17.20 * np.sin(node)
        - 1.32 * np.sin(2 * sun)
        - 0.23 * np.sin(2 * moon)
        + 0.21 * np.sin(2 * node)
    )
    obliquity = (
        9.20 * np.cos(node)
        + 0.57 * np.cos(2 * sun)
        + 0.10 * np.cos(2 * moon)
        - 0.09 * np.cos(2 * node)
    )
    return float(longitude), float(obliquity)


def declination(star, jd, *, aberration=True):
    """Apparent declination of a star in degrees on the equator of a date.

    The place is carried by its proper motion, precessed, and displaced by
    annual aberration and by nutation. Disable aberration to isolate its
    contribution while keeping the other corrections identical.
    """
    direction = base.star_direction(star, jd)
    seen = base.of_date(direction, jd) if aberration else base.precession(jd) @ direction
    ascension = np.arctan2(seen[1], seen[0])
    longitude, obliquity = nutation(jd)
    tilt = np.deg2rad(23.4392911 - 0.0130042 * (jd - J2000) / 36525)
    shift = np.sin(tilt) * np.cos(ascension) * longitude + np.sin(ascension) * obliquity
    return float(np.rad2deg(np.arcsin(seen[2])) + shift / 3600)


def crossing(declination_degrees, culmination):
    """The side of a meridian crossing and the airless altitude of the star there."""
    latitude = float(np.rad2deg(LATITUDE))
    if culmination == "lower":
        return "below the pole", latitude + declination_degrees - 90
    if declination_degrees > latitude:
        return "north", 90 + latitude - declination_degrees
    return "south", 90 - latitude + declination_degrees


def modern_refraction(altitude):
    """Arcseconds of refraction at an apparent altitude, by Bennett at standard conditions."""
    return float(bennett(altitude))


@functools.cache
def tycho_table():
    return printed("fixed stars")


def tycho_refraction(altitude):
    """Arcseconds of refraction in Tycho's table for the fixed stars, which ends at 20°."""
    return tycho_table()(altitude)


def latitude_from(seen, declination_degrees, side, refraction=modern_refraction):
    """The latitude in degrees at which a star of a declination shows an apparent altitude."""
    true = seen - refraction(seen) / 3600
    if side == "south":
        return 90 + declination_degrees - true
    if side == "north":
        return true - 90 + declination_degrees
    return true + 90 - declination_degrees


def pair_latitude(upper, lower, upper_declination, lower_declination, refraction):
    """The latitude from a star's crossings above and below the pole.

    Above the pole the star stands at the latitude plus its polar distance and
    below it at the latitude less that distance. The declinations enter only
    through the change of the polar distance between the two dates.
    """
    high = upper - refraction(upper) / 3600
    low = lower - refraction(lower) / 3600
    return (high + low) / 2 + (upper_declination - lower_declination) / 2


@functools.cache
def stars():
    return {row["hip"]: row for row in read("meridian-stars-catalog.csv")}


@functools.cache
def observations():
    return read("meridian-stars-altitudes.csv")


@functools.cache
def items():
    rows = read("meridian-stars-inputs.csv")
    return {row["item"]: float(Fraction(row["arcseconds_exact"])) for row in rows}


@functools.cache
def sun_tables():
    """The tables of the study of the Sun's year: its days first, then its bands of altitude."""
    return sun_year.study()


def row_records(rows):
    """Each selected reading beside the modern altitude of its star."""
    lines = []
    for row in rows:
        day = date.fromisoformat(row["julian_date"])
        modern = declination(stars()[row["hip"]], mm.jd_ut(day, 24))
        side, true = crossing(modern, row["culmination"])
        apparent, refraction = refracted(true)
        altitude = float(Fraction(row["altitude_arcseconds_exact"])) / 3600
        difference = (altitude - apparent) * 3600
        line = {name: row.get(name, "") for name in ROW_FIELDS}
        line |= {
            "side": side,
            "altitude_degrees": f"{altitude:.5f}",
            "declination_degrees": f"{modern:.5f}",
            "refraction_arcsec": f"{refraction * 3600:.1f}",
            "modern_altitude_degrees": f"{apparent:.5f}",
            "log_minus_modern_arcsec": f"{difference:.1f}",
            "latitude_seconds": f"{(latitude_from(altitude, modern, side) - BASE_LATITUDE) * 3600:.1f}",
            "status": "kept",
        }
        lines.append(line)
    return lines


def shown(number, places=1):
    """A number for a table, or nothing when there is none."""
    if number is None or np.isnan(number):
        return ""
    text = f"{number:.{places}f}"
    return text[1:] if float(text) == 0 and text.startswith("-") else text


def kept_of(lines):
    return [line for line in lines if line["status"] == "kept"]


def nights(lines, field="log_minus_modern_arcsec"):
    """The mean of the kept readings of each star on each night."""
    found = {}
    for line in kept_of(lines):
        found.setdefault((line["hip"], line["julian_date"]), []).append(float(line[field]))
    return {key: float(np.mean(values)) for key, values in found.items()}


def error_of(values):
    """Standard error of a mean, or nothing for fewer than two values."""
    return float(np.std(values, ddof=1) / np.sqrt(len(values))) if len(values) > 1 else None


def measure(name, lines):
    """Counts of the kept rows of a set, and the differences of its nights."""
    kept = kept_of(lines)
    found = nights(lines)
    values = np.array(list(found.values()))
    by_star = {}
    for (hip, _day), value in found.items():
        by_star.setdefault(hip, []).append(value)
    placed = kept and all(line.get("latitude_seconds") for line in kept)
    latitudes = list(nights(lines, "latitude_seconds").values()) if placed else []
    return {
        "set": name,
        "rows": len(kept),
        "nights": len(values),
        "stars": len(by_star),
        "dates": len({line["julian_date"] for line in kept}),
        "median_arcsec": shown(float(np.median(values)) if len(values) else None),
        "mean_arcsec": shown(float(values.mean()) if len(values) else None),
        "scatter_arcsec": shown(float(values.std(ddof=1)) if len(values) > 1 else None),
        "error_arcsec": shown(error_of(values)),
        "mean_of_stars_arcsec": shown(
            float(np.mean([np.mean(members) for members in by_star.values()])) if by_star else None
        ),
        "within_30_arcsec": int(np.sum(np.abs(values) <= 30)),
        "within_60_arcsec": int(np.sum(np.abs(values) <= 60)),
        "latitude_seconds": shown(float(np.mean(latitudes)) if latitudes else None),
    }


def in_band(lines, low, high):
    return [line for line in lines if low <= float(line["altitude_degrees"]) < high]


def in_year(lines, year):
    return [line for line in lines if line["julian_date"].startswith(year)]


def southern(lines):
    return [line for line in lines if line["side"] == "south"]


def years_of(lines):
    return sorted({line["julian_date"][:4] for line in kept_of(lines)})


def summary_rows(lines):
    """The kept rows together, and by side, altitude, year, and instrument."""
    south = southern(lines)
    sets = [("every kept row", lines)]
    sets += [(SIDE_NAMES[side], [line for line in lines if line["side"] == side]) for side in SIDES]
    sets += [(f"south, {name}", in_band(south, low, high)) for low, high, name in BANDS]
    sets += [(f"south, {year}", in_year(south, year)) for year in years_of(south)]
    for tool in sorted({line["instrument"] for line in lines if line["instrument"]}):
        members = [line for line in lines if line["instrument"] == tool]
        sets.append((f"by the {tool}", members))
        sets += [(f"by the {tool}, {year}", in_year(members, year)) for year in years_of(members)]
    sets.append(("instrument not named", [line for line in lines if not line["instrument"]]))
    rows = [measure(name, members) for name, members in sets]
    return [row for row in rows if row["rows"]]


def star_rows(lines):
    """One line for each star."""
    rows = []
    for hip in sorted({line["hip"] for line in lines}, key=int):
        members = [line for line in lines if line["hip"] == hip]
        kept = kept_of(members)
        found = measure(hip, members)
        years = sorted(line["julian_date"][:4] for line in members)
        heights = [float(line["altitude_degrees"]) for line in kept]
        rows.append(
            {
                "hip": hip,
                "star": members[0]["star"],
                "names": "; ".join(sorted({line["subject"] for line in members})),
                "side": "; ".join(sorted({line["side"] for line in members})),
                "rows": len(members),
                "rows_kept": len(kept),
                "nights": found["nights"],
                "first_year": years[0],
                "last_year": years[-1],
                "altitude_degrees": shown(float(np.mean(heights)) if heights else None, 2),
                "median_arcsec": found["median_arcsec"],
                "mean_arcsec": found["mean_arcsec"],
                "scatter_arcsec": found["scatter_arcsec"],
                "error_arcsec": found["error_arcsec"],
            }
        )
    return rows


def gaps_of(days):
    return [float(day["log_minus_de441_arcsec"]) for day in days]


def beside_sun(name, lines, days):
    """The stars of a set beside the Sun's noon altitudes of the same set."""
    found, gaps = list(nights(lines).values()), gaps_of(days)
    return {
        "set": name,
        "star_rows": len(kept_of(lines)),
        "star_nights": len(found),
        "stars": len({line["hip"] for line in kept_of(lines)}),
        "star_median_arcsec": shown(float(np.median(found)) if found else None),
        "star_error_arcsec": shown(sun_year.median_error(found) if found else None),
        "sun_days": len(gaps),
        "sun_median_arcsec": shown(float(np.median(gaps)) if gaps else None),
        "sun_error_arcsec": shown(sun_year.median_error(gaps) if gaps else None),
    }


def sun_rows(lines, days):
    """Stars south of the zenith and the Sun at noon, by altitude and by year."""
    south = southern(lines)
    rows = [
        beside_sun(name, in_band(south, low, high), in_band(days, low, high))
        for low, high, name in BANDS
    ]
    rows = [row for row in rows if row["star_nights"] or row["sun_days"]]
    rows += [
        beside_sun(year, in_year(south, year), in_year(days, year)) for year in years_of(south)
    ]
    return rows


def yearly(lines):
    """The mean of each star's nights in each year, for the stars south of the zenith."""
    found = {}
    for (hip, day), value in nights(southern(lines)).items():
        found.setdefault((hip, day[:4]), []).append(value)
    return {key: float(np.mean(values)) for key, values in found.items()}


def shift_rows(lines, days):
    """The change from one year to the next: stars seen in both years, and the Sun."""
    means = yearly(lines)
    years = sorted({year for _, year in means})
    rows = []
    for first, second in pairwise(years):
        seen = [{hip for hip, year in means if year == wanted} for wanted in (first, second)]
        shared = sorted(seen[0] & seen[1])
        if int(second) != int(first) + 1 or not shared:
            continue
        shifts = [means[hip, second] - means[hip, first] for hip in shared]
        before, after = gaps_of(in_year(days, first)), gaps_of(in_year(days, second))
        errors = [sun_year.median_error(values) if values else None for values in (before, after)]
        both = bool(before and after)
        rows.append(
            {
                "years": f"{first} to {second}",
                "stars_shared": len(shared),
                "star_shift_arcsec": shown(float(np.mean(shifts))),
                "star_shift_error_arcsec": shown(error_of(shifts)),
                "sun_shift_arcsec": shown(
                    float(np.median(after) - np.median(before)) if both else None
                ),
                "sun_shift_error_arcsec": shown(
                    float(np.hypot(*errors)) if None not in errors else None
                ),
            }
        )
    return rows


def spica_rows(lines):
    """Tycho's statement about Spica beside the log's readings of that winter and the modern place."""
    logged = [
        line
        for line in kept_of(lines)
        if line["hip"] == SPICA and line["julian_date"] < SPICA_BEFORE
    ]

    def mean(field, scale=3600.0):
        return float(np.mean([float(line[field]) for line in logged])) * scale

    tycho, pole = items()["spica_altitude"], items()["pole_altitude"]
    southing = -items()["spica_declination"]  # The printed declination is south of the equator.
    found = (
        (
            "meridian altitude of Spica",
            tycho,
            mean("altitude_degrees"),
            mean("modern_altitude_degrees"),
        ),
        ("pole altitude", pole, None, float(np.rad2deg(LATITUDE)) * 3600),
        (
            "refraction taken off",
            tycho_refraction(tycho / 3600),
            None,
            mean("refraction_arcsec", 1.0),
        ),
        ("declination of Spica", southing, None, mean("declination_degrees")),
    )
    return [
        {
            "quantity": name,
            "tycho_arcsec": shown(his),
            "log_arcsec": shown(log),
            "log_rows": "" if log is None else len(logged),
            "modern_arcsec": shown(now),
            "tycho_minus_modern_arcsec": shown(his - now),
        }
        for name, his, log, now in found
    ]


def seconds(latitude):
    return (latitude - BASE_LATITUDE) * 3600


def tool_of(line):
    return line["instrument"] or "instrument not named"


def latitude_rows(lines):
    """The latitude that the rows give, with modern refraction and with Tycho's table."""
    south = southern(lines)
    by_night = list(nights(south, "latitude_seconds").values())
    rows = [
        {
            "set": "stars south of the zenith",
            "rows": len(kept_of(south)),
            "nights": len(by_night),
            "latitude_seconds": shown(float(np.mean(by_night)) if by_night else None),
            "error_seconds": shown(error_of(by_night)),
            "latitude_tycho_table_seconds": "",
        }
    ]
    polar = [line for line in kept_of(lines) if line["side"] != "south"]

    def place(line):
        return float(line["altitude_degrees"]), float(line["declination_degrees"])

    for line in polar:
        his = latitude_from(*place(line), line["side"], tycho_refraction)
        rows.append(
            {
                "set": f"{line['star']} {SIDE_NAMES[line['side']]}, {line['julian_date']}, {tool_of(line)}",
                "rows": 1,
                "nights": 1,
                "latitude_seconds": line["latitude_seconds"],
                "error_seconds": "",
                "latitude_tycho_table_seconds": shown(seconds(his)),
            }
        )
    for upper in polar:
        for lower in polar:
            same = all(upper[name] == lower[name] for name in ("hip", "instrument"))
            if not same or upper["julian_date"][:4] != lower["julian_date"][:4]:
                continue
            if (upper["side"], lower["side"]) != ("north", "below the pole"):
                continue
            (high, high_place), (low, low_place) = place(upper), place(lower)
            both = [
                pair_latitude(high, low, high_place, low_place, refraction)
                for refraction in (modern_refraction, tycho_refraction)
            ]
            year = upper["julian_date"][:4]
            rows.append(
                {
                    "set": f"{upper['star']} above and below the pole, {year}, {tool_of(upper)}",
                    "rows": 2,
                    "nights": 2,
                    "latitude_seconds": shown(seconds(both[0])),
                    "error_seconds": "",
                    "latitude_tycho_table_seconds": shown(seconds(both[1])),
                }
            )
    return rows


def low_rows(lines):
    """The refraction that each kept row below 20° shows, beside modern values and Tycho's table."""
    rows = []
    for line in kept_of(lines):
        altitude = float(line["altitude_degrees"])
        if altitude >= LOW:
            continue
        gap, modern = float(line["log_minus_modern_arcsec"]), float(line["refraction_arcsec"])
        rows.append(
            {name: line[name] for name in LOW_FIELDS[:6]}
            | {
                "shown_refraction_arcsec": shown(gap + modern),
                "modern_refraction_arcsec": shown(modern),
                "cold_refraction_arcsec": shown(float(bennett(altitude, *COLD))),
                "tycho_table_arcsec": shown(tycho_refraction(altitude)),
            }
        )
    return rows


def study():
    """Rows of the eight output tables."""
    lines = row_records(observations())
    days = sun_tables()[0]
    reviewed = {r["id"]: r for r in read("meridian-stars-reviewed.csv")}
    single = [
        line
        for line in lines
        if reviewed[line["id"]]["culmination"]
        or crossing(float(line["declination_degrees"]), "lower")[1] < 0
    ]
    return {
        "rows": (ROW_FIELDS, lines),
        "summary": (
            SUMMARY_FIELDS,
            [*summary_rows(lines), measure("stated or single visible crossing", single)],
        ),
        "stars": (STAR_FIELDS, star_rows(lines)),
        "sun": (SUN_FIELDS, sun_rows(lines, days)),
        "shifts": (SHIFT_FIELDS, shift_rows(lines, days)),
        "spica": (SPICA_FIELDS, spica_rows(lines)),
        "latitude": (LATITUDE_FIELDS, latitude_rows(lines)),
        "low": (LOW_FIELDS, low_rows(lines)),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"meridian-stars-{name}.csv", fields, rows)
    return tables


def plot(plt, output, tables):
    """Star nights against altitude beside the Sun's noon altitudes, and both by year."""
    ink, quiet, blue, red, gold = "#263445", "#89939f", "#00699a", "#c8553d", "#b7791f"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 5.6), layout="constrained")
    lines = tables["rows"][1]
    heights = {}
    for line in kept_of(lines):
        key = (line["hip"], line["julian_date"])
        heights.setdefault(key, (float(line["altitude_degrees"]), line["side"]))
    means = nights(lines)
    for name, color, marker, wanted in (
        ("star south of the zenith, one night", blue, "o", True),
        ("star north of the zenith or below the pole", red, "s", False),
    ):
        keys = [key for key in means if (heights[key][1] == "south") == wanted]
        left.scatter(
            [heights[key][0] for key in keys],
            [means[key] for key in keys],
            s=30,
            color=color,
            marker=marker,
            edgecolor="white",
            linewidth=0.6,
            alpha=0.85,
            label=name,
        )
    bands = [row for row in sun_tables()[1] if row["band"] != "all"]
    left.errorbar(
        [float(row["median_altitude_degrees"]) for row in bands],
        [float(row["median_arcsec"]) for row in bands],
        yerr=[float(row["error_arcsec"]) for row in bands],
        color=gold,
        marker="D",
        markersize=5,
        lw=1.6,
        capsize=2,
        label="Sun at noon, median of each 5° of altitude",
    )
    left.axhline(0, color=ink, lw=1.2)
    left.set_ylim(-135, 110)
    left.set(
        xlabel="Meridian altitude in the log (degrees)",
        ylabel="Altitude in the log less the modern one (arcseconds)",
        title="Stars on the meridian in Tycho's logs",
    )
    left.legend(frameon=False, fontsize=9, loc="lower right")

    by_year = [
        row for row in tables["sun"][1] if row["set"].isdigit() and int(row["star_nights"]) > 2
    ]
    years = [int(row["set"]) for row in by_year]
    for name, color, marker, field, step in (
        ("stars south of the zenith", blue, "o", "star", -0.06),
        ("Sun at noon", gold, "D", "sun", 0.06),
    ):
        right.errorbar(
            [year + step for year in years],
            [float(row[f"{field}_median_arcsec"]) for row in by_year],
            yerr=[float(row[f"{field}_error_arcsec"] or 0) for row in by_year],
            color=color,
            marker=marker,
            markersize=6,
            lw=1.6,
            capsize=2,
            label=name,
        )
    right.axhline(0, color=ink, lw=1.2)
    right.set_xticks(years)
    right.set(
        xlabel="Year",
        ylabel="Median less the modern altitude (arcseconds)",
        title="The stars and the Sun by year",
    )
    right.legend(frameon=False, fontsize=9, loc="lower left")
    for ax in (left, right):
        ax.grid(alpha=0.18)
        ax.tick_params(colors=quiet, labelcolor=ink)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "meridian-stars.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    whole = tables["summary"][1][0]
    print(
        f"{whole['rows']} altitudes of {whole['stars']} stars on {whole['nights']} star nights: "
        f"mean {whole['mean_arcsec']}″ ± {whole['error_arcsec']}″ from the modern altitude"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
