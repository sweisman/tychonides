"""Measure the equation of time from Tycho's eclipses of the Moon, and test his table of it.

The printed values come from equation-of-time-inputs.csv beside this script,
which equation_of_time_select.py builds from the catalog. The modern Moon and
Sun come from equation-of-time-ephemeris.csv, which
equation_of_time_ephemeris.py caches from JPL Horizons (DE441).

    python examples/equation_of_time.py --output docs/figures

The script does two things.

1. For each eclipse of the Moon in Tycho's list it takes the printed time of
   the middle, counted from noon of the printed date, and subtracts the
   modern middle in Universal Time. What is left is the longitude of the
   place, as time, plus the equation of time on that day: a clock set by the
   Sun runs ahead of even time at one season and behind it at another.
   The script fits a line to what is left against the modern equation of
   time. A slope of one means that the printed times follow the Sun.
2. It sets every cell of Tycho's printed table of the equation of time beside
   the modern equation of time for the same place of the Sun.

The modern equation of time and the Sun's longitude follow Meeus,
Astronomical Algorithms, chapters 25 and 28, in the low-accuracy form, which
is good to a few seconds of time.
"""

import argparse
import csv
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from eclipse_shadow import Track, clock_lead
from semidiameters import write_csv

HERE = Path(__file__).parent
HVEN_EAST_LONGITUDE = 12 + 41.8 / 60  # Degrees east of Greenwich, at Uraniborg.
YEARS_ON_HVEN = (1576, 1596)  # First and last year in which every eclipse was timed on Hven.
YEAR = 1590  # Year for the modern equation of time set beside the table.
APART = 60  # Minutes from the modern middle beyond which a printed time is not a timing of it.
SIGNS = (
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)
TABLE_FIELDS = [
    "sign",
    "degree",
    "operation",
    "printed_minutes",
    "modern_minutes",
    "printed_less_modern_minutes",
    "less_the_offset_minutes",
]
ECLIPSE_FIELDS = [
    "eclipse",
    "printed_time",
    "sample",
    "modern_middle_jd_ut",
    "printed_less_modern_minutes",
    "modern_equation_minutes",
    "tycho_table_minutes",
    "less_modern_equation_minutes",
]
SUMMARY_FIELDS = ["measure", "value", "uncertainty", "unit", "count"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def sun(julian):
    """Mean longitude, apparent longitude, and obliquity of the Sun in degrees (Meeus, ch. 25)."""
    centuries = (julian - 2451545.0) / 36525
    mean = 280.46646 + 36000.76983 * centuries + 0.0003032 * centuries**2
    anomaly = math.radians(357.52911 + 35999.05029 * centuries - 0.0001537 * centuries**2)
    centre = (
        (1.914602 - 0.004817 * centuries - 0.000014 * centuries**2) * math.sin(anomaly)
        + (0.019993 - 0.000101 * centuries) * math.sin(2 * anomaly)
        + 0.000289 * math.sin(3 * anomaly)
    )
    node = math.radians(125.04 - 1934.136 * centuries)
    apparent = mean + centre - 0.00569 - 0.00478 * math.sin(node)
    obliquity = (
        23.439291
        - 0.0130042 * centuries
        - 1.64e-7 * centuries**2
        + 5.04e-7 * centuries**3
        + 0.00256 * math.cos(node)
    )
    return mean % 360, apparent % 360, obliquity, -0.00478 * math.sin(node)


def sun_longitude(julian):
    """Apparent longitude of the Sun in degrees."""
    return sun(julian)[1]


def modern_equation(julian):
    """Minutes by which the true Sun runs ahead of the mean Sun (Meeus, ch. 28)."""
    mean, apparent, obliquity, nutation = sun(julian)
    longitude, tilt = math.radians(apparent), math.radians(obliquity)
    ascension = math.degrees(math.atan2(math.cos(tilt) * math.sin(longitude), math.cos(longitude)))
    ahead = mean - 0.0057183 - ascension + nutation * math.cos(tilt)
    return ((ahead + 180) % 360 - 180) * 4


def when_sun_at(longitude, year=YEAR):
    """Julian date in a year at which the Sun stands at a longitude."""
    julian = 1721424.5 + 365.25 * (year - 1)
    for _ in range(6):
        julian += ((longitude - sun_longitude(julian) + 180) % 360 - 180) / 0.9856
    return julian


def signed(operation, minutes):
    """A printed cell as minutes by which the Sun's time runs ahead of equal time.

    The table turns apparent time into equal time. Minutes to subtract mean
    that apparent time is ahead; minutes to add mean that it is behind.
    """
    return minutes if operation == "subtract" else -minutes


def printed_equation(cells, longitude):
    """The table's value at a longitude, read between its rows and around the circle."""
    places = sorted(cells)
    wrapped = [places[-1] - 360, *places, places[0] + 360]
    values = [cells[place] for place in (places[-1], *places, places[0])]
    return float(np.interp(longitude % 360 or 360.0, wrapped, values))


def line(xs, ys):
    """Slope, intercept, standard error of the slope, and scatter of a least-squares line."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    slope, intercept = np.polyfit(xs, ys, 1)
    left = ys - (slope * xs + intercept)
    freedom = max(len(xs) - 2, 1)
    spread = float(np.sqrt((left**2).sum() / freedom))
    error = spread / float(np.sqrt(((xs - xs.mean()) ** 2).sum()))
    return float(slope), float(intercept), error, spread


def longitude_minutes(degrees_east):
    """Minutes by which local time is ahead of Greenwich."""
    return degrees_east * 4


def table():
    """Tycho's table: longitude of each cell and its signed minutes, with its printed place."""
    cells = []
    for row in read("equation-of-time-inputs.csv"):
        if row["group"] != "Tycho's table" or not row["value_exact"]:
            continue
        sign, degree = row["row"].rsplit(" ", 1)
        minutes = float(Fraction(row["value_exact"]) / 60)
        place = 30.0 * SIGNS.index(sign) + int(degree)
        cells.append((place, sign, int(degree), row["panel"], signed(row["panel"], minutes)))
    return sorted(cells)


def listed():
    """Tycho's list: seconds after noon of the printed time of each eclipse, by printed date."""
    return {
        row["row"]: float(Fraction(row["value_exact"]))
        for row in read("equation-of-time-inputs.csv")
        if row["group"] == "Tycho's list"
    }


def tracks():
    by_eclipse = {}
    for row in read("equation-of-time-ephemeris.csv"):
        by_eclipse.setdefault(row["eclipse"], []).append(row)
    return {key: Track(rows) for key, rows in by_eclipse.items()}


def tabulated():
    """Each cell beside the modern equation of time, and the constant between the two."""
    cells = table()
    modern = [modern_equation(when_sun_at(place)) for place, *_ in cells]
    gaps = [cell[4] - now for cell, now in zip(cells, modern, strict=True)]
    offset = float(np.mean(gaps))
    rows = [
        {
            "sign": sign,
            "degree": degree,
            "operation": operation,
            "printed_minutes": f"{printed:.1f}",
            "modern_minutes": f"{now:.2f}",
            "printed_less_modern_minutes": f"{gap:.2f}",
            "less_the_offset_minutes": f"{gap - offset:.2f}",
        }
        for (_, sign, degree, operation, printed), now, gap in zip(cells, modern, gaps, strict=True)
    ]
    return rows, offset, [gap - offset for gap in gaps]


def timed():
    """Each eclipse of the list beside the modern middle and the equation of time of its day."""
    cells = {place: printed for place, *_, printed in table()}
    paths, east = tracks(), longitude_minutes(HVEN_EAST_LONGITUDE)
    rows = []
    for key, clock in sorted(listed().items()):
        hours, minutes = divmod(round(clock / 60), 60)
        row = dict.fromkeys(ECLIPSE_FIELDS, "")
        row.update(eclipse=key, printed_time=f"{hours}h {minutes:02d}m")
        track = paths.get(key)
        if track is None:
            row["sample"] = "set aside: no full Moon within four days of the printed date"
        else:
            lead = clock_lead(key, clock, track.middle)
            equation = modern_equation(track.middle)
            year = int(key[:4])
            if track.least > track.modern + track.at["moon"]:
                row["sample"] = "set aside: the full Moon of the printed date was not eclipsed"
            elif abs(lead - east) > APART:
                row["sample"] = "set aside: the printed date and hour are not those of the eclipse"
            elif YEARS_ON_HVEN[0] <= year <= YEARS_ON_HVEN[1]:
                row["sample"] = "Hven"
            else:
                row["sample"] = "another place"
            row.update(
                modern_middle_jd_ut=f"{track.middle:.4f}",
                printed_less_modern_minutes=f"{lead:.1f}",
                modern_equation_minutes=f"{equation:.1f}",
                tycho_table_minutes=f"{printed_equation(cells, sun_longitude(track.middle)):.1f}",
                less_modern_equation_minutes=f"{lead - equation:.1f}",
            )
        rows.append(row)
    return rows


def study():
    """Rows of the three output tables."""
    cells, offset, left = tabulated()
    eclipses = timed()
    sample = [row for row in eclipses if row["sample"] == "Hven"]
    leads = [float(row["printed_less_modern_minutes"]) for row in sample]
    equations = [float(row["modern_equation_minutes"]) for row in sample]
    table_values = [float(row["tycho_table_minutes"]) for row in sample]
    slope, intercept, error, spread = line(equations, leads)
    east = np.array(leads) - np.array(equations)
    by_table = np.array(leads) - np.array(table_values)
    count = len(sample)

    def entry(measure, value, uncertainty, unit, number):
        return {
            "measure": measure,
            "value": value,
            "uncertainty": uncertainty,
            "unit": unit,
            "count": number,
        }

    worst = max(range(len(left)), key=lambda index: abs(left[index]))
    summary = [
        entry(
            "Slope of the printed times against the modern equation of time",
            f"{slope:.2f}",
            f"{error:.2f}",
            "minutes per minute",
            count,
        ),
        entry(
            "Printed time less modern middle, where the equation of time is zero",
            f"{intercept:.1f}",
            "",
            "minutes",
            count,
        ),
        entry("Scatter about that line", f"{spread:.1f}", "", "minutes", count),
        entry(
            "Printed time less modern middle and modern equation of time, mean",
            f"{east.mean():.1f}",
            f"{east.std(ddof=1) / math.sqrt(count):.1f}",
            "minutes",
            count,
        ),
        entry("The same, scatter of one eclipse", f"{east.std(ddof=1):.1f}", "", "minutes", count),
        entry(
            "Printed time less modern middle, scatter with no equation of time taken off",
            f"{np.std(leads, ddof=1):.1f}",
            "",
            "minutes",
            count,
        ),
        entry(
            "Printed time less modern middle and Tycho's table, scatter",
            f"{by_table.std(ddof=1):.1f}",
            "",
            "minutes",
            count,
        ),
        entry(
            "Longitude of Uraniborg as time",
            f"{longitude_minutes(HVEN_EAST_LONGITUDE):.1f}",
            "",
            "minutes",
            "",
        ),
        entry(
            "Tycho's table less the modern equation of time, mean",
            f"{offset:.2f}",
            "",
            "minutes",
            len(left),
        ),
        entry(
            "The same less its mean, root mean square",
            f"{float(np.sqrt(np.mean(np.square(left)))):.2f}",
            "",
            "minutes",
            len(left),
        ),
        entry(
            f"The same, largest, at {cells[worst]['sign']} {cells[worst]['degree']}",
            f"{left[worst]:.2f}",
            "",
            "minutes",
            "",
        ),
    ]
    return cells, eclipses, summary


def write_tables(output):
    """Write every numerical output."""
    cells, eclipses, summary = study()
    write_csv(output / "equation-of-time-table.csv", TABLE_FIELDS, cells)
    write_csv(output / "equation-of-time-eclipses.csv", ECLIPSE_FIELDS, eclipses)
    write_csv(output / "equation-of-time-summary.csv", SUMMARY_FIELDS, summary)
    return cells, eclipses, summary


def plot(plt, output):
    """The eclipses against the modern equation of time, and the table beside the modern curve."""
    cells, eclipses, summary = study()
    east = float(summary[3]["value"])
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.6, 8.4), layout="constrained")
    span = np.array([-17.0, 18.0])
    top.plot(
        span, span + east, color="#00699a", lw=2, zorder=1, label="If the times follow the Sun"
    )
    top.axhline(
        east, color="#7c8794", lw=1.2, ls=(0, (5, 3)), zorder=1, label="If they were even time"
    )
    for name, face in (("Hven", "#c8553d"), ("another place", "white")):
        chosen = [row for row in eclipses if row["sample"] == name]
        top.plot(
            [float(row["modern_equation_minutes"]) for row in chosen],
            [float(row["printed_less_modern_minutes"]) for row in chosen],
            "o",
            ms=7,
            color="#c8553d",
            markerfacecolor=face,
            markeredgewidth=1.4,
            zorder=3,
            label="Timed on Hven, 1576 to 1596" if name == "Hven" else "Timed elsewhere",
        )
    top.set_xlim(-17.5, 18.5)
    top.set_xlabel("Modern equation of time on the day of the eclipse, minutes")
    top.set_ylabel("Printed middle less modern middle, minutes")
    top.set_title("Tycho's eclipses of the Moon keep the Sun's time", loc="left")
    top.legend(loc="upper left", frameon=False, fontsize=9.5)

    offset = float(summary[8]["value"])
    places = [30 * SIGNS.index(row["sign"]) + row["degree"] for row in cells]
    fine = np.arange(0.0, 360.5, 1.0)
    bottom.plot(
        fine,
        [modern_equation(when_sun_at(place)) + offset for place in fine],
        color="#00699a",
        lw=2,
        zorder=1,
        label=f"Modern equation of time, raised {offset:.1f} minutes",
    )
    bottom.plot(
        places,
        [float(row["printed_minutes"]) for row in cells],
        "o",
        ms=3.4,
        color="#c8553d",
        zorder=3,
        label="Tycho's table, each cell",
    )
    bottom.axhline(0, color="#7c8794", lw=0.8)
    bottom.set_xticks(range(0, 361, 30), [*(name[:3] for name in SIGNS), ""], fontsize=9.5)
    bottom.set_xlim(0, 360)
    bottom.set_xlabel("Place of the Sun, from the first point of Aries")
    bottom.set_ylabel("Minutes to subtract from the Sun's time")
    bottom.set_title("Tycho's table of the equation of time", loc="left")
    bottom.legend(loc="upper left", frameon=False, fontsize=9.5)
    for ax in (top, bottom):
        ax.grid(color="#e3e7ec", lw=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.savefig(output / "equation-of-time.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    _cells, eclipses, summary = write_tables(args.output)
    for row in summary:
        print(
            f"{row['measure']}: {row['value']} {row['uncertainty'] and '± ' + row['uncertainty']}"
        )
    for row in eclipses:
        if row["sample"] != "Hven":
            print(
                row["eclipse"],
                row["printed_time"],
                row["printed_less_modern_minutes"],
                row["sample"],
            )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output)


if __name__ == "__main__":
    main()
