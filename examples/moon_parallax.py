"""Measure the Moon's parallax from the altitudes that Tycho's logs take at a stated azimuth.

The readings come from moon-parallax-altitudes.csv and Tycho's printed
distances from moon-parallax-inputs.csv, which moon_parallax_select.py builds
from the catalog. The DE441 positions of the Moon and the Sun come from
moon-parallax-ephemeris.csv, which moon_parallax_ephemeris.py caches from JPL
Horizons.

    python examples/moon_parallax.py --output docs/figures

Each row of the logs gives an azimuth to which the quadrant was set, the limb
of the Moon that reached it, the altitude of a limb or a horn at that moment,
and the clock. The rules below were fixed before any difference was computed.

1. The instant of a row is the moment at which the named limb of the DE441
   Moon, seen from Uraniborg, stood at the stated azimuth. The clock only
   chooses among such moments: the row is used when one of them falls within
   30 minutes of the printed clock. The clock is read as apparent solar time,
   with its hours counted from noon or from midnight, and the night is taken
   to bear the date of either of its two civil days. Where the heading states
   the side of the meridian, only that side is searched. Where two moments
   qualify, the one that fits the clock's error on the other rows of that
   night within 5 minutes is taken.
2. The altitude compared is that of the named point on the lit figure of the
   Moon. A horn stands at the end of the line of the horns. A limb is the edge
   of the lit figure on that side: the limb itself where it is lit, and
   otherwise the horn of a crescent or the terminator of a gibbous Moon. A
   heading that says only upper or lower is read as the limb. The limb of the
   azimuth is read the same way.
3. A row is set aside when its altitude stands more than 30 minutes of arc
   from DE441.
4. Modern refraction is that of Bennett at standard conditions.
5. The parallax a row shows is the altitude of the Moon's centre seen from the
   centre of the Earth, less the altitude of the centre that the row gives
   once refraction is removed. The rows of one date share a weight of one.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
import functools
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import numpy as np
from planetary_parallax import LATITUDE
from refraction_tables import bennett
from solstice_altitudes import write_csv

HERE = Path(__file__).parent
FLATTENING = 1 / 298.257223563
EARTH_RADIUS = 6378137.0  # Meters, at the equator.
AU = 149597870.7 / 6378.137  # Earth radii in an astronomical unit.
MOON_RADIUS = 0.2725076  # The Moon's radius in Earth radii.
HOURS = 40  # Hourly DE441 positions cached for each date.
LEAD_HOURS = 2  # The first of them stands this long before 0h UT of the date.
CLOCK_MINUTES = 30  # A moment this near the printed clock is a candidate.
NIGHT_MINUTES = 5  # A second candidate must fit the night's clock error this well.
STEP_MINUTES = 5  # Step of the search for the moment a limb reaches an azimuth.
FLAG_ARCMIN = 30  # A row this far from DE441 is counted and set aside.
SIDES = {  # The measure of the lit figure's lie that a side of the disc uses, and its sign.
    "upper": ("lift", 1.0),
    "lower": ("lift", -1.0),
    "western": ("turn", 1.0),
    "eastern": ("turn", -1.0),
}
POINTS = (
    "upper limb",
    "upper terminator",
    "upper horn",
    "lower limb",
    "lower terminator",
    "lower horn",
    "centre",
)
READINGS = (  # A way of reading the clock, its days after midnight of the date, and the hours it fits.
    ("from noon of the day before", -0.5, lambda hours: hours >= 12),
    ("from midnight", 0.0, lambda hours: True),
    ("from noon", 0.5, lambda hours: True),
    ("from midnight of the day after", 1.0, lambda hours: hours < 12),
)
PARTS = ("upper limb", "upper horn", "upper", "lower limb", "lower horn", "lower", "centre")
TERMS = ("altitude_zero_arcmin", "parallax_ratio", "limb_excess_arcmin", "azimuth_zero_arcmin")
MODELS = {
    "parallax alone": ("parallax_ratio",),
    "parallax and the limb": ("parallax_ratio", "limb_excess_arcmin"),
    "parallax, the limb, and the zero of the azimuths": (
        "parallax_ratio",
        "limb_excess_arcmin",
        "azimuth_zero_arcmin",
    ),
    "all four": TERMS,
}
ROW_FIELDS = [
    "altitude_id",
    "julian_date",
    "source_id",
    "printed_page",
    "part",
    "limb",
    "side",
    "side_basis",
    "azimuth_degrees",
    "altitude_degrees",
    "clock_expression",
    "hour_basis",
    "jd_ut",
    "clock_minus_instant_minutes",
    "status",
    "point",
    "azimuth_point",
    "limb_sign",
    "elongation_degrees",
    "semidiameter_arcmin",
    "refraction_arcmin",
    "altitude_per_azimuth",
    "log_minus_de441_arcmin",
    "parallax_de441_arcmin",
    "parallax_log_arcmin",
    "horizontal_de441_arcmin",
    "horizontal_log_arcmin",
]
SUMMARY_FIELDS = [
    "set",
    "rows",
    "dates",
    "dates_below_de441",
    "log_minus_de441_median_arcmin",
    "log_minus_de441_mean_arcmin",
    "log_minus_de441_error_arcmin",
    "log_minus_de441_rms_arcmin",
    "horizontal_de441_mean_arcmin",
    "horizontal_log_mean_arcmin",
    "horizontal_log_error_arcmin",
    "ratio_mean",
    "ratio_error",
]
NIGHT_FIELDS = [
    "julian_date",
    "side",
    "rows",
    "rows_kept",
    "parts",
    "hour_basis",
    "clock_minus_instant_minutes",
    "elongation_degrees",
    "altitude_degrees",
    "altitude_per_azimuth",
    "parallax_de441_arcmin",
    "log_minus_de441_mean_arcmin",
    "log_minus_de441_spread_arcmin",
    "horizontal_de441_arcmin",
    "horizontal_log_arcmin",
]
FIT_FIELDS = ["model", "term", "value", "error", "rows", "dates", "residual_rms_arcmin"]
PRINTED_FIELDS = [
    "place",
    "distance_earth_radii",
    "printed_parallax",
    "parallax_from_distance_arcmin",
    "printed_diameter",
    "printed_diameter_arcmin",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def wrapped(angle):
    """An angle in degrees from -180 to 180."""
    return (angle + 180) % 360 - 180


def mean_sidereal(jd_ut):
    """Mean sidereal time at Greenwich in degrees (Meeus, Astronomical Algorithms, 12.4)."""
    days = jd_ut - 2451545.0
    centuries = days / 36525
    turn = 280.46061837 + 360.98564736629 * days
    return float((turn + 0.000387933 * centuries**2 - centuries**3 / 38710000) % 360)


def equation_of_equinoxes(jd_ut):
    """Degrees to add to the mean sidereal time for the nutation, from its four largest terms."""
    centuries = (jd_ut - 2451545.0) / 36525
    node = np.deg2rad(125.04452 - 1934.136261 * centuries)
    sun = np.deg2rad(280.4665 + 36000.7698 * centuries)
    moon = np.deg2rad(218.3165 + 481267.8813 * centuries)
    nutation = (
        -17.20 * np.sin(node)
        - 1.32 * np.sin(2 * sun)
        - 0.23 * np.sin(2 * moon)
        + 0.21 * np.sin(2 * node)
    )
    obliquity = np.deg2rad(23.4392911 - 0.0130042 * centuries)
    return float(nutation * np.cos(obliquity) / 3600)


def sidereal(jd_ut):
    """Apparent sidereal time at Uraniborg in degrees."""
    return (mean_sidereal(jd_ut) + equation_of_equinoxes(jd_ut) + mm.SITE_EAST_LONGITUDE) % 360


def figure(latitude, height=0.0):
    """The observer's distance from the Earth's axis and equator, in equatorial radii.

    Returns rho sin(phi') and rho cos(phi') for a latitude in radians and a
    height in meters (Meeus, chapter 11).
    """
    reduced = np.arctan((1 - FLATTENING) * np.tan(latitude))
    lift = height / EARTH_RADIUS
    return (
        float((1 - FLATTENING) * np.sin(reduced) + lift * np.sin(latitude)),
        float(np.cos(reduced) + lift * np.cos(latitude)),
    )


def direction(azimuth, altitude):
    """Unit vector toward an azimuth west of south and an altitude, both in degrees."""
    turn, lift = np.deg2rad(azimuth), np.deg2rad(altitude)
    return np.array([np.cos(lift) * np.cos(turn), np.cos(lift) * np.sin(turn), np.sin(lift)])


def topocentric(ascension, declination, distance, local_sidereal, latitude=LATITUDE):
    """Where a body at a distance in Earth radii is seen from the observer, in degrees.

    The azimuth is counted from the south and is positive toward the west.
    The parallax is the altitude seen from the centre of the Earth less the
    altitude seen from the observer, both above the observer's horizon.
    """
    hour = np.deg2rad(local_sidereal - ascension)
    tilt = np.deg2rad(declination)
    body = distance * np.array(
        [
            np.sin(latitude) * np.cos(tilt) * np.cos(hour) - np.cos(latitude) * np.sin(tilt),
            np.cos(tilt) * np.sin(hour),
            np.cos(latitude) * np.cos(tilt) * np.cos(hour) + np.sin(latitude) * np.sin(tilt),
        ]
    )
    rho_sin, rho_cos = figure(latitude)
    observer = np.array(
        [
            np.sin(latitude) * rho_cos - np.cos(latitude) * rho_sin,
            0.0,
            np.cos(latitude) * rho_cos + np.sin(latitude) * rho_sin,
        ]
    )
    seen = body - observer
    away = float(np.linalg.norm(seen))
    altitude = float(np.rad2deg(np.arcsin(seen[2] / away)))
    central = float(np.rad2deg(np.arcsin(body[2] / distance)))
    return {
        "altitude": altitude,
        "azimuth": float(np.rad2deg(np.arctan2(seen[1], seen[0]))),
        "distance": away,
        "semidiameter": float(np.rad2deg(np.arcsin(MOON_RADIUS / away))),
        "geocentric_altitude": central,
        "parallax": central - altitude,
        "horizontal": float(np.rad2deg(np.arcsin(1 / distance))),
    }


class Track:
    """Hourly positions of the Moon and the Sun, with the places between them."""

    POINTS = 6

    def __init__(
        self, jd, ascension, declination, distance, sun_jd, sun_ascension, sun_declination
    ):
        self.jd = np.asarray(jd, dtype=float)
        self.ascension = self.unwound(ascension)
        self.declination = np.asarray(declination, dtype=float)
        self.distance = np.asarray(distance, dtype=float)
        self.sun_jd = np.asarray(sun_jd, dtype=float)
        self.sun_ascension = self.unwound(sun_ascension)
        self.sun_declination = np.asarray(sun_declination, dtype=float)

    @staticmethod
    def unwound(angles):
        return np.rad2deg(np.unwrap(np.deg2rad(np.asarray(angles, dtype=float))))

    def curve(self, values, jd):
        """A polynomial through the nearest samples, read at one moment."""
        count = min(self.POINTS, len(self.jd))
        first = int(np.searchsorted(self.jd, jd)) - count // 2
        first = min(max(first, 0), len(self.jd) - count)
        steps = self.jd[first : first + count] - jd
        total = 0.0
        for index in range(count):
            others = np.delete(steps, index)
            total += values[first + index] * np.prod(-others / (steps[index] - others))
        return float(total)

    def moon(self, jd):
        """Right ascension and declination in degrees, and distance in Earth radii."""
        return (
            self.curve(self.ascension, jd) % 360,
            self.curve(self.declination, jd),
            self.curve(self.distance, jd),
        )

    def sun(self, jd):
        """Right ascension and declination of the Sun in degrees."""
        return (
            float(np.interp(jd, self.sun_jd, self.sun_ascension)) % 360,
            float(np.interp(jd, self.sun_jd, self.sun_declination)),
        )


def disc(moon, sun):
    """How the lit part of the Moon lies to the vertical, from two unit vectors.

    The vectors point to the Moon and to the Sun, with the third axis toward
    the zenith and the second toward the west. The horn is the height of the
    upper horn above the centre, as a part of the semidiameter.
    """

    def flat(vector):
        across = vector - np.dot(vector, moon) * moon
        return across / np.linalg.norm(across)

    zenith = np.array([0.0, 0.0, 1.0])
    up, toward = flat(zenith), flat(sun)
    west = np.cross(zenith, moon)
    west /= np.linalg.norm(west)
    return {
        "lift": float(np.dot(toward, up)),
        "turn": float(np.dot(toward, west)),
        "bulge": max(0.0, -float(np.dot(moon, sun))),
    }


def lean(side, shape):
    """Cosine of the angle between a side of the disc and the direction of the Sun."""
    name, sign = SIDES[side]
    return sign * shape[name]


def edge(leaning, bulge):
    """Distance of the edge of the lit figure from the centre, in semidiameters.

    Toward the Sun the edge is the limb. Away from it a crescent ends at its
    horn and a gibbous Moon at its terminator, an ellipse whose shorter half
    axis is the bulge.
    """
    if leaning >= 0:
        return 1.0
    return float(np.sqrt(max(0.0, 1 - leaning**2 * (1 - bulge**2))))


def offset(part, shape):
    """Height of a named point above the centre, in semidiameters."""
    side, _, kind = part.partition(" ")
    if side == "centre":
        return 0.0
    sign = SIDES[side][1]
    if kind == "horn":
        return sign * edge(-abs(shape["lift"]), 0.0)
    return sign * edge(lean(side, shape), shape["bulge"])


def point(part, shape):
    """What a named point is on the lit figure: a limb, a horn, or the terminator."""
    side, _, kind = part.partition(" ")
    if side == "centre" or kind == "horn":
        return part
    if lean(side, shape) >= 0:
        return f"{side} limb"
    return f"{side} terminator" if shape["bulge"] > 0 else f"{side} horn"


def limb_shift(limb, seen):
    """Azimuth of the edge of the lit figure on one side less that of the centre, in degrees."""
    reach = edge(lean(limb, seen), seen["bulge"])
    across = reach * np.sin(np.deg2rad(seen["semidiameter"])) / np.cos(np.deg2rad(seen["altitude"]))
    return SIDES[limb][1] * float(np.rad2deg(np.arcsin(across)))


def moon_seen(track, jd):
    """The Moon from Uraniborg at a moment."""
    ascension, declination, distance = track.moon(jd)
    return topocentric(ascension, declination, distance, sidereal(jd))


def place(track, jd):
    """The Moon from Uraniborg at a moment, with the lie of its lit part."""
    seen = moon_seen(track, jd)
    local = sidereal(jd)
    sun = topocentric(*track.sun(jd), AU, local)
    moon = direction(seen["azimuth"], seen["altitude"])
    toward = direction(sun["azimuth"], sun["altitude"])
    elongation = float(np.rad2deg(np.arccos(np.clip(np.dot(moon, toward), -1, 1))))
    return {**seen, **disc(moon, toward), "elongation": elongation}


def crossings(track, azimuth, limb, start, end):
    """Moments between two Julian dates at which a limb stood at an azimuth."""

    def miss(jd):
        seen = place(track, jd)
        return wrapped(seen["azimuth"] + limb_shift(limb, seen) - azimuth)

    count = max(2, int(np.ceil((end - start) * 1440 / STEP_MINUTES)) + 1)
    moments = np.linspace(start, end, count)
    misses = [miss(jd) for jd in moments]
    found = []
    for index in range(count - 1):
        low, high = misses[index], misses[index + 1]
        if low == 0:
            found.append(float(moments[index]))
        if low * high >= 0 or abs(low) > 90 or abs(high) > 90:
            continue
        before, after = moments[index], moments[index + 1]
        for _ in range(30):
            middle = (before + after) / 2
            if miss(middle) * low > 0:
                before = middle
            else:
                after = middle
        found.append(float((before + after) / 2))
    return found


def apparent_hours(path, jd):
    """Apparent solar time at Uraniborg in hours: the Sun's hour angle, counted from midnight."""
    return ((sidereal(jd) - path.sun(jd)[0]) / 15 + 12) % 24


def clock_instants(day, seconds, path):
    """The UT Julian dates a printed clock may name, each with the way it is read.

    The clock shows apparent solar time. Its hours run from midnight or from
    noon, and a night bears the date of either of its two civil days.
    """
    hours = float(Fraction(seconds)) / 3600
    midnight = mm.julian_day_number(day) - 0.5 - mm.SITE_EAST_LONGITUDE / 360
    found = []
    for basis, shift, fits in READINGS:
        if not fits(hours):
            continue
        moment = midnight + shift + hours / 24
        for _ in range(3):
            ahead = wrapped((apparent_hours(path, moment) - hours - shift * 24) * 15) / 15
            moment -= ahead / 24
        found.append((basis, moment))
    return found


def window(day):
    """UT Julian dates of the hourly positions cached for a date."""
    start = mm.julian_day_number(day) - 0.5 - LEAD_HOURS / 24
    return [start + hour / 24 for hour in range(HOURS)]


@functools.cache
def observations():
    return read("moon-parallax-altitudes.csv")


def wanted():
    """Every UT Julian date at which the study uses a DE441 position."""
    days = sorted({date.fromisoformat(row["julian_date"]) for row in observations()})
    return sorted({round(jd, 6) for day in days for jd in window(day)})


@functools.cache
def load_ephemeris():
    return {row["jd_ut"]: row for row in read("moon-parallax-ephemeris.csv")}


@functools.cache
def track(day):
    """The cached positions of a date as a track."""
    cached = load_ephemeris()
    hours = window(day)
    rows = [cached[f"{jd:.6f}"] for jd in hours]

    def column(name):
        return [float(row[name]) for row in rows]

    return Track(
        hours,
        column("moon_ascension_degrees"),
        column("moon_declination_degrees"),
        [float(row["moon_distance_au"]) * AU for row in rows],
        hours,
        column("sun_ascension_degrees"),
        column("sun_declination_degrees"),
    )


def candidates(row, path):
    """Every moment near the printed clock at which the named limb stood at the azimuth."""
    day = date.fromisoformat(row["julian_date"])
    azimuth = float(Fraction(row["azimuth_arcseconds_exact"])) / 3600
    sides = (row["side"],) if row["side"] else ("west", "east")
    reach = CLOCK_MINUTES / 1440
    found = []
    for basis, clock in clock_instants(day, row["clock_seconds"], path):
        for side in sides:
            target = azimuth if side == "west" else -azimuth
            start, end = max(clock - reach, path.jd[0]), min(clock + reach, path.jd[-1])
            if end <= start:
                continue
            for moment in crossings(path, target, row["limb"], start, end):
                found.append(
                    {
                        "jd": moment,
                        "side": side,
                        "hour_basis": basis,
                        "late": (clock - moment) * 1440,
                    }
                )
    return found


def instants(rows):
    """The moment of each row, or the reason it has none."""
    found = [candidates(row, track(date.fromisoformat(row["julian_date"]))) for row in rows]
    nightly = {}
    for row, options in zip(rows, found, strict=True):
        if len(options) == 1:
            nightly.setdefault((row["julian_date"], options[0]["hour_basis"]), []).append(
                options[0]["late"]
            )
    chosen = []
    for row, options in zip(rows, found, strict=True):
        if not options:
            chosen.append((None, "no moment within 30 minutes of the clock"))
        elif len(options) == 1:
            chosen.append((options[0], ""))
        else:
            fitting = [
                option
                for option in options
                if (row["julian_date"], option["hour_basis"]) in nightly
                and abs(
                    option["late"] - np.median(nightly[row["julian_date"], option["hour_basis"]])
                )
                <= NIGHT_MINUTES
            ]
            if len(fitting) == 1:
                chosen.append((fitting[0], ""))
            else:
                chosen.append((None, "two moments within 30 minutes of the clock"))
    return chosen


def refracted(altitude):
    """Apparent altitude in degrees of a point at an airless altitude, and the refraction."""
    apparent = altitude
    for _ in range(4):
        apparent = altitude + float(bennett(apparent)) / 3600
    return apparent, apparent - altitude


def slope(path, jd):
    """Change of the Moon's altitude for a change of its azimuth, at a moment."""
    step = 1 / 1440
    before, after = moon_seen(path, jd - step), moon_seen(path, jd + step)
    return (after["altitude"] - before["altitude"]) / wrapped(after["azimuth"] - before["azimuth"])


def row_records(rows):
    """Each selected row beside DE441 at its moment."""
    lines = []
    for row, (moment, reason) in zip(rows, instants(rows), strict=True):
        line = {name: row.get(name, "") for name in ROW_FIELDS}
        line["azimuth_degrees"] = f"{float(Fraction(row['azimuth_arcseconds_exact'])) / 3600:.4f}"
        altitude = float(Fraction(row["altitude_arcseconds_exact"])) / 3600
        line["altitude_degrees"] = f"{altitude:.4f}"
        if moment is None:
            line["status"] = "no moment: " + reason
            lines.append(line)
            continue
        path = track(date.fromisoformat(row["julian_date"]))
        seen = place(path, moment["jd"])
        part = offset(row["part"], seen)
        apparent, refraction = refracted(seen["altitude"] + part * seen["semidiameter"])
        difference = (altitude - apparent) * 60
        parallax = seen["parallax"] * 60
        shown = parallax - difference
        status = "kept" if abs(difference) <= FLAG_ARCMIN else "set aside: more than 30′ from DE441"
        line |= {
            "side": moment["side"],
            "side_basis": "heading" if row["side"] else "clock",
            "hour_basis": moment["hour_basis"],
            "jd_ut": f"{moment['jd']:.6f}",
            "clock_minus_instant_minutes": f"{moment['late']:.2f}",
            "status": status,
            "point": point(row["part"], seen),
            "azimuth_point": point(f"{row['limb']} limb", seen),
            "limb_sign": f"{part:.4f}",
            "elongation_degrees": f"{seen['elongation']:.1f}",
            "semidiameter_arcmin": f"{seen['semidiameter'] * 60:.2f}",
            "refraction_arcmin": f"{refraction * 60:.2f}",
            "altitude_per_azimuth": f"{slope(path, moment['jd']):.4f}",
            "log_minus_de441_arcmin": f"{difference:.2f}",
            "parallax_de441_arcmin": f"{parallax:.2f}",
            "parallax_log_arcmin": f"{shown:.2f}",
            "horizontal_de441_arcmin": f"{seen['horizontal'] * 60:.2f}",
            "horizontal_log_arcmin": f"{seen['horizontal'] * 60 * shown / parallax:.2f}",
        }
        lines.append(line)
    return lines


def date_means(lines, field):
    """The mean of a field on each date."""
    nights = {}
    for line in lines:
        nights.setdefault(line["julian_date"], []).append(float(line[field]))
    return np.array([np.mean(values) for values in nights.values()])


def by_date(lines, field):
    """Mean over the dates of the mean of each date, its standard error, and the dates."""
    means = date_means(lines, field)
    if len(means) == 0:
        return float("nan"), float("nan"), 0
    error = float(np.std(means, ddof=1) / np.sqrt(len(means))) if len(means) > 1 else float("nan")
    return float(np.mean(means)), error, len(means)


def shown(number, places=2):
    return "" if np.isnan(number) else f"{number:.{places}f}"


def summary_rows(lines):
    """Means of the kept rows, together and by part of the Moon and side of the meridian."""
    kept = [line for line in lines if line["status"] == "kept"]
    sets = [("every kept row", kept)]
    sets += [(name, [line for line in kept if line["point"] == name]) for name in POINTS]
    sets += [
        (f"{side} of the meridian", [line for line in kept if line["side"] == side])
        for side in ("east", "west")
    ]
    rows = []
    for name, members in sets:
        if not members:
            continue
        ratios = [
            {
                **line,
                "ratio": float(line["parallax_log_arcmin"]) / float(line["parallax_de441_arcmin"]),
            }
            for line in members
        ]
        mean, error, dates = by_date(members, "log_minus_de441_arcmin")
        values = np.array([float(line["log_minus_de441_arcmin"]) for line in members])
        modern, _, _ = by_date(members, "horizontal_de441_arcmin")
        log, log_error, _ = by_date(members, "horizontal_log_arcmin")
        ratio, ratio_error, _ = by_date(ratios, "ratio")
        nightly = date_means(members, "log_minus_de441_arcmin")
        rows.append(
            {
                "set": name,
                "rows": len(members),
                "dates": dates,
                "dates_below_de441": int(np.sum(nightly < 0)),
                "log_minus_de441_median_arcmin": shown(float(np.median(nightly))),
                "log_minus_de441_mean_arcmin": shown(mean),
                "log_minus_de441_error_arcmin": shown(error),
                "log_minus_de441_rms_arcmin": shown(float(np.sqrt(np.mean(values**2)))),
                "horizontal_de441_mean_arcmin": shown(modern),
                "horizontal_log_mean_arcmin": shown(log),
                "horizontal_log_error_arcmin": shown(log_error),
                "ratio_mean": shown(ratio, 4),
                "ratio_error": shown(ratio_error, 4),
            }
        )
    return rows


def night_rows(lines):
    """One line for each date and side of the meridian."""
    rows = []
    for day, side in sorted({(line["julian_date"], line["side"]) for line in lines}):
        members = [line for line in lines if (line["julian_date"], line["side"]) == (day, side)]
        kept = [line for line in members if line["status"] == "kept"]
        timed = [line for line in members if line["jd_ut"]]
        row = {name: "" for name in NIGHT_FIELDS}
        row |= {
            "julian_date": day,
            "side": side,
            "rows": len(members),
            "rows_kept": len(kept),
            "parts": ", ".join(sorted({line["part"] for line in members})),
            "hour_basis": ", ".join(sorted({line["hour_basis"] for line in timed})),
        }
        if timed:
            late = [float(line["clock_minus_instant_minutes"]) for line in timed]
            row["clock_minus_instant_minutes"] = f"{np.median(late):.1f}"
        if kept:

            def mean(name, group=kept):
                return float(np.mean([float(line[name]) for line in group]))

            values = np.array([float(line["log_minus_de441_arcmin"]) for line in kept])
            spread = float(np.std(values, ddof=1)) if len(kept) > 1 else float("nan")
            row |= {
                "elongation_degrees": f"{mean('elongation_degrees'):.0f}",
                "altitude_degrees": f"{mean('altitude_degrees'):.1f}",
                "altitude_per_azimuth": f"{mean('altitude_per_azimuth'):.2f}",
                "parallax_de441_arcmin": f"{mean('parallax_de441_arcmin'):.2f}",
                "log_minus_de441_mean_arcmin": f"{values.mean():.2f}",
                "log_minus_de441_spread_arcmin": shown(spread),
                "horizontal_de441_arcmin": f"{mean('horizontal_de441_arcmin'):.2f}",
                "horizontal_log_arcmin": f"{mean('horizontal_log_arcmin'):.2f}",
            }
        rows.append(row)
    return rows


def solve(lines, terms):
    """Least squares for the named terms, the rows of one date sharing a weight of one."""
    count = {}
    for line in lines:
        count[line["julian_date"]] = count.get(line["julian_date"], 0) + 1
    weights = np.sqrt([1 / count[line["julian_date"]] for line in lines])
    columns = {
        "altitude_zero_arcmin": np.ones(len(lines)),
        "parallax_ratio": -np.array([float(line["parallax_de441_arcmin"]) for line in lines]),
        "limb_excess_arcmin": np.array([float(line["limb_sign"]) for line in lines]),
        "azimuth_zero_arcmin": -np.array([float(line["altitude_per_azimuth"]) for line in lines]),
    }
    design = np.column_stack([columns[term] for term in terms])
    target = np.array([float(line["log_minus_de441_arcmin"]) for line in lines])
    found, *_ = np.linalg.lstsq(design * weights[:, None], target * weights, rcond=None)
    rest = (target - design @ found) * weights
    return found, float(np.sqrt(np.sum(rest**2) / np.sum(weights**2)))


def fit(lines, terms=TERMS):
    """Each term with its error from leaving out one date at a time, and the residual."""
    kept = [line for line in lines if line["status"] == "kept"]
    found, residual = solve(kept, terms)
    days = sorted({line["julian_date"] for line in kept})
    spread = np.full(len(terms), np.nan)
    if len(days) > len(terms):
        trials = np.array(
            [solve([line for line in kept if line["julian_date"] != day], terms)[0] for day in days]
        )
        scale = (len(days) - 1) / len(days)
        spread = np.sqrt(scale * np.sum((trials - trials.mean(axis=0)) ** 2, axis=0))
    result = {}
    for term, value, error in zip(terms, found, spread, strict=True):
        result[term] = (float(value) + (1.0 if term == "parallax_ratio" else 0.0), float(error))
    result["residual_rms_arcmin"] = residual
    result["rows"], result["dates"] = len(kept), len(days)
    return result


def fit_rows(lines):
    rows = []
    for name, terms in MODELS.items():
        found = fit(lines, terms)
        for term in terms:
            value, error = found[term]
            rows.append(
                {
                    "model": name,
                    "term": term,
                    "value": f"{value:.4f}",
                    "error": shown(error, 4),
                    "rows": found["rows"],
                    "dates": found["dates"],
                    "residual_rms_arcmin": f"{found['residual_rms_arcmin']:.2f}",
                }
            )
    return rows


def sixtieths(expression):
    """A printed pair of whole numbers as the first with sixtieths of the second."""
    whole, part = expression.split()
    return int(whole) + int(part) / 60


def printed_rows():
    """Tycho's column of his table of the Moon, with the parallax each distance gives."""
    items = {row["item"]: row for row in read("moon-parallax-inputs.csv")}
    rows = []
    for name in sorted(
        {item.split(": ")[1] for item in items},
        key=lambda place: -float(Fraction(items[f"distance: {place}"]["value_exact"])),
    ):
        distance = float(Fraction(items[f"distance: {name}"]["value_exact"]))
        diameter = items[f"diameter: {name}"]["expression"]
        rows.append(
            {
                "place": name,
                "distance_earth_radii": f"{distance:.4f}",
                "printed_parallax": items[f"parallax: {name}"]["expression"],
                "parallax_from_distance_arcmin": f"{np.rad2deg(np.arcsin(1 / distance)) * 60:.2f}",
                "printed_diameter": diameter,
                "printed_diameter_arcmin": f"{sixtieths(diameter):.2f}",
            }
        )
    return rows


def study():
    """Rows of the five output tables."""
    lines = row_records(observations())
    return {
        "rows": (ROW_FIELDS, lines),
        "summary": (SUMMARY_FIELDS, summary_rows(lines)),
        "nights": (NIGHT_FIELDS, night_rows(lines)),
        "fit": (FIT_FIELDS, fit_rows(lines)),
        "printed": (PRINTED_FIELDS, printed_rows()),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"moon-parallax-{name}.csv", fields, rows)
    return tables


def plot(plt, output, tables):
    """Each altitude beside DE441 against the parallax, and the parallax each date shows."""
    ink, quiet, east, west, printed = "#263445", "#89939f", "#00699a", "#c8553d", "#8a6d1f"
    fig, (top, low) = plt.subplots(
        2, 1, figsize=(8.8, 9.6), layout="constrained", height_ratios=(1.0, 1.05)
    )
    kept = [line for line in tables["rows"][1] if line["status"] == "kept"]

    def column(lines, name):
        return np.array([float(line[name]) for line in lines])

    top.scatter(
        column(kept, "parallax_de441_arcmin"),
        column(kept, "log_minus_de441_arcmin"),
        s=12,
        color=quiet,
        linewidth=0,
        label="one altitude",
    )
    for side, color, marker in (("east", east, "o"), ("west", west, "s")):
        members = [line for line in kept if line["side"] == side]
        days = sorted({line["julian_date"] for line in members})
        groups = [[line for line in members if line["julian_date"] == day] for day in days]
        top.scatter(
            [column(group, "parallax_de441_arcmin").mean() for group in groups],
            [column(group, "log_minus_de441_arcmin").mean() for group in groups],
            s=62,
            color=color,
            marker=marker,
            edgecolor="white",
            linewidth=0.9,
            zorder=3,
            label=f"mean of one date, {side} of the meridian",
        )
    ratio = float(tables["fit"][1][0]["value"])
    span = np.array([28.0, 60.0])
    top.plot(span, 0 * span, color=ink, lw=1.4, label="equal to DE441")
    top.plot(
        span,
        -(ratio - 1) * span,
        color=ink,
        lw=1.4,
        ls=(0, (5, 3)),
        label=f"a parallax {ratio:.3f} times that of DE441",
    )
    top.set_xlim(*span)
    top.set_ylim(-17, 15)
    top.set(
        xlabel="Parallax in altitude from DE441 (arcminutes)",
        ylabel="Altitude in the log less DE441 (arcminutes)",
        title="The Moon's altitudes in Tycho's logs beside DE441",
    )
    top.legend(frameon=False, loc="upper left", fontsize=9, ncols=2)

    days = sorted({line["julian_date"] for line in kept})
    nights = [[line for line in kept if line["julian_date"] == day] for day in days]
    places = np.arange(len(nights))
    shown_by_log = [column(night, "horizontal_log_arcmin") for night in nights]
    low.errorbar(
        places,
        [values.mean() for values in shown_by_log],
        yerr=[
            values.std(ddof=1) / np.sqrt(len(values)) if len(values) > 1 else 0.0
            for values in shown_by_log
        ],
        fmt="o",
        ms=7.5,
        color=east,
        mec="white",
        mew=0.9,
        elinewidth=1.2,
        zorder=3,
        label="shown by the altitudes of the date",
    )
    low.scatter(
        places,
        [column(night, "horizontal_de441_arcmin").mean() for night in nights],
        s=46,
        marker="D",
        color=ink,
        edgecolor="white",
        linewidth=0.9,
        zorder=4,
        label="DE441",
    )
    for row in tables["printed"][1]:
        height = float(row["parallax_from_distance_arcmin"])
        low.axhline(height, color=printed, lw=1.2, ls=(0, (4, 3)), zorder=1)
        low.annotate(
            row["place"].replace(" at ", ",\n", 1) if " at " in row["place"] else row["place"],
            (len(nights) - 0.3, height),
            va="center",
            fontsize=8,
            linespacing=0.95,
            color=ink,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0},
        )
    low.plot(
        [], [], color=printed, lw=1.2, ls=(0, (4, 3)), label="from the distances of Tycho's table"
    )
    low.set_xticks(places, days, rotation=55, ha="right", fontsize=8.5)
    low.set_xlim(-0.6, len(nights) + 3.3)
    low.set_ylim(42.5, 71)
    low.set(
        ylabel="Horizontal parallax of the Moon (arcminutes)",
        title="The horizontal parallax on each date",
    )
    low.legend(frameon=False, loc="lower left", fontsize=9, ncols=3)
    for ax in (top, low):
        ax.grid(alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "moon-parallax.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    for name in ("summary", "fit"):
        for row in tables[name][1]:
            print(*row.values(), sep=" | ")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
