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
import functools
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from eclipse_shadow import STRUCK_OUT, Track, clock_lead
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
    "modern_oblique_part_minutes",
    "tycho_table_minutes",
    "tycho_second_table_minutes",
    "less_modern_equation_minutes",
]
SUMMARY_FIELDS = ["measure", "value", "uncertainty", "unit", "count"]
PHASE_ORDER = ("beginning", "immersion", "middle", "emersion", "end")
PHASE_FIELDS = [
    "eclipse",
    "phase",
    "account",
    "place",
    "quantity",
    "printed_time",
    "sample",
    "counted",
    "modern_phase_jd_ut",
    "printed_less_modern_minutes",
    "modern_equation_minutes",
    "modern_oblique_part_minutes",
    "tycho_table_minutes",
    "tycho_second_table_minutes",
    "less_equation_and_longitude_minutes",
]
OBLIQUE_FIELDS = [
    "sign",
    "degree",
    "tycho_operation",
    "tycho_minutes",
    "longomontanus_minutes",
    "modern_minutes",
    "with_his_obliquity_minutes",
    "tycho_less_modern_minutes",
    "tycho_less_his_obliquity_minutes",
    "longomontanus_less_tycho_minutes",
]
TYCHO_OBLIQUITY = 23 + 31.5 / 60  # Degrees, as Tycho prints the obliquity of the ecliptic.
MIDDLE_FIELDS = [
    "eclipse",
    "listed_as",
    "list_time",
    "list_less_modern_minutes",
    "logs_times",
    "logs_less_modern_minutes",
    "list_less_logs_minutes",
]
SAME = 0.25  # Days within which two modern middles are those of one eclipse.
DIAL = 12 * 3600  # Seconds of the dial on which the logs count the hours.
HVEN_PLACES = {"in meridiano Huenenſi"}  # A stated place that is Tycho's own station.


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


def oblique_part(longitude, obliquity):
    """Minutes of the equation of time that come from the slant of the ecliptic alone.

    Four minutes for each degree by which the Sun's longitude is more than its right
    ascension.
    """
    place, tilt = math.radians(longitude), math.radians(obliquity)
    ascension = math.degrees(math.atan2(math.cos(tilt) * math.sin(place), math.cos(place)))
    return ((longitude - ascension + 180) % 360 - 180) * 4


def modern_parts(julian):
    """The modern equation of time in two parts, in minutes.

    The first comes from the Sun's unequal motion along the ecliptic and the second from the
    slant of the ecliptic to the equator. Together they are the modern equation of time.
    """
    _, apparent, obliquity, _ = sun(julian)
    oblique = oblique_part(apparent, obliquity)
    return modern_equation(julian) - oblique, oblique


def quadrant(cells, longitude):
    """Read a table of the first quarter of the circle at any place of the Sun.

    The table gives the first three signs. It serves the next three read backward with the
    other operation, and the remaining six in the same way.
    """
    place, sign = longitude % 180, 1.0
    if place > 90:
        place, sign = 180 - place, -1.0
    arguments = sorted(cells)
    return sign * float(np.interp(place, arguments, [cells[argument] for argument in arguments]))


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


def quarter(group):
    """A printed table of one quarter of the circle: each cell by sign and degree, in minutes.

    A cell gives its size and the operation at the head of its column, where one is printed.
    """
    cells = {}
    for row in read("equation-of-time-inputs.csv"):
        if row["group"] == group:
            sign, degree = row["row"].rsplit(" ", 1)
            cells[(sign, int(degree))] = (float(Fraction(row["value_exact"]) / 60), row["panel"])
    return cells


@functools.cache
def second_table():
    """Tycho's second table by degrees from the first point of Aries, as signed minutes.

    The last degree of one sign and the first of the next are one place. Their mean is taken.
    """
    places = {}
    for (sign, degree), (minutes, operation) in quarter("Tycho's second table").items():
        places.setdefault(30 * SIGNS.index(sign) + degree, []).append(signed(operation, minutes))
    return {place: float(np.mean(values)) for place, values in places.items()}


def oblique_tables():
    """Each cell of Tycho's second table and of Longomontanus's beside the modern part."""
    second, danish = quarter("Tycho's second table"), quarter("Longomontanus's table")
    rows = []
    for sign, degree in sorted(second, key=lambda cell: (SIGNS.index(cell[0]), cell[1])):
        place = 30.0 * SIGNS.index(sign) + degree
        minutes, operation = second[(sign, degree)]
        printed = signed(operation, minutes)
        modern = oblique_part(place, sun(when_sun_at(place))[2])
        own = oblique_part(place, TYCHO_OBLIQUITY)
        other = danish[(sign, degree)][0]
        rows.append(
            {
                "sign": sign,
                "degree": degree,
                "tycho_operation": operation,
                "tycho_minutes": f"{printed:.2f}",
                "longomontanus_minutes": f"{other:.2f}",
                "modern_minutes": f"{modern:.2f}",
                "with_his_obliquity_minutes": f"{own:.2f}",
                "tycho_less_modern_minutes": f"{printed - modern:.2f}",
                "tycho_less_his_obliquity_minutes": f"{printed - own:.2f}",
                "longomontanus_less_tycho_minutes": f"{other - abs(printed):.2f}",
            }
        )
    return rows


def logged():
    """Times of a phase of an eclipse of the Moon in Tycho's logs."""
    return [row for row in read("eclipse-phases-inputs.csv") if row["body"] == "Moon"]


def nights():
    """Recorded date of every eclipse of the study, from the list and from the logs."""
    return sorted(set(listed()) | {row["eclipse"] for row in logged()})


@functools.cache
def tracks():
    by_eclipse = {}
    for row in read("equation-of-time-ephemeris.csv"):
        by_eclipse.setdefault(row["eclipse"], []).append(row)
    return {key: Track(rows) for key, rows in by_eclipse.items()}


def dial_lead(clock, julian):
    """Minutes by which a printed hour is ahead of a UT Julian date, on a twelve-hour dial.

    The logs count the hours from noon on some pages and from midnight on others. The lead
    taken is the one within six hours. The longitude and the equation of time together stay
    far inside that.
    """
    after_noon = (julian - math.floor(julian)) * 86400
    lead = (clock - after_noon) % DIAL
    return (lead - DIAL if lead > DIAL / 2 else lead) / 60


def station(time):
    """Where a time of the logs stands, read from the printed words beside it.

    A time is set aside when its account is struck out on the page, when the page calls it
    equated, which is even time and not the Sun's, and when the page says that the eclipse
    would have begun then, which Tycho inferred afterwards. A time with no stated place in
    the years on Hven is taken as timed there.
    """
    year = int(time["eclipse"][:4])
    if (time["eclipse"], time["account"]) in STRUCK_OUT:
        return "set aside: struck out on the page"
    if "equated" in time["label"]:
        return "set aside: given in even time"
    if time["label"].startswith("would have begun"):
        return "set aside: inferred afterwards"
    if time["place"] and time["place"] not in HVEN_PLACES:
        return "another place or year"
    if not YEARS_ON_HVEN[0] <= year <= YEARS_ON_HVEN[1]:
        return "another place or year"
    return "Hven"


def counted(times):
    """The times of one phase of one eclipse that enter the numbers.

    A time enters when it was taken at Tycho's station on Hven and is not struck out. Where
    the page gives the phase both as the clock showed it and as corrected, the corrected
    times enter.
    """
    kept = [time for time in times if time["sample"] == "Hven"]
    corrected = [time for time in kept if time["quantity"] != "recorded_clock"]
    return corrected or kept


def phases():
    """Each time of a phase in the logs beside the modern instant of that phase.

    The modern instant is the contact of the Moon's limb with the modern shadow, or the
    least separation for a middle.
    """
    paths, east = tracks(), longitude_minutes(HVEN_EAST_LONGITUDE)
    cells = {place: printed for place, *_, printed in table()}
    rows = []
    for time in logged():
        clock = float(Fraction(time["value_exact"]))
        hours, rest = divmod(round(clock), 3600)
        row = dict.fromkeys(PHASE_FIELDS, "")
        row.update(
            {key: time[key] for key in ("eclipse", "phase", "account", "place", "quantity")},
            printed_time=f"{hours}h {rest // 60:02d}m {rest % 60:02d}s",
            sample=station(time),
        )
        track = paths[time["eclipse"]]
        instant = track.contacts(track.modern).get(time["phase"])
        if instant is not None:
            lead, equation = dial_lead(clock, instant), modern_equation(instant)
            row.update(
                modern_phase_jd_ut=f"{instant:.4f}",
                printed_less_modern_minutes=f"{lead:.1f}",
                modern_equation_minutes=f"{equation:.1f}",
                modern_oblique_part_minutes=f"{modern_parts(instant)[1]:.1f}",
                tycho_table_minutes=f"{printed_equation(cells, sun_longitude(instant)):.1f}",
                tycho_second_table_minutes=f"{quadrant(second_table(), sun_longitude(instant)):.1f}",
                less_equation_and_longitude_minutes=f"{lead - equation - east:.1f}",
            )
        rows.append(row)
    groups = {}
    for row in rows:
        groups.setdefault((row["eclipse"], row["phase"]), []).append(row)
    for members in groups.values():
        kept = {id(row) for row in counted(members) if row["modern_phase_jd_ut"]}
        for row in members:
            row["counted"] = "yes" if id(row) in kept else "no"
    return rows


def phase_points(rows):
    """One point for each phase of each eclipse: the median of its counted times.

    A point gives the eclipse, the phase, the modern equation of time, the value of Tycho's
    table, and the printed hour less the modern instant and the longitude of Uraniborg.
    """
    east = longitude_minutes(HVEN_EAST_LONGITUDE)
    groups = {}
    for row in rows:
        if row["counted"] == "yes":
            groups.setdefault((row["eclipse"], row["phase"]), []).append(row)
    points = []
    for (eclipse, phase), members in sorted(groups.items()):
        lead = float(np.median([float(row["printed_less_modern_minutes"]) for row in members]))
        points.append(
            {
                "eclipse": eclipse,
                "phase": phase,
                "equation": float(members[0]["modern_equation_minutes"]),
                "oblique": float(members[0]["modern_oblique_part_minutes"]),
                "table": float(members[0]["tycho_table_minutes"]),
                "second": float(members[0]["tycho_second_table_minutes"]),
                "lead": lead - east,
            }
        )
    return points


def phase_fit(points):
    """Least-squares slope with an offset of its own for each phase.

    Each point is a phase, a quantity to set the leads against, and a lead. Returns the
    slope and the offsets by phase.
    """
    names = sorted({phase for phase, _, _ in points})
    design = np.array([[float(phase == name) for name in names] + [x] for phase, x, _ in points])
    solution, *_ = np.linalg.lstsq(design, np.array([y for _, _, y in points]), rcond=None)
    return float(solution[-1]), dict(zip(names, map(float, solution[:-1]), strict=True))


def left_over(points, kept=None):
    """What Tycho's second table leaves in each lead, with the part that the table omits.

    The second table holds the part of the equation of time that comes from the slant of the
    ecliptic. The part it omits comes from the Sun's unequal motion. Each point is returned
    as its phase, the omitted part, and the lead with the table's value taken off.
    """
    return [
        (point["phase"], point["equation"] - point["oblique"], point["lead"] - point["second"])
        for point in points
        if kept is None or point["eclipse"] in kept
    ]


def omitted_slope(points):
    """Slope of what the second table leaves against the part it omits, with its standard error.

    A slope of zero means that the table takes off all there is. A slope of one means that
    the clocks kept the whole equation of time. The standard error comes from leaving out
    each eclipse in turn.
    """
    eclipses = sorted({point["eclipse"] for point in points})

    def slope(kept):
        return phase_fit(left_over(points, set(kept)))[0]

    return slope(eclipses), jackknife(eclipses, slope)


def jackknife(groups, estimate):
    """Standard error of an estimate, from leaving out each group in turn."""
    groups = list(groups)
    left = np.array([estimate([kept for kept in groups if kept != out]) for out in groups])
    count = len(groups)
    return float(np.sqrt((count - 1) / count * ((left - left.mean()) ** 2).sum()))


def spread_within(pairs):
    """Scatter of values about the mean of their own group. Each pair is a group and a value."""
    groups = {}
    for group, value in pairs:
        groups.setdefault(group, []).append(value)
    squares = sum(
        float(((np.array(values) - np.mean(values)) ** 2).sum()) for values in groups.values()
    )
    return math.sqrt(squares / max(len(pairs) - len(groups), 1))


def middles(rows):
    """The middle that the list prints beside the middle that the logs give for the same eclipse.

    Two recorded dates name one eclipse when their modern middles agree. The middle of the
    logs is the median of its counted times.
    """
    paths = tracks()
    printed = {
        row["eclipse"]: row
        for row in timed()
        if row["printed_less_modern_minutes"] and not row["sample"].startswith("set aside")
    }
    logs = {}
    for row in rows:
        if row["phase"] == "middle" and row["counted"] == "yes":
            logs.setdefault(row["eclipse"], []).append(float(row["printed_less_modern_minutes"]))
    found = []
    for eclipse, leads in sorted(logs.items()):
        middle = paths[eclipse].middle
        partners = [key for key in printed if abs(paths[key].middle - middle) < SAME]
        if not partners:
            continue
        partner = printed[partners[0]]
        listed_lead, logs_lead = (
            float(partner["printed_less_modern_minutes"]),
            float(np.median(leads)),
        )
        found.append(
            {
                "eclipse": eclipse,
                "listed_as": partner["eclipse"],
                "list_time": partner["printed_time"],
                "list_less_modern_minutes": f"{listed_lead:.1f}",
                "logs_times": len(leads),
                "logs_less_modern_minutes": f"{logs_lead:.1f}",
                "list_less_logs_minutes": f"{listed_lead - logs_lead:.1f}",
            }
        )
    return found


def entry(measure, value, uncertainty, unit, number):
    return {
        "measure": measure,
        "value": value,
        "uncertainty": uncertainty,
        "unit": unit,
        "count": number,
    }


def list_points(sample):
    """The eclipses of Tycho's list as points, in the form of the phases of the logs."""
    east = longitude_minutes(HVEN_EAST_LONGITUDE)
    return [
        {
            "eclipse": row["eclipse"],
            "phase": "middle",
            "equation": float(row["modern_equation_minutes"]),
            "oblique": float(row["modern_oblique_part_minutes"]),
            "table": float(row["tycho_table_minutes"]),
            "second": float(row["tycho_second_table_minutes"]),
            "lead": float(row["printed_less_modern_minutes"]) - east,
        }
        for row in sample
    ]


def list_summary(sample):
    """What Tycho's second table leaves in the hours of his list."""
    points = list_points(sample)
    slope, error = omitted_slope(points)
    return [
        entry(
            "Printed time less modern middle and Tycho's second table, scatter",
            f"{np.std([point['lead'] - point['second'] for point in points], ddof=1):.1f}",
            "",
            "minutes",
            len(points),
        ),
        entry(
            "The same, slope against the part that the second table omits",
            f"{slope:.2f}",
            f"{error:.2f}",
            "minutes per minute",
            len(points),
        ),
    ]


def tables_summary(rows):
    """How the two tables of one part stand to the modern part and to each other."""

    def spread(field):
        values = np.array([float(row[field]) for row in rows])
        worst = int(np.argmax(np.abs(values)))
        return [
            entry(
                f"{NAMES[field]}, root mean square",
                f"{float(np.sqrt(np.mean(values**2))):.2f}",
                "",
                "minutes",
                len(values),
            ),
            entry(
                f"The same, largest, at {rows[worst]['sign']} {rows[worst]['degree']}",
                f"{values[worst]:.2f}",
                "",
                "minutes",
                "",
            ),
        ]

    apart = [row for row in rows if float(row["longomontanus_less_tycho_minutes"])]
    return [
        *spread("tycho_less_modern_minutes"),
        *spread("tycho_less_his_obliquity_minutes"),
        entry(
            "Cells of Longomontanus's table that differ from Tycho's second table",
            len(apart),
            "",
            "cells",
            len(rows),
        ),
    ]


NAMES = {
    "tycho_less_modern_minutes": (
        "Tycho's second table less the modern part from the slant of the ecliptic"
    ),
    "tycho_less_his_obliquity_minutes": (
        "Tycho's second table less the same part with his own obliquity"
    ),
}


def logs_summary(rows, paired):
    """What the phases timed in the logs show, as rows of the summary."""
    points = phase_points(rows)
    eclipses = sorted({point["eclipse"] for point in points})
    east = longitude_minutes(HVEN_EAST_LONGITUDE)

    def slope(kept):
        chosen = [point for point in points if point["eclipse"] in set(kept)]
        return phase_fit([(point["phase"], point["equation"], point["lead"]) for point in chosen])[
            0
        ]

    def spread(taken_off):
        return f"{spread_within([(point['phase'], point['lead'] - taken_off(point)) for point in points]):.1f}"

    omitted = omitted_slope(points)
    left = [(point, point["lead"] - point["equation"]) for point in points]
    by_eclipse = np.array(
        [np.mean([value for point, value in left if point["eclipse"] == key]) for key in eclipses]
    )
    error = by_eclipse.std(ddof=1) / math.sqrt(len(eclipses))
    summary = [
        entry("Logs: eclipses with a phase timed on Hven", len(eclipses), "", "eclipses", ""),
        entry("Logs: timed phases of those eclipses", len(points), "", "phases", ""),
        entry(
            "Logs: slope of the timed phases against the modern equation of time",
            f"{slope(eclipses):.2f}",
            f"{jackknife(eclipses, slope):.2f}",
            "minutes per minute",
            len(points),
        ),
    ]
    for name in PHASE_ORDER:
        values = np.array([value for point, value in left if point["phase"] == name])
        summary.append(
            entry(
                f"Logs: {name}, printed time less modern instant, equation of time, and longitude",
                f"{values.mean():.1f}",
                f"{values.std(ddof=1) / math.sqrt(len(values)):.1f}",
                "minutes",
                len(values),
            )
        )
    summary += [
        entry(
            "Logs: the same for every phase, mean of the eclipses",
            f"{by_eclipse.mean():.1f}",
            f"{error:.1f}",
            "minutes",
            len(eclipses),
        ),
        entry(
            "Logs: the same, scatter of one eclipse",
            f"{by_eclipse.std(ddof=1):.1f}",
            "",
            "minutes",
            len(eclipses),
        ),
        entry(
            "Logs: longitude of Uraniborg from the timed phases",
            f"{(east + by_eclipse.mean()) / 4:.1f}",
            f"{error / 4:.1f}",
            "degrees east",
            len(eclipses),
        ),
        entry(
            "Logs: scatter about the mean of each phase, no equation of time taken off",
            spread(lambda point: 0.0),
            "",
            "minutes",
            len(points),
        ),
        entry(
            "Logs: scatter about the mean of each phase, modern equation of time taken off",
            spread(lambda point: point["equation"]),
            "",
            "minutes",
            len(points),
        ),
        entry(
            "Logs: scatter about the mean of each phase, Tycho's table taken off",
            spread(lambda point: point["table"]),
            "",
            "minutes",
            len(points),
        ),
        entry(
            "Logs: scatter about the mean of each phase, Tycho's second table taken off",
            spread(lambda point: point["second"]),
            "",
            "minutes",
            len(points),
        ),
        entry(
            "Logs: the same, slope against the part that the second table omits",
            f"{omitted[0]:.2f}",
            f"{omitted[1]:.2f}",
            "minutes per minute",
            len(points),
        ),
    ]
    gaps = np.array([float(row["list_less_logs_minutes"]) for row in paired])
    summary.append(
        entry(
            "Middle of the list less middle of the logs, same eclipse",
            f"{gaps.mean():.1f}",
            f"{gaps.std(ddof=1) / math.sqrt(len(gaps)):.1f}",
            "minutes",
            len(gaps),
        )
    )
    return summary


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
                modern_oblique_part_minutes=f"{modern_parts(track.middle)[1]:.1f}",
                tycho_table_minutes=f"{printed_equation(cells, sun_longitude(track.middle)):.1f}",
                tycho_second_table_minutes=(
                    f"{quadrant(second_table(), sun_longitude(track.middle)):.1f}"
                ),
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
    timings = phases()
    paired = middles(timings)
    oblique = oblique_tables()
    summary += list_summary(sample) + logs_summary(timings, paired) + tables_summary(oblique)
    return cells, eclipses, timings, paired, oblique, summary


def write_tables(output):
    """Write every numerical output."""
    cells, eclipses, timings, paired, oblique, summary = study()
    write_csv(output / "equation-of-time-table.csv", TABLE_FIELDS, cells)
    write_csv(output / "equation-of-time-eclipses.csv", ECLIPSE_FIELDS, eclipses)
    write_csv(output / "equation-of-time-phases.csv", PHASE_FIELDS, timings)
    write_csv(output / "equation-of-time-middles.csv", MIDDLE_FIELDS, paired)
    write_csv(output / "equation-of-time-oblique.csv", OBLIQUE_FIELDS, oblique)
    write_csv(output / "equation-of-time-summary.csv", SUMMARY_FIELDS, summary)
    return cells, eclipses, timings, paired, oblique, summary


def plot(plt, output):
    """The eclipses against the modern equation of time, and the table beside the modern curve."""
    cells, eclipses, _timings, _paired, _oblique, summary = study()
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


def tidy(ax):
    ax.grid(color="#e3e7ec", lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def by_eclipse(points):
    """One mark for each eclipse: the omitted part, and what the second table leaves.

    Where an eclipse has several phases, the mean difference of each kind of phase is taken
    off first and the phases are averaged.
    """
    _, offsets = phase_fit(left_over(points))
    marks = {}
    for point, (phase, omitted, left) in zip(points, left_over(points), strict=True):
        marks.setdefault(point["eclipse"], []).append((omitted, left - offsets[phase]))
    return np.array([np.mean(values, axis=0) for values in marks.values()])


def plot_parts(plt, output):
    """What Tycho's second table leaves in the list and in the logs, against the part it omits."""
    _cells, eclipses, timings, _paired, _oblique, _summary = study()
    sample = [row for row in eclipses if row["sample"] == "Hven"]
    panels = (
        ("Tycho's list of 1602: the middles of 15 eclipses", list_points(sample)),
        ("Tycho's logs: 29 timed phases of 13 eclipses", phase_points(timings)),
    )
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 8.4), layout="constrained", sharex=True)
    span = np.array([-9.0, 9.0])
    for ax, (title, points) in zip(axes, panels, strict=True):
        marks = by_eclipse(points)
        across, up = marks[:, 0].mean(), marks[:, 1].mean()
        ax.plot(
            span,
            up + (span - across),
            color="#00699a",
            lw=2,
            zorder=1,
            label="If the clocks kept the whole equation of time",
        )
        ax.axhline(
            up,
            color="#7c8794",
            lw=1.2,
            ls=(0, (5, 3)),
            zorder=1,
            label="If the second table took off all there is",
        )
        ax.plot(marks[:, 0], marks[:, 1], "o", ms=7, color="#c8553d", zorder=3, label="One eclipse")
        ax.set_xlim(-9.5, 9.5)
        ax.set_ylabel("Left by the second table, minutes")
        ax.set_title(title, loc="left")
        tidy(ax)
    axes[0].legend(loc="upper left", frameon=False, fontsize=9.5)
    axes[1].set_xlabel("Part of the modern equation of time from the Sun's unequal motion, minutes")
    fig.savefig(output / "equation-of-time-parts.png", dpi=170)
    plt.close(fig)


def plot_phases(plt, output):
    """Each kind of phase timed in the logs against its modern instant."""
    points = phase_points(study()[2])
    fig, ax = plt.subplots(figsize=(8.6, 4.8), layout="constrained")
    ax.axhline(0, color="#7c8794", lw=1.2, zorder=1)
    for index, name in enumerate(PHASE_ORDER):
        values = np.array([p["lead"] - p["equation"] for p in points if p["phase"] == name])
        places = index + np.linspace(-0.16, 0.16, len(values))
        ax.plot(places, np.sort(values), "o", ms=6, color="#c8553d", alpha=0.75, zorder=3)
        error = values.std(ddof=1) / math.sqrt(len(values))
        ax.errorbar(
            index + 0.3,
            values.mean(),
            yerr=error,
            fmt="D",
            ms=6,
            color="#263445",
            capsize=4,
            zorder=4,
        )
        ax.annotate(
            f"{values.mean():+.1f}".replace("-", "−"),
            (index + 0.3, values.mean()),
            textcoords="offset points",
            xytext=(9, -3),
            fontsize=9.5,
            color="#263445",
        )
    ax.set_xticks(
        range(len(PHASE_ORDER)),
        [
            f"{name.capitalize()}\n{sum(p['phase'] == name for p in points)} eclipses"
            for name in PHASE_ORDER
        ],
    )
    ax.set_xlim(-0.5, len(PHASE_ORDER) - 0.2)
    ax.set_ylabel("Printed time less modern instant,\nequation of time, and longitude, minutes")
    ax.set_title("Each kind of phase in Tycho's logs against its modern instant", loc="left")
    ax.plot([], [], "o", ms=6, color="#c8553d", alpha=0.75, label="One eclipse")
    ax.errorbar([], [], yerr=[], fmt="D", ms=6, color="#263445", capsize=4, label="Mean")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    tidy(ax)
    fig.savefig(output / "equation-of-time-phases.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    _cells, eclipses, _timings, _paired, _oblique, summary = write_tables(args.output)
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
    plot_parts(plt, args.output)
    plot_phases(plt, args.output)


if __name__ == "__main__":
    main()
