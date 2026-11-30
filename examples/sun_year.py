"""Measure a modern ephemeris and Tycho's corrections from his noon altitudes of the Sun.

The readings come from sun-year-altitudes.csv beside this script, which
sun_year_select.py builds from the catalog. Tycho's solar parallax and pole
altitude come from solar-theory-inputs.csv and his table of solar refraction
from refraction-tables.csv. The DE441 positions of the Sun come from
sun-year-ephemeris.csv, which sun_year_ephemeris.py caches from JPL Horizons.

    python examples/sun_year.py --output docs/figures

The median of a day's readings is its noon altitude. The script sets each
beside the altitude at which the DE441 Sun would be seen at the modern
latitude of Uraniborg, through modern refraction and parallax. It groups the
differences by altitude, by month, by year, and by the instrument a label
names. It also finds the correction that carries each reading to the DE441
Sun, which is the altitude of that Sun's center from the center of the Earth
less the observed altitude, and sets it beside the modern correction and
beside the one Tycho applied.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
import functools
from pathlib import Path

import numpy as np
from refraction_tables import MODERN_SOLAR_PARALLAX
from solar_theory import SITE_LATITUDE, approximate_longitude, inputs, number
from solstice_altitudes import Corrections, air, days, printed, seen, write_csv
from sun_seasons import scatter, true_obliquity
from sun_year_select import MONTHS

HERE = Path(__file__).parent
BAND = 5  # Degrees of altitude in each band.
FAR = 180  # Arcseconds from DE441 beyond which a day is listed for a check of the scan.
HEIGHTS = {"low": (0, 25), "middle": (25, 45), "high": (45, 90)}  # Degrees of altitude.
MODERN = Corrections(air(), MODERN_SOLAR_PARALLAX, SITE_LATITUDE)
DAY_FIELDS = [
    "julian_date",
    "month",
    "readings",
    "altitude_degrees",
    "spread_arcsec",
    "jd_ut",
    "de441_longitude_degrees",
    "de441_declination_degrees",
    "half",
    "log_minus_de441_arcsec",
    "needed_lift_arcsec",
]
BAND_FIELDS = [
    "band",
    "days",
    "median_altitude_degrees",
    "median_arcsec",
    "scatter_arcsec",
    "error_arcsec",
    "rising_days",
    "rising_median_arcsec",
    "falling_days",
    "falling_median_arcsec",
    "needed_lift_arcsec",
    "needed_lift_his_pole_arcsec",
    "modern_lift_arcsec",
    "tycho_lift_arcsec",
]
MONTH_FIELDS = [
    "month",
    "days",
    "median_altitude_degrees",
    "median_arcsec",
    "scatter_arcsec",
    "error_arcsec",
]
YEAR_FIELDS = [
    "year",
    "days",
    "median_arcsec",
    "scatter_arcsec",
    "error_arcsec",
    *(f"{key}_{field}" for key in HEIGHTS for field in ("days", "median_arcsec")),
]
INSTRUMENT_FIELDS = [
    "instrument",
    "readings",
    "median_arcsec",
    *(f"{key}_{field}" for key in HEIGHTS for field in ("readings", "median_arcsec")),
]
INSTRUMENT_YEAR_FIELDS = ["instrument", "year", "readings", "median_arcsec"]
CANDIDATE_FIELDS = [
    "julian_date",
    "readings",
    "altitude_degrees",
    "log_minus_de441_arcmin",
    "sun_change_per_day_arcmin",
    "gap_in_days_of_motion",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def noons():
    """One row for each day, with the median altitude of its readings."""
    return days(read("sun-year-altitudes.csv"))


def instants():
    """Every UT Julian date the study needs from the ephemeris."""
    return sorted(row["jd"] for row in noons())


def load_ephemeris():
    """Longitude and declination of the Sun in degrees for each cached instant."""
    return {
        row["jd_ut"]: (float(row["longitude_degrees"]), float(row["declination_degrees"]))
        for row in read("sun-year-ephemeris.csv")
    }


def band(altitude):
    """Lower edge in degrees of the band of altitude that holds a value."""
    return int(altitude // BAND * BAND)


def half(longitude):
    """Whether the noon Sun is rising from day to day or falling, by its longitude."""
    return "rising" if longitude >= 270 or longitude < 90 else "falling"


def needed_lift(observed, declination, latitude):
    """Arcseconds to add to an observed noon altitude to reach the Sun's center.

    The center is where the Sun stands from the center of the Earth, with no air.
    """
    return float((90 - latitude + declination - observed) * 3600)


@functools.cache
def tycho():
    """The corrections Tycho printed: his solar refraction, parallax, and pole altitude."""
    _, items = inputs()
    return Corrections(
        printed("Sun"),
        number(items["horizontal parallax of the Sun"]),
        number(items["pole altitude"]) / 3600,
    )


def tycho_lift(altitude):
    """Arcseconds Tycho added to an observed altitude of the Sun."""
    return float(tycho().lift(altitude))


def modern_lift(altitude):
    """Arcseconds a modern reduction adds to an observed altitude of the Sun."""
    return float(MODERN.lift(altitude))


def declination(jd):
    """Declination of the Sun in degrees from a modern series, for its change from day to day."""
    longitude = np.deg2rad(approximate_longitude(jd))
    tilt = np.deg2rad(true_obliquity(jd))
    return float(np.rad2deg(np.arcsin(np.sin(tilt) * np.sin(longitude))))


def daily_change(jd):
    """Arcminutes by which the Sun's declination, and its noon altitude, change in a day."""
    return (declination(jd + 0.5) - declination(jd - 0.5)) * 60


def median_error(values):
    """Standard error of a median, from the robust scatter of its values."""
    spread = scatter(values)
    return None if spread is None else float(1.2533 * spread / np.sqrt(len(values)))


def middle(values):
    return f"{np.median(values):.1f}" if len(values) else ""


def spread_of(values):
    found, error = scatter(values), median_error(values)
    return {
        "scatter_arcsec": "" if found is None else f"{found:.1f}",
        "error_arcsec": "" if error is None else f"{error:.1f}",
    }


def study():
    """Rows of the seven output tables."""
    ephemeris = load_ephemeris()
    pole_gap = (tycho().pole - SITE_LATITUDE) * 3600
    day_rows, found, expected_on = [], [], {}
    for row in noons():
        longitude, declination = ephemeris[row["jd"]]
        expected = seen(90 - SITE_LATITUDE + declination, MODERN)
        expected_on[row["julian_date"]] = expected
        gap = (row["altitude"] - expected) * 3600
        lift = needed_lift(row["altitude"], declination, SITE_LATITUDE)
        found.append((row, gap, lift, half(longitude)))
        day_rows.append(
            {
                "julian_date": row["julian_date"],
                "month": row["season"],
                "readings": row["readings"],
                "altitude_degrees": f"{row['altitude']:.5f}",
                "spread_arcsec": f"{row['spread']:.0f}",
                "jd_ut": row["jd"],
                "de441_longitude_degrees": f"{longitude:.5f}",
                "de441_declination_degrees": f"{declination:.5f}",
                "half": half(longitude),
                "log_minus_de441_arcsec": f"{gap:.1f}",
                "needed_lift_arcsec": f"{lift:.1f}",
            }
        )

    def band_row(name, members):
        height = float(np.median([row["altitude"] for row, *_ in members]))
        gaps = [gap for _, gap, _, _ in members]
        sides = {
            side: [gap for _, gap, _, way in members if way == side]
            for side in ("rising", "falling")
        }
        lift = float(np.median([lift for _, _, lift, _ in members]))
        return {
            "band": name,
            "days": len(members),
            "median_altitude_degrees": f"{height:.2f}",
            "median_arcsec": middle(gaps),
            **spread_of(gaps),
            "rising_days": len(sides["rising"]),
            "rising_median_arcsec": middle(sides["rising"]),
            "falling_days": len(sides["falling"]),
            "falling_median_arcsec": middle(sides["falling"]),
            "needed_lift_arcsec": f"{lift:.1f}",
            "needed_lift_his_pole_arcsec": f"{lift - pole_gap:.1f}",
            "modern_lift_arcsec": f"{modern_lift(height):.1f}",
            "tycho_lift_arcsec": f"{tycho_lift(height):.1f}",
        }

    edges = sorted({band(row["altitude"]) for row, *_ in found})
    bands = [
        band_row(
            f"{edge}° to {edge + BAND}°",
            [item for item in found if band(item[0]["altitude"]) == edge],
        )
        for edge in edges
    ]
    bands.append(band_row("all", found))

    months = []
    for name in MONTHS:
        members = [item for item in found if item[0]["season"] == name]
        gaps = [gap for _, gap, _, _ in members]
        months.append(
            {
                "month": name,
                "days": len(members),
                "median_altitude_degrees": f"{np.median([row['altitude'] for row, *_ in members]):.2f}",
                "median_arcsec": middle(gaps),
                **spread_of(gaps),
            }
        )

    years = []
    for year in sorted({row["julian_date"][:4] for row, *_ in found}):
        members = [(row, gap) for row, gap, _, _ in found if row["julian_date"][:4] == year]
        gaps = [gap for _, gap in members]
        by_height = {
            key: [gap for row, gap in members if low <= row["altitude"] < high]
            for key, (low, high) in HEIGHTS.items()
        }
        years.append(
            {
                "year": year,
                "days": len(gaps),
                "median_arcsec": middle(gaps),
                **spread_of(gaps),
                **{
                    f"{key}_{field}": value
                    for key, values in by_height.items()
                    for field, value in (("days", len(values)), ("median_arcsec", middle(values)))
                },
            }
        )

    grouped = {}
    for row in read("sun-year-altitudes.csv"):
        gap = number(row) - expected_on[row["julian_date"]] * 3600
        altitude = number(row) / 3600
        height = next(key for key, (low, high) in HEIGHTS.items() if low <= altitude < high)
        for key in ("all", height, row["julian_date"][:4]):
            grouped.setdefault((row["instrument"] or "not named", key), []).append(gap)
    instrument_years = [
        {
            "instrument": name,
            "year": key,
            "readings": len(values),
            "median_arcsec": middle(values),
        }
        for (name, key), values in sorted(grouped.items())
        if key.isdigit()
    ]
    instruments = [
        {
            "instrument": name,
            "readings": len(grouped[name, "all"]),
            "median_arcsec": middle(grouped[name, "all"]),
            **{
                f"{key}_{field}": value
                for key in HEIGHTS
                for field, value in (
                    ("readings", len(grouped.get((name, key), []))),
                    ("median_arcsec", middle(grouped.get((name, key), []))),
                )
            },
        }
        for name in sorted({name for name, _ in grouped})
    ]

    candidates = []
    for row, gap, _, _ in found:
        if abs(gap) <= FAR:
            continue
        change = daily_change(float(row["jd"]))
        candidates.append(
            {
                "julian_date": row["julian_date"],
                "readings": row["readings"],
                "altitude_degrees": f"{row['altitude']:.5f}",
                "log_minus_de441_arcmin": f"{gap / 60:.1f}",
                "sun_change_per_day_arcmin": f"{change:.1f}",
                # Near a solstice the Sun barely moves and the ratio says nothing.
                "gap_in_days_of_motion": f"{gap / 60 / change:.2f}" if abs(change) > 3 else "",
            }
        )
    return day_rows, bands, months, years, instruments, instrument_years, candidates


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, fields, rows in zip(
        ("days", "bands", "months", "years", "instruments", "instrument-years", "candidates"),
        (
            DAY_FIELDS,
            BAND_FIELDS,
            MONTH_FIELDS,
            YEAR_FIELDS,
            INSTRUMENT_FIELDS,
            INSTRUMENT_YEAR_FIELDS,
            CANDIDATE_FIELDS,
        ),
        tables,
        strict=True,
    ):
        write_csv(output / f"sun-year-{name}.csv", fields, rows)
    return tables


def plot(plt, output, day_rows, bands):
    """The readings against the modern Sun, and the correction they need, by altitude."""
    limit = 150
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.8, 5.4), layout="constrained")
    heights = np.array([float(row["altitude_degrees"]) for row in day_rows])
    gaps = np.array([float(row["log_minus_de441_arcsec"]) for row in day_rows])
    inside = np.abs(gaps) <= limit
    left.axhline(0, color="#00699a", lw=1.6)
    left.plot(
        heights[inside], gaps[inside], "o", ms=3.4, color="#c8553d", alpha=0.32, markeredgewidth=0
    )
    for marker, chosen, level in (("^", gaps > limit, limit), ("v", gaps < -limit, -limit)):
        left.plot(
            heights[chosen],
            [level] * int(chosen.sum()),
            marker,
            ms=5,
            color="#c8553d",
            alpha=0.7,
            linestyle="none",
            clip_on=False,
        )
    kept = [row for row in bands if row["band"] != "all"]
    middles = [float(row["median_altitude_degrees"]) for row in kept]
    left.errorbar(
        middles,
        [float(row["median_arcsec"]) for row in kept],
        yerr=[float(row["error_arcsec"] or 0) for row in kept],
        fmt="s",
        ms=6.5,
        color="#263445",
        capsize=3,
        zorder=4,
    )
    left.set_ylim(-limit, limit)
    left.set_xlabel("Noon altitude of the Sun (degrees)")
    left.set_ylabel("Log less the DE441 Sun (arcseconds)")
    left.set_title("Each day against the modern Sun", loc="left")
    left.plot([], [], "o", ms=4, color="#c8553d", alpha=0.6, label="One day")
    left.plot([], [], "s", ms=6.5, color="#263445", label="Median of a 5° band")
    left.plot([], [], color="#00699a", lw=1.6, label="DE441 Sun through modern air")

    grid = np.linspace(min(heights), max(heights), 240)
    right.axhline(0, color="#263445", lw=0.8)
    right.plot(grid, [tycho_lift(height) / 60 for height in grid], color="#c8553d", lw=2.2)
    right.plot(grid, [modern_lift(height) / 60 for height in grid], color="#00699a", lw=2.2)
    right.plot(
        middles,
        [float(row["needed_lift_arcsec"]) / 60 for row in kept],
        "s",
        ms=6.5,
        color="#263445",
        zorder=4,
    )
    right.set_xlabel("Noon altitude of the Sun (degrees)")
    right.set_ylabel("Added to the observed altitude (arcminutes)")
    right.set_title("The correction to the DE441 Sun", loc="left")
    right.plot([], [], color="#c8553d", lw=2.2, label="Correction Tycho applied")
    right.plot([], [], color="#00699a", lw=2.2, label="Modern correction")
    right.plot([], [], "s", ms=6.5, color="#263445", label="From his readings to the DE441 Sun")
    for ax in (left, right):
        ax.legend(
            loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False, fontsize=9.5
        )
        ax.grid(axis="y", color="#e3e7ec", lw=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.savefig(output / "sun-year.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    day_rows, bands, *_others, candidates = write_tables(args.output)
    whole = bands[-1]
    print(
        f"{len(day_rows)} days; median {whole['median_arcsec']}″, "
        f"scatter {whole['scatter_arcsec']}″; {len(candidates)} days listed for a check"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, day_rows, bands)


if __name__ == "__main__":
    main()
