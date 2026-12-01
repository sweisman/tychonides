"""Test the parallax of Mars on Tycho's Mars-to-star distances of 1582 and 1583.

Around the opposition of December 1582 Tycho measured the distance of Mars
from fixed stars with Mars low in the east, near the meridian, and low in the
west, so that the distances compared would show its parallax. This script
computes each distance from the JPL DE441 ephemeris and modern star positions,
and asks what horizontal parallax of Mars the measured distances imply.

    python examples/mars_parallax_1583.py --output docs/figures

The distances come from mars-parallax-1583-readings.csv and the altitudes of
Mars from mars-parallax-1583-altitudes.csv, which mars_parallax_1583_select.py
builds from the catalog. The stars come from mars-parallax-1583-stars.csv and
Mars from mars-parallax-1583-ephemeris.csv, which
mars_parallax_1583_ephemeris.py caches from JPL Horizons for each hour of each
night. The log's own parallax for this opposition comes from
parallax-inputs.csv.

The method is that of mars_parallax_1587.py, which supplies the geometry and
the fit. The printed clocks are apparent solar time. The tables need NumPy. The
figure needs Matplotlib.
"""

import argparse
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
from mars_parallax_1587 import grouped, pairs, read, rms, summary_row, write_csv
from planetary_parallax import AU_IN_EARTH_RADII
from refraction_tables import COLD, STANDARD

FIRST_HOUR, LAST_HOUR = 2, 23  # Cached hours after the noon on which a night began.
GAP_HOURS = 2  # A run of altitudes ends when this long passes without one.
STEADY = 4 / 60  # Slowest change of altitude, in degrees a minute, that can check a clock.
LIMIT = 120.0  # Largest clock offset, in minutes, that an altitude may show.
STARS = {  # Hipparcos number and the name used in the tables.
    "25428": "bright foot of Erichthonius",
    "49669": "heart of Leo",
    "36850": "upper head of Gemini",
    "37826": "lower head of Gemini",
}
READING_FIELDS = [
    "id",
    "night",
    "session",
    "star",
    "clock_expression",
    "jd_ut",
    "observed_arcmin",
    "geocentric_arcmin",
    "refraction_arcsec",
    "parallax_factor",
    "modern_parallax_arcsec",
    "tycho_parallax_arcsec",
    "observed_minus_modern_arcsec",
    "observed_minus_tycho_arcsec",
    "computed_altitude_degrees",
    "star_altitude_degrees",
]
PAIR_FIELDS = ["night", *base.PAIR_FIELDS[1:]]
GROUP_FIELDS = [
    "night",
    "star",
    "readings",
    "sessions",
    "parallax_factor_range",
    "observed_minus_computed_arcmin",
    "scatter_modern_arcsec",
    "scatter_tycho_arcsec",
]
CLOCK_FIELDS = [
    "night",
    "hours_after_noon",
    "altitudes",
    "recorded_minus_computed_arcmin",
    "clock_offset_minutes",
]


def instant(row):
    """UT Julian date of a reading, counted from the noon or midnight of its night."""
    return base.instant({**row, "julian_date": row["night"]})


def into_night(row):
    """Hours of the printed clock after the noon on which the night began."""
    return (0 if row["clock_origin"] == "noon" else 12) + float(
        Fraction(row["clock_seconds"])
    ) / 3600


def grid():
    """Every UT Julian date cached from the ephemeris: each hour of each night."""
    nights = sorted({row["night"] for row in read("mars-parallax-1583-readings.csv")})
    return [
        f"{mm.jd_ut(date.fromisoformat(night), 12 + hour):.6f}"
        for night in nights
        for hour in range(FIRST_HOUR, LAST_HOUR + 1)
    ]


class Track:
    """Mars between its cached hours, by the cubic through the four nearest."""

    def __init__(self, rows, step_hours=1):
        self.times = np.array([float(row["jd_ut"]) for row in rows])
        self.values = np.array(
            [
                [float(row[name]) for name in ("ra_degrees", "dec_degrees", "distance_au")]
                for row in rows
            ]
        )
        breaks = np.flatnonzero(np.diff(self.times) > 1.01 * step_hours / 24) + 1
        self.runs = list(zip([0, *breaks], [*breaks, len(self.times)], strict=True))

    def at(self, jd):
        """Geocentric direction of Mars in the ICRF and its distance in Earth radii."""
        for first, last in self.runs:
            if last - first >= 4 and self.times[first] <= jd <= self.times[last - 1]:
                break
        else:
            raise KeyError(f"JD {jd:.6f} lies outside the cached hours")
        near = int(np.searchsorted(self.times[first:last], jd)) + first
        start = min(max(near - 2, first), last - 4)
        times = self.times[start : start + 4]
        weights = [
            np.prod([(jd - times[m]) / (times[k] - times[m]) for m in range(4) if m != k])
            for k in range(4)
        ]
        ascension, declination, distance = np.array(weights) @ self.values[start : start + 4]
        return (
            base.unit(np.deg2rad(ascension), np.deg2rad(declination)),
            float(distance) * AU_IN_EARTH_RADII,
        )


class Sky(base.Sky):
    """Computed distances of Mars from the stars at any instant of the cached nights."""

    def __init__(self, rows=None):
        super().__init__(
            "mars-parallax-1583-ephemeris.csv", "mars-parallax-1583-stars.csv", "mars_1582"
        )
        self.track = Track(rows or read("mars-parallax-1583-ephemeris.csv"))

    def planet(self, jd):
        return self.track.at(jd)

    def mars_altitude(self, jd, air=STANDARD):
        """Apparent altitude of Mars in degrees, with its modern parallax."""
        return self.altitudes(jd, next(iter(self.stars)), air)[0]

    def between(self, jd, first, second, air=STANDARD):
        """Apparent distance between two stars, in arcseconds."""
        seen = [
            base.lifted(base.of_date(base.star_direction(self.stars[hip], jd), jd), jd, air)
            for hip in (first, second)
        ]
        return base.angle(*seen)


def evaluate(sky, rows, shift=None, air=STANDARD):
    """One record per reading. `shift` gives minutes added to the clock."""
    return base.evaluate(
        sky, rows, shift, air, when=instant, phase=lambda row: row["session"], night="night"
    )


def clock_offset(sky, jd, recorded):
    """Minutes to add to a clock so that Mars stands at its recorded altitude, or None."""

    def rate(now):
        return (sky.mars_altitude(now + 1 / 1440) - sky.mars_altitude(now - 1 / 1440)) / 2

    if abs(rate(jd)) < STEADY:
        return None
    minutes = 0.0
    for _ in range(4):
        now = jd + minutes / 1440
        step = (recorded - sky.mars_altitude(now)) / rate(now)
        minutes = float(np.clip(minutes + step, -LIMIT, LIMIT))
    return minutes


def clock_checks(sky, rows):
    """Clock offsets from the altitudes of Mars: a table by run, and a line for each night."""
    found = defaultdict(list)
    for row in rows:
        jd = instant(row)
        recorded = float(Fraction(row["altitude_arcseconds_exact"])) / 3600
        minutes = clock_offset(sky, jd, recorded)
        if minutes is not None:
            gap = (recorded - sky.mars_altitude(jd)) * 60
            found[row["night"]].append((into_night(row), minutes, gap))
    checks, lines = [], {}
    for night, values in sorted(found.items()):
        values.sort()
        runs = [[values[0]]]
        for value in values[1:]:
            if value[0] - runs[-1][-1][0] > GAP_HOURS:
                runs.append([])
            runs[-1].append(value)
        middles = []
        for run in runs:
            hours, minutes, gaps = (np.array(column) for column in zip(*run, strict=True))
            middles.append((float(np.median(hours)), float(np.median(minutes))))
            checks.append(
                {
                    "night": night,
                    "hours_after_noon": f"{hours.min():.2f} to {hours.max():.2f}",
                    "altitudes": len(run),
                    "recorded_minus_computed_arcmin": f"{np.median(gaps):.1f}",
                    "clock_offset_minutes": f"{np.median(minutes):.1f}",
                }
            )
        hours, minutes = (np.array(column) for column in zip(*middles, strict=True))
        slope, start = np.polyfit(hours, minutes, 1) if len(middles) > 1 else (0.0, minutes[0])
        lines[night] = (float(slope), float(start))
    return checks, lines


def clock_shift(lines):
    """Minutes to add to the clock of a reading, from the line of its night."""

    def shift(row, _key):
        slope, start = lines.get(row["night"], (0.0, 0.0))
        return slope * into_night(row) + start

    return shift


def group_rows(records):
    rows = []
    for (night, _hip), members in sorted(grouped(records).items()):
        factor = [member["factor"] for member in members]
        rows.append(
            {
                "night": night,
                "star": members[0]["row"]["star"],
                "readings": len(members),
                "sessions": len({member["key"][1] for member in members}),
                "parallax_factor_range": f"{max(factor) - min(factor):.2f}",
                "observed_minus_computed_arcmin": (
                    f"{np.mean([member['left'] for member in members]) / 60:.2f}"
                ),
                "scatter_modern_arcsec": f"{rms(members, 'modern'):.0f}",
                "scatter_tycho_arcsec": f"{rms(members, 'tycho'):.0f}",
            }
        )
    return rows


def study():
    sky = Sky()
    rows = [{**row, "star": STARS[row["hip"]]} for row in read("mars-parallax-1583-readings.csv")]
    records = evaluate(sky, rows)
    checks, lines = clock_checks(sky, read("mars-parallax-1583-altitudes.csv"))
    summary = [summary_row("all nights", records)]
    for night in sorted({record["key"][0] for record in records}):
        summary.append(
            summary_row(night, [record for record in records if record["key"][0] == night])
        )
    for hip, name in STARS.items():
        summary.append(
            summary_row(name, [record for record in records if record["row"]["hip"] == hip])
        )
    for minutes in (-base.STEP_MINUTES, base.STEP_MINUTES):
        shifted = evaluate(sky, rows, lambda _row, _key, minutes=minutes: minutes)
        summary.append(summary_row(f"every clock {minutes:+d} minutes", shifted))
    for sign, word in ((-1, "gaining"), (1, "losing")):
        drifted = evaluate(sky, rows, lambda row, _key, sign=sign: sign * into_night(row))
        summary.append(summary_row(f"clocks {word} a minute an hour", drifted))
    summary.append(
        summary_row(
            "clocks set by the log's altitudes of Mars", evaluate(sky, rows, clock_shift(lines))
        )
    )
    summary.append(summary_row("cold air", evaluate(sky, rows, air=COLD)))
    summary.append(
        summary_row("refractions from the log's table", evaluate(sky, rows, air=base.tycho_table()))
    )
    changes = [
        {("night" if name == "julian_date" else name): value for name, value in row.items()}
        for row in pairs(records)
    ]
    each = np.array([float(row["implied_parallax_arcsec"]) for row in changes])
    summary.append(
        {
            "case": "mean of the pairs",
            "groups": len(each),
            "implied_parallax_arcsec": f"{each.mean():.0f}",
            "standard_error_arcsec": f"{each.std(ddof=1) / np.sqrt(len(each)):.0f}",
        }
    )
    readings = [
        {
            "id": record["row"]["id"],
            "night": record["key"][0],
            "session": record["key"][1],
            "star": record["row"]["star"],
            "clock_expression": record["row"]["clock_expression"],
            "jd_ut": f"{record['jd']:.6f}",
            "observed_arcmin": f"{record['observed'] / 60:.2f}",
            "geocentric_arcmin": f"{record['geocentric'] / 60:.2f}",
            "refraction_arcsec": f"{record['refraction']:.0f}",
            "parallax_factor": f"{record['factor']:.3f}",
            "modern_parallax_arcsec": f"{record['modern']:.0f}",
            "tycho_parallax_arcsec": f"{record['tycho']:.0f}",
            "observed_minus_modern_arcsec": f"{record['left'] - record['modern']:.0f}",
            "observed_minus_tycho_arcsec": f"{record['left'] - record['tycho']:.0f}",
            "computed_altitude_degrees": f"{record['mars_altitude']:.3f}",
            "star_altitude_degrees": f"{record['star_altitude']:.3f}",
        }
        for record in records
    ]
    modern = [sky.modern_parallax(record["jd"]) for record in records]
    notes = {
        "tycho_horizontal_parallax_arcsec": round(sky.tycho_parallax, 1),
        "modern_horizontal_parallax_arcsec": (round(min(modern), 1), round(max(modern), 1)),
        "clock_lines_minutes_per_hour_and_at_noon": {
            night: (round(slope, 2), round(start, 1)) for night, (slope, start) in lines.items()
        },
    }
    tables = {
        "readings": (READING_FIELDS, readings),
        "pairs": (PAIR_FIELDS, changes),
        "summary": (base.SUMMARY_FIELDS, summary),
        "clocks": (CLOCK_FIELDS, checks),
        "groups": (GROUP_FIELDS, group_rows(records)),
    }
    return tables, records, notes


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables, records, notes = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"mars-parallax-1583-{name}.csv", fields, rows)
    return records, notes


def plot(plt, output, records, tycho_parallax, modern_parallax):
    """What is left of each distance against its parallax factor, by star."""
    colors = dict(zip(STARS, ["#00699a", "#996019", "#7a5195", "#5c6670"], strict=True))
    fig, ax = plt.subplots(figsize=(9.5, 5), layout="constrained")
    for (_night, star), members in sorted(grouped(records).items()):
        factor = np.array([member["factor"] for member in members])
        left = np.array([member["left"] for member in members])
        ax.scatter(
            factor - factor.mean(),
            (left - left.mean()) / 60,
            s=34,
            color=colors[star],
            edgecolor="white",
            linewidth=0.5,
            zorder=3,
        )
    span = np.array(ax.get_xlim())
    ax.plot(span, span * tycho_parallax / 60, color="#263445", lw=1.4, ls="--")
    ax.plot(span, span * modern_parallax / 60, color="#263445", lw=1.4)
    ax.annotate(
        f"parallax in the log, {tycho_parallax:.0f}″",
        (0.8 * span[1], 0.8 * span[1] * tycho_parallax / 60),
        xytext=(-8, 0),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=9.5,
    )
    ax.annotate(
        f"parallax from DE441, {modern_parallax:.0f}″",
        (span[0], span[0] * modern_parallax / 60),
        xytext=(8, 10),
        textcoords="offset points",
        ha="left",
        va="bottom",
        fontsize=9.5,
    )
    ax.set_xlim(span)
    ax.legend(
        handles=[
            plt.Line2D([], [], ls="", marker="o", color=colors[star], mec="white", ms=7, label=name)
            for star, name in STARS.items()
        ],
        frameon=False,
        loc="upper left",
        fontsize=9,
    )
    ax.axhline(0, color="#89939f", lw=0.8)
    ax.set(
        xlabel="Parallax factor of the distance, less its mean for the night and star",
        ylabel="Measured − computed distance (arcminutes)",
        title="Mars-to-star distances of 1582–83 against the parallax they would show",
    )
    ax.grid(axis="y", alpha=0.18)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "mars-parallax-1583.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records, notes = write_tables(args.output)
    for name, value in notes.items():
        print(name, value)
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(
        plt,
        args.output,
        records,
        notes["tycho_horizontal_parallax_arcsec"],
        float(np.mean(notes["modern_horizontal_parallax_arcsec"])),
    )


if __name__ == "__main__":
    main()
