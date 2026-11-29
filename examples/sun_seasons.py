"""Rebuild Tycho's solar theory from the noon altitudes of the Sun in his logs.

The readings come from sun-seasons-altitudes.csv beside this script, which
sun_seasons_select.py builds from the catalog. Tycho's printed constants,
equinoxes, and intervals come from solar-theory-inputs.csv and his refraction
table from refraction-tables.csv. The DE441 positions of the Sun come from
sun-seasons-ephemeris.csv, which sun_seasons_ephemeris.py caches from JPL
Horizons.

    python examples/sun_seasons.py --output docs/figures

Tycho found the Sun's apogee and eccentricity from the times at which it
reached four places: the equinoxes, 15° of Taurus, and 15° of Leo. The script
finds those times from his logged altitudes, in three steps.

1. It takes the median of each day's readings as that day's noon altitude and
   turns it into a declination and then a longitude, under Tycho's corrections
   and under modern ones.
2. It compares that longitude with the DE441 longitude of the same noon. A Sun
   found ahead of DE441 reaches every place early by the same time, so each
   day gives the hour at which the logged Sun reached the place of its window.
3. It forms Tycho's three intervals from those hours, year by year, and puts
   them through his own construction of the eccentric.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
from pathlib import Path

import mars_model as mm
import numpy as np
from refraction_tables import MODERN_SOLAR_PARALLAX
from solar_theory import (
    INTERVALS,
    SITE_LATITUDE,
    TARGETS,
    approximate_longitude,
    construction,
    crossing,
    crossing_day,
    inputs,
    mean_elements,
    number,
    printed_instant,
)
from solstice_altitudes import Corrections, air, days, printed, seen, write_csv

HERE = Path(__file__).parent
YEARS = range(1586, 1596)  # The years whose logs hold meridian altitudes of the Sun.
WINDOW = 2  # Cached days on either side of each DE441 crossing.
MIN_DAYS = 3  # Days a window needs before its year enters an interval.
REDUCTIONS = {  # Key and the name the tables give it.
    "tycho": "Tycho's corrections",
    "refraction_only": "His refraction without his parallax",
    "modern_pole": "Modern corrections with his pole altitude",
    "modern": "Modern corrections and latitude",
}
EQUINOXES = ("vernal equinox", "autumnal equinox")
DAY_FIELDS = [
    "julian_date",
    "place",
    "readings",
    "altitude_degrees",
    "spread_arcsec",
    "jd_ut",
    "de441_longitude_degrees",
    "log_minus_de441_altitude_arcsec",
    *(f"{key}_hours" for key in REDUCTIONS),
]
CROSSING_FIELDS = [
    "year",
    "place",
    "days",
    "de441_jd_ut",
    *(f"{key}_hours" for key in REDUCTIONS),
    "tycho_scatter_hours",
    "printed_hours",
    "tycho_minus_printed_hours",
]
INSTRUMENT_FIELDS = [
    "instrument",
    "readings",
    "median_arcsec",
    "equinox_readings",
    "equinox_median_arcsec",
    "mid_season_readings",
    "mid_season_median_arcsec",
]
PLACE_FIELDS = [
    "place",
    "reduction",
    "years",
    "days",
    "mean_hours",
    "standard_error_hours",
]
INTERVAL_FIELDS = [
    "interval",
    "basis",
    "years",
    "mean_days",
    "standard_error_hours",
    "minus_de441_hours",
    "minus_printed_hours",
]
ELEMENT_FIELDS = ["basis", "place", "apogee_degrees", "eccentricity", "greatest_equation_arcmin"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def noons():
    """One row for each day of the windows, with the median altitude of its readings."""
    return days(read("sun-seasons-altitudes.csv"))


def instants():
    """Every UT Julian date the study needs from the ephemeris."""
    wanted = {row["jd"] for row in noons()}
    for year in YEARS:
        for target in TARGETS.values():
            middle = crossing_day(year, target)
            wanted |= {f"{middle + day:.6f}" for day in range(-WINDOW, WINDOW + 1)}
    return sorted(wanted)


def load_ephemeris():
    """Longitude and declination of the Sun in degrees for each cached instant."""
    return {
        row["jd_ut"]: (float(row["longitude_degrees"]), float(row["declination_degrees"]))
        for row in read("sun-seasons-ephemeris.csv")
    }


def daily_motion(jd):
    """Degrees of longitude the Sun gains in a day."""
    return float(mm.wrapped(approximate_longitude(jd + 0.5) - approximate_longitude(jd - 0.5)))


def true_obliquity(jd):
    """Obliquity of date in degrees, with its nutation (Meeus, chapter 25)."""
    _, _, mean, centuries = mean_elements(jd)
    return float(mean + 0.00256 * np.cos(np.deg2rad(125.04 - 1934.136 * centuries)))


def longitude_from_declination(declination, obliquity, place):
    """Longitude in degrees at which the Sun has a declination, on the side of a place."""
    ratio = np.sin(np.deg2rad(declination)) / np.sin(np.deg2rad(obliquity))
    found = float(np.rad2deg(np.arcsin(ratio)))
    return found if TARGETS[place] < 90 else 180 - found


def lag_hours(found, model, rate):
    """Hours after a model's Sun at which a Sun found at another longitude reaches a place."""
    return float(-mm.wrapped(found - model) / rate * 24)


def arrival(values):
    """The hour a window gives: the median of its days, which one stray day does not move."""
    return float(np.median(values))


def scatter(values):
    """Spread of the days of a window about their median, scaled to a standard deviation."""
    if len(values) < 2:
        return None
    return float(1.4826 * np.median(np.abs(np.asarray(values) - np.median(values))))


def spread(values):
    """Standard error of a mean, or nothing for a single value."""
    return float(np.std(values, ddof=1) / np.sqrt(len(values))) if len(values) > 1 else None


def hours(value):
    return "" if value is None else f"{value:.2f}"


def study():
    """Rows of the five output tables."""
    equinoxes, items = inputs()
    pole = number(items["pole altitude"]) / 3600
    obliquity = number(items["obliquity"]) / 3600
    year_length = number(items["tropical year"]) / 86400
    solar = printed("Sun")
    reductions = {
        "tycho": (
            Corrections(solar, number(items["horizontal parallax of the Sun"]), pole),
            obliquity,
        ),
        "refraction_only": (Corrections(solar, 0.0, pole), obliquity),
        "modern_pole": (Corrections(air(), MODERN_SOLAR_PARALLAX, pole), None),
        "modern": (Corrections(air(), MODERN_SOLAR_PARALLAX, SITE_LATITUDE), None),
    }
    ephemeris = load_ephemeris()
    longitudes = {jd: place[0] for jd, place in ephemeris.items()}
    modern_sky = reductions["modern"][0]

    day_rows, lags, expected_on = [], {}, {}
    for row in noons():
        jd = float(row["jd"])
        longitude, declination = ephemeris[row["jd"]]
        expected = seen(90 - SITE_LATITUDE + declination, modern_sky)
        expected_on[row["julian_date"]] = expected
        out = {
            "julian_date": row["julian_date"],
            "place": row["season"],
            "readings": row["readings"],
            "altitude_degrees": f"{row['altitude']:.5f}",
            "spread_arcsec": f"{row['spread']:.0f}",
            "jd_ut": row["jd"],
            "de441_longitude_degrees": f"{longitude:.5f}",
            "log_minus_de441_altitude_arcsec": f"{(row['altitude'] - expected) * 3600:.1f}",
        }
        for key, (corrections, tilt) in reductions.items():
            found = longitude_from_declination(
                corrections.declination(row["altitude"]), tilt or true_obliquity(jd), row["season"]
            )
            lag = lag_hours(found, longitude, daily_motion(jd))
            lags.setdefault((int(row["julian_date"][:4]), row["season"], key), []).append(lag)
            out[f"{key}_hours"] = f"{lag:.2f}"
        day_rows.append(out)

    printed_at = {
        (int(row["julian_date"][:4]), row["item"]): printed_instant(row) for row in equinoxes
    }
    arrivals, crossings = {}, []
    for year in YEARS:
        for place, target in TARGETS.items():
            if (year, place, "tycho") not in lags:
                continue
            de441 = crossing(longitudes, year, target)
            means = {key: arrival(lags[year, place, key]) for key in REDUCTIONS}
            count = len(lags[year, place, "tycho"])
            if count >= MIN_DAYS:
                arrivals[year, place] = (de441, means)
            stated = printed_at.get((year, place))
            ahead = None if stated is None else (stated - de441) * 24
            crossings.append(
                {
                    "year": year,
                    "place": place,
                    "days": count,
                    "de441_jd_ut": f"{de441:.4f}",
                    **{f"{key}_hours": f"{means[key]:.2f}" for key in REDUCTIONS},
                    "tycho_scatter_hours": hours(scatter(lags[year, place, "tycho"])),
                    "printed_hours": hours(ahead),
                    "tycho_minus_printed_hours": hours(
                        None if ahead is None else means["tycho"] - ahead
                    ),
                }
            )

    places = []
    for place in TARGETS:
        found = sorted(year for year, name in arrivals if name == place)
        for key, name in REDUCTIONS.items():
            yearly = [arrivals[year, place][1][key] for year in found]
            places.append(
                {
                    "place": place,
                    "reduction": name,
                    "years": len(found),
                    "days": sum(len(lags[year, place, key]) for year in found),
                    "mean_hours": f"{np.mean(yearly):.2f}",
                    "standard_error_hours": hours(spread(yearly)),
                }
            )

    intervals, lengths = [], {"printed": {}, "de441": {}, **{key: {} for key in REDUCTIONS}}
    for name, (first, last) in INTERVALS.items():
        found = sorted(
            year for year in YEARS if (year, first) in arrivals and (year, last) in arrivals
        )
        stated = number(items[name]) / 86400
        de441 = [arrivals[year, last][0] - arrivals[year, first][0] for year in found]
        lengths["printed"][name], lengths["de441"][name] = stated, float(np.mean(de441))
        rows = [("Printed", [stated], False), ("DE441, same years", de441, True)]
        for key, label in REDUCTIONS.items():
            shifted = [
                span + (arrivals[year, last][1][key] - arrivals[year, first][1][key]) / 24
                for year, span in zip(found, de441, strict=True)
            ]
            lengths[key][name] = float(np.mean(shifted))
            rows.append((f"Log, {label[0].lower()}{label[1:]}", shifted, True))
        for basis, values, yearly in rows:
            error = spread([value * 24 for value in values])
            intervals.append(
                {
                    "interval": name,
                    "basis": basis,
                    "years": len(found) if yearly else "",
                    "mean_days": f"{np.mean(values):.4f}",
                    "standard_error_hours": hours(error),
                    "minus_de441_hours": f"{(np.mean(values) - np.mean(de441)) * 24:.2f}",
                    "minus_printed_hours": f"{(np.mean(values) - stated) * 24:.2f}",
                }
            )

    elements = []
    names = {"printed": "Printed intervals", "de441": "DE441, same years"}
    names |= {key: f"Log, {label[0].lower()}{label[1:]}" for key, label in REDUCTIONS.items()}
    for key, basis in names.items():
        half = lengths[key]["vernal to autumnal equinox"]
        for place, interval in (
            ("15 Taurus", "vernal equinox to 15 Taurus"),
            ("15 Leo", "15 Leo to autumnal equinox"),
        ):
            apogee, eccentricity = construction(year_length, half, place, lengths[key][interval])
            elements.append(
                {
                    "basis": basis,
                    "place": place,
                    "apogee_degrees": f"{apogee:.2f}",
                    "eccentricity": f"{eccentricity:.5f}",
                    "greatest_equation_arcmin": f"{np.rad2deg(np.arcsin(eccentricity)) * 60:.1f}",
                }
            )
    grouped = {}
    for row in read("sun-seasons-altitudes.csv"):
        gap = number(row) - expected_on[row["julian_date"]] * 3600
        kind = "equinox" if row["season"] in EQUINOXES else "mid_season"
        for key in ("all", kind):
            grouped.setdefault((row["instrument"] or "not named", key), []).append(gap)
    instruments = [
        {
            "instrument": name,
            "readings": len(grouped[name, "all"]),
            "median_arcsec": f"{np.median(grouped[name, 'all']):.0f}",
            **{
                f"{kind}_{field}": value
                for kind in ("equinox", "mid_season")
                for field, value in (
                    ("readings", len(grouped.get((name, kind), []))),
                    (
                        "median_arcsec",
                        f"{np.median(grouped[name, kind]):.0f}" if (name, kind) in grouped else "",
                    ),
                )
            },
        }
        for name in sorted({name for name, _ in grouped})
    ]
    return day_rows, crossings, places, intervals, elements, instruments


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, fields, rows in zip(
        ("days", "crossings", "places", "intervals", "elements", "instruments"),
        (
            DAY_FIELDS,
            CROSSING_FIELDS,
            PLACE_FIELDS,
            INTERVAL_FIELDS,
            ELEMENT_FIELDS,
            INSTRUMENT_FIELDS,
        ),
        tables,
        strict=True,
    ):
        write_csv(output / f"sun-seasons-{name}.csv", fields, rows)
    return tables


def plot(plt, output, crossings):
    """When the logged Sun reached each place, in hours after the DE441 Sun, year by year."""
    series = (  # Key, color, whether the marker is filled, and the place of the column.
        ("tycho", "#c8553d", True, -0.2),
        ("refraction_only", "#c8553d", False, 0.0),
        ("modern_pole", "#00699a", True, 0.2),
    )
    fig, ax = plt.subplots(figsize=(9.6, 5.4), layout="constrained")
    ax.axhline(0, color="#263445", lw=1.0)
    for position, place in enumerate(TARGETS):
        rows = [row for row in crossings if row["place"] == place and row["days"] >= MIN_DAYS]
        for key, color, filled, shift in series:
            values = [float(row[f"{key}_hours"]) for row in rows]
            ax.plot(
                [position + shift] * len(values),
                values,
                "o",
                ms=6,
                color=color,
                markerfacecolor=color if filled else "white",
                markeredgewidth=1.3,
                alpha=0.75,
                zorder=3,
            )
            ax.plot(
                [position + shift - 0.08, position + shift + 0.08],
                [np.mean(values)] * 2,
                color="#263445",
                lw=2.2,
                solid_capstyle="butt",
                zorder=4,
            )
        stated = [float(row["printed_hours"]) for row in rows if row["printed_hours"]]
        ax.plot([position - 0.36] * len(stated), stated, "D", ms=6.5, color="#263445", zorder=3)
    ax.set_xticks(
        range(len(TARGETS)), ["Vernal equinox", "15° Taurus", "15° Leo", "Autumnal equinox"]
    )
    ax.set_xlim(-0.6, len(TARGETS) - 0.5)
    ax.set_ylabel("Hours after the DE441 Sun reached the place")
    ax.set_title("When the Sun of Tycho's noon altitudes reached four places", loc="left")
    ax.plot([], [], "D", ms=6.5, color="#263445", label="His printed equinoxes, 1586 to 1588")
    ax.plot([], [], "o", ms=6, color="#c8553d", label="His altitudes with his corrections")
    ax.plot(
        [],
        [],
        "o",
        ms=6,
        color="#c8553d",
        markerfacecolor="white",
        markeredgewidth=1.3,
        label="With his refraction and no parallax",
    )
    ax.plot([], [], "o", ms=6, color="#00699a", label="With modern refraction and parallax")
    ax.plot([], [], color="#263445", lw=2.2, label="Mean of the years")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=False, fontsize=9.5)
    ax.grid(axis="y", color="#e3e7ec", lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.savefig(output / "sun-seasons.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    day_rows, crossings, _places, _intervals, elements, _instruments = write_tables(args.output)
    found = ", ".join(row["eccentricity"] for row in elements if row["place"] == "15 Taurus")
    print(f"{len(day_rows)} days; eccentricity by basis: {found}")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, crossings)


if __name__ == "__main__":
    main()
