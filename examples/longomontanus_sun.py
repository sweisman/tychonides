"""Measure Longomontanus's solar theory and Tycho's tables from 36 noon altitudes of the Sun.

The altitudes, the places reduced from them, the places from Tycho's tables,
and the elements of Longomontanus's theory come from
longomontanus-sun-altitudes.csv and longomontanus-sun-inputs.csv beside this
script, which longomontanus_sun_select.py builds from the catalog. Tycho's
printed equinoxes, parallax, and elements come from solar-theory-inputs.csv
with the seconds-precision tropical year from precession-inputs.csv and the
solar refraction table from refraction-tables.csv. The DE441
positions of the Sun come from longomontanus-sun-ephemeris.csv, which
longomontanus_sun_ephemeris.py caches from JPL Horizons, and from
solar-theory-ephemeris.csv.

    python examples/longomontanus_sun.py --output docs/figures

The script first runs Longomontanus's theory from its own epochs and sets it
beside his worked example. It then sets each printed altitude beside the
altitude at which the DE441 Sun would be seen, repeats his reduction of the
altitude, and measures three places of the Sun from DE441 on each day: the
place he reduced from the altitude, the place from Tycho's tables, and the
place from his own theory. It finds his equinoxes for 1584 to 1588 and follows
his Sun through 1588. Last, it sets his eccentricity, his apogee, and his two
tables by author beside the modern values of each year.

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
import solar_theory as st
from refraction_tables import MODERN_SOLAR_PARALLAX
from solstice_altitudes import Corrections, air, noon, printed, seen, write_csv

HERE = Path(__file__).parent
EPOCH = 1721424.0  # Julian date of noon on January 1 of the year 1, Julian calendar.
COMMON_YEAR = 365  # Days in the year for which he states the Sun's motion.
JULIAN_YEAR = 365.25
CREATION = 3966  # Years of the world at the start of the year 1: he counts 5,554 to 1588.
TABLE_YEARS = 6300  # Julian years of the last row of his table of the Sun's mean motions.
COPENHAGEN = (55.680, 12.573)  # Latitude and east longitude of the university quarter.
FAR = 300  # Arcseconds from DE441 beyond which an altitude is set aside.
NEAR = 40  # Arcseconds within which his reduction, repeated, is counted as the print's.
SAME = 15  # Arcseconds within which a printed difference agrees with its two columns.
EQUINOCTIAL = ("vernal equinox", "autumnal equinox")
ROW_FIELDS = [
    "place",
    "row",
    "julian_date",
    "altitude",
    "jd_ut",
    "de441_longitude_degrees",
    "altitude_minus_de441_arcsec",
    "altitude_set_aside",
    "reduced_again_minus_printed_arcsec",
    "observed_minus_de441_arcmin",
    "tycho_table_minus_de441_arcmin",
    "longomontanus_minus_de441_arcmin",
    "tycho_table_minus_observed_arcsec",
    "longomontanus_minus_observed_arcsec",
    "printed_difference_arcsec",
    "printed_difference_check",
]
PLACE_FIELDS = [
    "place",
    "rows",
    "kept",
    "altitude_minus_de441_arcsec",
    "altitude_scatter_arcsec",
    "observed_minus_de441_arcmin",
    "tycho_table_minus_de441_arcmin",
    "longomontanus_minus_de441_arcmin",
    "tycho_table_minus_observed_arcsec",
    "tycho_table_standard_error_arcsec",
    "tycho_table_rms_arcsec",
    "longomontanus_minus_observed_arcsec",
    "longomontanus_standard_error_arcsec",
    "longomontanus_rms_arcsec",
]
EXAMPLE_FIELDS = ["quantity", "printed", "printed_arcsec", "recomputed_arcsec", "difference_arcsec"]
EQUINOX_FIELDS = [
    "item",
    "julian_date",
    "tycho_minus_de441_hours",
    "longomontanus_minus_de441_hours",
    "longomontanus_minus_tycho_hours",
]
ELEMENT_FIELDS = ["element", "longomontanus", "tycho", "modern", "unit"]
AUTHOR_FIELDS = [
    "table",
    "author",
    "years_of_the_world",
    "year",
    "printed",
    "by_his_rule",
    "modern",
    "printed_minus_modern_arcmin",
]
YEAR_FIELDS = [
    "jd_ut",
    "de441_longitude_degrees",
    "tycho_minus_de441_arcmin",
    "longomontanus_minus_de441_arcmin",
]
SUMMARY_FIELDS = ["statistic", "value", "unit"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


@functools.cache
def items():
    """Every printed element of Longomontanus by name."""
    return {row["item"]: row for row in read("longomontanus-sun-inputs.csv")}


def value(name):
    return st.number(items()[name])


def day_count(day):
    """Days from his epoch of Christ to noon of a Julian-calendar date."""
    return mm.julian_day_number(day) - EPOCH


def table_time(jd_ut):
    """Days from his epoch in the Sun's time at Uraniborg, for a UT Julian date."""
    return float(jd_ut + mm.SITE_EAST_LONGITUDE / 360 + st.equation_of_time(jd_ut) - EPOCH)


def tabled_rate(printed, years, stated):
    """Degrees a day from a row of his table of mean motions.

    The row prints the motion in a span of Julian years beyond whole circles.
    The motion he states for a day counts the circles.
    """
    days = years * JULIAN_YEAR
    circles = round((stated * days - printed) / 360)
    return (printed + 360 * circles) / days


class Theory:
    """Longomontanus's Sun: mean motions from an epoch, an epicycle, and a moving equinox.

    The mean motions are those of the last row of his table, which his worked
    example follows. The motions he states for a common year are kept beside
    them.
    """

    def __init__(self, printed_items):
        def number(name):
            return st.number(printed_items[name])

        def tabled(kind, stated):
            row = number(f"motion in {kind} in {TABLE_YEARS} Julian years") / 3600
            return tabled_rate(row, TABLE_YEARS, stated)

        self.longitude0 = number("mean longitude at the epoch of Christ") / 3600
        self.anomaly0 = number("anomaly at the epoch of Christ") / 3600
        self.stated_longitude_rate = (
            number("motion in longitude in a common year") / 3600 / COMMON_YEAR
        )
        self.stated_anomaly_rate = number("motion in anomaly in a common year") / 3600 / COMMON_YEAR
        self.longitude_rate = tabled("longitude", self.stated_longitude_rate)
        self.anomaly_rate = tabled("anomaly", self.stated_anomaly_rate)
        self.orbit = number("radius of the orbit") / number("radius of the epicycle")
        self.poles = np.deg2rad(number("mean distance of the poles") / 3600)
        self.circle = np.deg2rad(number("radius of the circle of the pole") / 3600)
        self.equinox0 = number("anomaly of the equinox at the epoch of Christ") / 3600
        period = number("period of the anomaly of the equinox") * JULIAN_YEAR
        self.equinox_rate = 360 / period

    def mean(self, days):
        """Mean longitude from the mean equinox, and anomaly from the apogee, in degrees."""
        return (
            (self.longitude0 + self.longitude_rate * days) % 360,
            (self.anomaly0 + self.anomaly_rate * days) % 360,
        )

    def center(self, anomaly):
        """Degrees to add to the mean longitude: the equation of an epicycle of one part."""
        angle = np.deg2rad(anomaly)
        return float(-np.rad2deg(np.arctan2(np.sin(angle), self.orbit + np.cos(angle))))

    def equinox(self, days):
        """Degrees to add for the inequality of the equinox, from his spherical triangle.

        The pole of the ecliptic stands on a small circle about its mean place,
        at the anomaly of the equinox from the point farthest from the pole of
        the equator. The angle at the pole of the equator is the equation.
        """
        angle = np.deg2rad(self.equinox0 + self.equinox_rate * days)
        across = np.sin(self.circle) * np.sin(angle)
        along = np.sin(self.poles) * np.cos(self.circle)
        along += np.cos(self.poles) * np.sin(self.circle) * np.cos(angle)
        return float(-np.rad2deg(np.arctan2(across, along)))

    def longitude(self, days):
        """Longitude of the Sun from the true equinox, in degrees."""
        mean, anomaly = self.mean(days)
        return float((mean + self.center(anomaly) + self.equinox(days)) % 360)

    def apogee(self, days):
        """Longitude of the apogee from the true equinox, in degrees."""
        mean, anomaly = self.mean(days)
        return float((mean - anomaly + self.equinox(days)) % 360)

    def arrival(self, target, start):
        """Days from the epoch at which the Sun reaches a longitude, near a starting time."""
        days = start
        for _ in range(8):
            days -= mm.wrapped(self.longitude(days) - target) / self.longitude_rate
        return days


def longitude_of(declination, place, obliquity):
    """Longitude in degrees of a Sun at a declination, in the quarter that a place names."""
    ratio = np.sin(np.deg2rad(declination)) / np.sin(np.deg2rad(obliquity))
    found = float(np.rad2deg(np.arcsin(ratio)))
    if place in ("autumnal equinox", "middle of Leo"):
        return 180 - found
    return found % 360


def reduced(altitude, place, pole=None):
    """Declination and longitude that his reduction gives for an observed altitude, in degrees.

    He adds Tycho's parallax, takes away Tycho's refraction of the Sun, takes
    away the altitude of the equator, and enters the declination with the
    obliquity he states.
    """
    _, tycho = st.inputs()
    pole = value("pole altitude in the reduction") / 3600 if pole is None else pole
    corrections = Corrections(
        printed("Sun"), st.number(tycho["horizontal parallax of the Sun"]), pole
    )
    declination = float(corrections.declination(altitude))
    tilt = value("obliquity in the reduction") / 3600
    return declination, longitude_of(declination, place, tilt)


def repeated(row, altitude, quarter, pole):
    """Arcseconds by which his reduction of a row's altitude passes the row's printed place.

    Nothing is returned when the row holds no place, or when the altitude is
    lower than the equator's in a table of places north of it.
    """
    observed = held(row["observed_arcsec"])
    if observed is None:
        return None
    declination, longitude = reduced(altitude, quarter, pole)
    if declination < 0 and quarter not in EQUINOCTIAL:
        return None
    return -gap(observed, longitude)


def sighted(latitude, declination):
    """Altitude in degrees at which a Sun of a declination is seen at noon in modern air."""
    modern = Corrections(air(), MODERN_SOLAR_PARALLAX, latitude)
    return float(seen(90 - latitude + declination, modern))


def apogee_by_rule(theory, elapsed):
    """Degrees of the apogee from the true equinox that he deduces for a year of the world.

    He supposes the apogee at the start of Aries at the Creation and prints its
    place from the true equinox for Tycho's year. The apogee moves uniformly
    from the mean equinox between the two, and the equation of the equinox of
    each year is added.
    """
    anchor = items()["apogee reduced: Tycho Brahe the Dane"]
    years = int(anchor["years_of_the_world"])
    start = day_count(date(years - CREATION, 1, 1))
    mean = st.number(anchor) / 3600 - theory.equinox(start)
    return mean * elapsed / years + theory.equinox(start + (elapsed - years) * JULIAN_YEAR)


def in_sign(longitude):
    """Arcseconds of a longitude within its sign."""
    return longitude % 30 * 3600


def gap(arcsec, longitude):
    """Arcseconds by which a place printed within its sign stands ahead of a longitude."""
    return float((arcsec - in_sign(longitude) + 54000) % 108000 - 54000)


def held(text):
    return float(Fraction(text)) if text else None


def printed_against_columns(row):
    """The table's place less the observed one, the printed difference, and how they compare."""
    observed, table = held(row["observed_arcsec"]), held(row["table_arcsec"])
    size, mark = held(row["difference_arcsec"]), row["difference_sign"]
    columns = None if observed is None or table is None else gap(table, observed / 3600)
    stated = None if size is None or not mark else (size if mark == "+" else -size)
    if columns is None or stated is None:
        return columns, stated if stated is not None else size, "no value"
    if abs(columns - stated) <= SAME:
        return columns, stated, "agrees"
    return columns, stated, "sign" if abs(columns + stated) <= SAME else "size"


def modern_orbit(year):
    """Longitude of the Sun's apogee from the equinox of date, and the orbit's eccentricity.

    The polynomials are those of Meeus, Astronomical Algorithms (1998), chapter 25
    and table 31.A.
    """
    centuries = (year - 2000) / 100
    apogee = 102.93735 + 1.71946 * centuries + 0.00046 * centuries**2
    return apogee, 0.016708634 - 0.000042037 * centuries - 0.0000001267 * centuries**2


def greatest_equation(eccentricity):
    """Greatest equation of center of an ellipse, in degrees."""
    anomaly = np.linspace(0, np.pi, 20001)
    center = (2 * eccentricity - eccentricity**3 / 4) * np.sin(anomaly)
    center += 1.25 * eccentricity**2 * np.sin(2 * anomaly)
    center += 13 / 12 * eccentricity**3 * np.sin(3 * anomaly)
    return float(np.rad2deg(center.max()))


def copenhagen():
    """His altitude of 1610 as a row, with the instant of its noon."""
    printed_items = items()
    day = date.fromisoformat(printed_items["altitude at Copenhagen"]["julian_date"])
    row = {
        "place": "Copenhagen",
        "row": "",
        "julian_date": day.isoformat(),
        "altitude_expression": printed_items["altitude at Copenhagen"]["expression"],
        "altitude_arcsec": printed_items["altitude at Copenhagen"]["value_exact"],
        "observed_arcsec": printed_items["observed place at Copenhagen"]["value_exact"],
        "table_arcsec": printed_items["place from Tycho's tables at Copenhagen"]["value_exact"],
        "difference_arcsec": "",
        "difference_sign": "",
    }
    return row, noon(day) - (COPENHAGEN[1] - mm.SITE_EAST_LONGITUDE) / 360


def dated():
    """Each row with its date, the UT of its noon, and where it was taken."""
    found = []
    for row in read("longomontanus-sun-altitudes.csv"):
        day = date.fromisoformat(row["julian_date"])
        found.append((row, day, noon(day), st.SITE_LATITUDE, None, row["place"]))
    row, instant = copenhagen()
    day = date.fromisoformat(row["julian_date"])
    pole = value("pole altitude at Copenhagen") / 3600
    found.append((row, day, instant, COPENHAGEN[0], pole, "autumnal equinox"))
    return found


def instants():
    """Every UT Julian date the study needs from its own cache."""
    return sorted(f"{instant:.6f}" for _, _, instant, _, _, _ in dated())


def load_ephemeris():
    """Longitude and declination of the Sun in degrees for each cached instant."""
    return {
        row["jd_ut"]: (float(row["longitude_degrees"]), float(row["declination_degrees"]))
        for row in read("longomontanus-sun-ephemeris.csv")
    }


def show(number, places=1):
    return "" if number is None else f"{number:.{places}f}"


def compare(theory, ephemeris):
    """One line for each altitude: the print, DE441, his reduction, and the three places."""
    lines = []
    for row, day, instant, latitude, pole, quarter in dated():
        sun, declination = ephemeris[f"{instant:.6f}"]
        altitude = held(row["altitude_arcsec"]) / 3600
        lifted = (altitude - sighted(latitude, declination)) * 3600
        observed, table = held(row["observed_arcsec"]), held(row["table_arcsec"])
        his = theory.longitude(day_count(day))
        columns, stated, verdict = printed_against_columns(row)
        lines.append(
            {
                "place": row["place"],
                "row": row["row"],
                "julian_date": row["julian_date"],
                "altitude": row["altitude_expression"],
                "jd_ut": f"{instant:.6f}",
                "de441_longitude_degrees": f"{sun:.5f}",
                "altitude_minus_de441_arcsec": f"{lifted:.0f}",
                "altitude_set_aside": "yes" if abs(lifted) > FAR else "",
                "reduced_again_minus_printed_arcsec": show(
                    repeated(row, altitude, quarter, pole), 0
                ),
                "observed_minus_de441_arcmin": show(
                    None if observed is None else gap(observed, sun) / 60, 2
                ),
                "tycho_table_minus_de441_arcmin": show(
                    None if table is None else gap(table, sun) / 60, 2
                ),
                "longomontanus_minus_de441_arcmin": f"{mm.wrapped(his - sun) * 60:.2f}",
                "tycho_table_minus_observed_arcsec": show(columns, 0),
                "longomontanus_minus_observed_arcsec": show(
                    None if observed is None else -gap(observed, his), 0
                ),
                "printed_difference_arcsec": show(stated, 0),
                "printed_difference_check": verdict if row["place"] != "Copenhagen" else "",
            }
        )
    return lines


def numbers(lines, field):
    return np.array([float(line[field]) for line in lines if line[field] != ""])


def mean_of(lines, field, places=2):
    found = numbers(lines, field)
    return f"{found.mean():.{places}f}" if len(found) else ""


def rms_of(lines, field):
    found = numbers(lines, field)
    return f"{np.sqrt(np.mean(found**2)):.0f}" if len(found) else ""


def scatter_of(lines, field):
    found = numbers(lines, field)
    return f"{found.std(ddof=1):.0f}" if len(found) > 1 else ""


def error_of(lines, field):
    found = numbers(lines, field)
    return f"{found.std(ddof=1) / np.sqrt(len(found)):.0f}" if len(found) > 1 else ""


def by_place(lines):
    """Means for each place at Uraniborg and for all of them, over the rows not set aside."""
    uraniborg = [line for line in lines if line["place"] != "Copenhagen"]
    groups = [
        (name, [line for line in uraniborg if line["place"] == name])
        for name in dict.fromkeys(line["place"] for line in uraniborg)
    ]
    groups.append(("all", uraniborg))
    rows = []
    for name, found in groups:
        kept = [line for line in found if not line["altitude_set_aside"]]
        tycho, his = "tycho_table_minus_observed_arcsec", "longomontanus_minus_observed_arcsec"
        rows.append(
            {
                "place": name,
                "rows": len(found),
                "kept": len(kept),
                "altitude_minus_de441_arcsec": mean_of(kept, "altitude_minus_de441_arcsec", 0),
                "altitude_scatter_arcsec": scatter_of(kept, "altitude_minus_de441_arcsec"),
                "observed_minus_de441_arcmin": mean_of(kept, "observed_minus_de441_arcmin"),
                "tycho_table_minus_de441_arcmin": mean_of(kept, "tycho_table_minus_de441_arcmin"),
                "longomontanus_minus_de441_arcmin": mean_of(
                    kept, "longomontanus_minus_de441_arcmin"
                ),
                "tycho_table_minus_observed_arcsec": mean_of(kept, tycho, 0),
                "tycho_table_standard_error_arcsec": error_of(kept, tycho),
                "tycho_table_rms_arcsec": rms_of(kept, tycho),
                "longomontanus_minus_observed_arcsec": mean_of(kept, his, 0),
                "longomontanus_standard_error_arcsec": error_of(kept, his),
                "longomontanus_rms_arcsec": rms_of(kept, his),
            }
        )
    return rows


def example(theory):
    """His first worked example beside the same steps run from the selected elements."""
    days = day_count(date(1596, 3, 11))
    mean, anomaly = theory.mean(days)
    center = theory.center(anomaly)
    equinox = theory.equinox(days)
    steps = (
        ("mean longitude", mean),
        ("anomaly", anomaly),
        ("equation of the Sun", center),
        ("place from the mean equinox", (mean + center) % 360),
        ("equation of the equinox", equinox),
        ("place from the true equinox", theory.longitude(days)),
    )
    rows = []
    for name, found in steps:
        row = items()["example: " + name]
        stated = st.number(row)
        rows.append(
            {
                "quantity": name,
                "printed": row["expression"],
                "printed_arcsec": f"{stated:.0f}",
                "recomputed_arcsec": f"{found * 3600:.1f}",
                "difference_arcsec": f"{found * 3600 - stated:.1f}",
            }
        )
    return rows


def arrival_ut(theory, target, near):
    """UT Julian date at which his Sun reaches a longitude, near a given instant."""
    instant = near
    for _ in range(8):
        instant -= (
            mm.wrapped(theory.longitude(table_time(instant)) - target) / theory.longitude_rate
        )
    return float(instant)


def equinoxes(theory):
    """Tycho's printed equinoxes and Longomontanus's, each from the DE441 one, with the instants."""
    printed_rows, _ = st.inputs()
    ephemeris = st.load_ephemeris()
    rows, found = [], {}
    for row in printed_rows:
        target = st.TARGETS[row["item"]]
        year = int(row["julian_date"][:4])
        modern = st.crossing(ephemeris, year, target)
        tycho = st.printed_instant(row)
        his = arrival_ut(theory, target, modern)
        found[(row["item"], year)] = (modern, tycho, his)
        rows.append(
            {
                "item": row["item"],
                "julian_date": row["julian_date"],
                "tycho_minus_de441_hours": f"{(tycho - modern) * 24:.2f}",
                "longomontanus_minus_de441_hours": f"{(his - modern) * 24:.2f}",
                "longomontanus_minus_tycho_hours": f"{(his - tycho) * 24:.2f}",
            }
        )
    return rows, found


def lengths(found):
    """Mean summer half-year and mean year in days: DE441, Tycho's print, and Longomontanus."""
    years = sorted({year for _, year in found})
    halves = np.array(
        [
            np.array(found[("autumnal equinox", year)]) - np.array(found[("vernal equinox", year)])
            for year in years
        ]
    ).mean(axis=0)
    span = np.array(found[("vernal equinox", years[-1])])
    span = (span - np.array(found[("vernal equinox", years[0])])) / (years[-1] - years[0])
    return halves, span


def clock(days):
    """A length in days as days, hours, and minutes."""
    minutes = round(days * 1440)
    return f"{minutes // 1440}d {minutes % 1440 // 60}h {minutes % 60}m"


def elements(theory, found):
    """His elements beside Tycho's and the modern ones, for the start of 1588."""
    _, tycho = st.inputs()
    days = day_count(date(1588, 1, 1))
    apogee, eccentricity = modern_orbit(1588.0)
    his = 1 / theory.orbit
    printed_ratio = value("eccentricity") / value("radius for the eccentricity")
    reported = value("Tycho's eccentricity as reported") / 100000
    reported_equation = value("Tycho's greatest equation as reported") / 60
    reported_apogee = 90 + value("Tycho's apogee in Cancer as reported") / 3600
    tycho_year = next(r for r in read("precession-inputs.csv") if r["item"] == "tropical")
    year = 360 / theory.longitude_rate
    motion = (theory.longitude_rate - theory.anomaly_rate) * JULIAN_YEAR * 3600
    stated = (theory.stated_longitude_rate - theory.stated_anomaly_rate) * JULIAN_YEAR * 3600
    world = 1588 + CREATION
    ruled = (apogee_by_rule(theory, world) - theory.equinox(days)) * 3600 / world
    later, _ = modern_orbit(1589.0)
    _, span = lengths(found)
    return [
        {
            "element": "eccentricity",
            "longomontanus": f"{his:.6f}",
            "tycho": f"{st.number(tycho['adopted eccentricity']) / 100000:.5f}",
            "modern": f"{2 * eccentricity:.5f}",
            "unit": "radius of the orbit; twice the eccentricity of the ellipse",
        },
        {
            "element": "eccentricity as printed in the commentary",
            "longomontanus": f"{printed_ratio:.6f}",
            "tycho": f"{reported:.5f}",
            "modern": "",
            "unit": "radius of the orbit",
        },
        {
            "element": "greatest equation",
            "longomontanus": f"{np.rad2deg(np.arcsin(his)) * 60:.2f}",
            "tycho": f"{reported_equation:.2f}",
            "modern": f"{greatest_equation(eccentricity) * 60:.2f}",
            "unit": "arcminute",
        },
        {
            "element": "apogee from the true equinox",
            "longomontanus": f"{theory.apogee(days):.3f}",
            "tycho": f"{st.number(tycho['apogee from 15 Taurus']):.3f}",
            "modern": f"{apogee:.3f}",
            "unit": "degree",
        },
        {
            "element": "Tycho's apogee as Longomontanus reports it",
            "longomontanus": "",
            "tycho": f"{reported_apogee:.3f}",
            "modern": "",
            "unit": "degree",
        },
        {
            "element": "yearly motion of the apogee, from his table of mean motions",
            "longomontanus": f"{motion:.2f}",
            "tycho": "",
            "modern": f"{(later - apogee) * 3600:.2f}",
            "unit": "arcsecond in a Julian year",
        },
        {
            "element": "yearly motion of the apogee, from the motions he states for a common year",
            "longomontanus": f"{stated:.2f}",
            "tycho": "",
            "modern": "",
            "unit": "arcsecond in a Julian year",
        },
        {
            "element": "yearly motion of the apogee, from his table of apogees",
            "longomontanus": f"{ruled:.2f}",
            "tycho": "",
            "modern": "",
            "unit": "arcsecond in a Julian year",
        },
        {
            "element": "mean year",
            "longomontanus": f"{year:.6f}",
            "tycho": f"{st.number(tycho_year) / 86400:.6f}",
            "modern": f"{365.2421897 - 0.00000615 * (1588 - 2000) / 100:.6f}",
            "unit": "day",
        },
        {
            "element": "tropical year at minute precision (Tycho, p. 12)",
            "longomontanus": "",
            "tycho": str(int(st.number(tycho["tropical year"]) / 60)),
            "modern": "",
            "unit": "minute of time",
        },
        {
            "element": "year between the vernal equinoxes of 1584 and 1588",
            "longomontanus": f"{span[2]:.5f}",
            "tycho": f"{span[1]:.5f}",
            "modern": f"{span[0]:.5f}",
            "unit": "day",
        },
    ]


def leading(author):
    """The first name of a row's heading that is not an initial."""
    return next(word for word in author.split() if not word.endswith("."))


def authors(theory):
    """His two tables by author beside his own rule and the modern values of each year.

    The table of greatest equations gives no years. Each of its rows takes the
    year of the row of the apogee table that opens with the same name.
    """
    printed_items = items()
    years = {}
    rows = []
    for name, row in printed_items.items():
        if not name.startswith("apogee "):
            continue
        kind, who = name.removeprefix("apogee ").split(": ")
        elapsed = int(row["years_of_the_world"])
        years[leading(who)] = elapsed
        year = elapsed - CREATION
        modern, _ = modern_orbit(float(year))
        stated = st.number(row) / 3600
        rows.append(
            {
                "table": f"apogee, {kind}",
                "author": who,
                "years_of_the_world": elapsed,
                "year": year,
                "printed": f"{stated:.3f}",
                "by_his_rule": f"{apogee_by_rule(theory, elapsed):.3f}",
                "modern": f"{modern:.3f}",
                "printed_minus_modern_arcmin": f"{(stated - modern) * 60:.0f}",
            }
        )
    for name, row in printed_items.items():
        if not name.startswith("greatest equation: "):
            continue
        who = name.removeprefix("greatest equation: ")
        elapsed = years[leading(who)]
        year = elapsed - CREATION
        _, eccentricity = modern_orbit(float(year))
        stated, modern = st.number(row) / 60, greatest_equation(eccentricity) * 60
        rows.append(
            {
                "table": "greatest equation",
                "author": who,
                "years_of_the_world": elapsed,
                "year": year,
                "printed": f"{stated:.2f}",
                "by_his_rule": f"{np.rad2deg(np.arcsin(1 / theory.orbit)) * 60:.2f}",
                "modern": f"{modern:.2f}",
                "printed_minus_modern_arcmin": f"{stated - modern:.1f}",
            }
        )
    return sorted(rows, key=lambda row: (row["table"], row["years_of_the_world"]))


def through_the_year(theory):
    """His Sun and Tycho's eccentric against DE441 through 1588."""
    printed_rows, tycho = st.inputs()
    ephemeris = st.load_ephemeris()
    model = st.Model(tycho, printed_rows)
    rows = []
    for day in st.year_days():
        sun = ephemeris[f"{day:.6f}"]
        rows.append(
            {
                "jd_ut": f"{day:.6f}",
                "de441_longitude_degrees": f"{sun:.5f}",
                "tycho_minus_de441_arcmin": f"{mm.wrapped(model.longitude(day) - sun) * 60:.1f}",
                "longomontanus_minus_de441_arcmin": (
                    f"{mm.wrapped(theory.longitude(table_time(day)) - sun) * 60:.1f}"
                ),
            }
        )
    return rows


def summary(theory, lines, found, year_rows, ephemeris):
    """The numbers the page states that no other table holds."""
    uraniborg = [line for line in lines if line["place"] != "Copenhagen"]
    kept = [line for line in uraniborg if not line["altitude_set_aside"]]
    (city,) = (line for line in lines if line["place"] == "Copenhagen")
    checks = [line["printed_difference_check"] for line in uraniborg]
    halves, _ = lengths(found)
    again = numbers(kept, "reduced_again_minus_printed_arcsec")
    track = np.array([float(row["longomontanus_minus_de441_arcmin"]) for row in year_rows])
    tycho = np.array([float(row["tycho_minus_de441_arcmin"]) for row in year_rows])
    start = day_count(date(1588, 1, 1))
    growth = (theory.equinox(start + JULIAN_YEAR) - theory.equinox(start)) * 3600
    day = date(1596, 3, 11)
    sun, _ = ephemeris[f"{noon(day):.6f}"]
    short = (theory.stated_anomaly_rate - theory.anomaly_rate) * day_count(day) * 3600
    row, _, instant, _, pole, _ = dated()[-1]
    _, declination = ephemeris[f"{instant:.6f}"]
    at_his_pole = (held(row["altitude_arcsec"]) / 3600 - sighted(pole, declination)) * 3600
    rows = [
        ("rows set aside", len(uraniborg) - len(kept), "row"),
        ("his reduction repeated, rows", len(again), "row"),
        (
            f"his reduction repeated, rows within {NEAR} arcseconds of the print",
            int((np.abs(again) <= NEAR).sum()),
            "row",
        ),
        ("his reduction repeated, mean less the print", f"{again.mean():.0f}", "arcsecond"),
        ("his reduction repeated, largest difference", f"{np.abs(again).max():.0f}", "arcsecond"),
        ("equation of the equinox, change in a year at 1588", f"{growth:.1f}", "arcsecond"),
        (
            "anomaly of the worked example from the motion stated for a common year, "
            "less the table's",
            f"{short:.0f}",
            "arcsecond",
        ),
        *(
            (
                f"March 11, 1596: {name} less DE441",
                f"{gap(value('example: ' + key), sun) / 60:.2f}",
                "arcminute",
            )
            for name, key in (
                ("observed place of the worked example", "observed place"),
                ("place from Tycho's tables", "place from Tycho's tables"),
                ("place he computes", "place from the true equinox"),
            )
        ),
        (
            "Copenhagen: altitude less DE441 at the modern latitude",
            city["altitude_minus_de441_arcsec"],
            "arcsecond",
        ),
        ("Copenhagen: altitude less DE441 at his pole altitude", f"{at_his_pole:.0f}", "arcsecond"),
        *(
            (f"printed difference: {kind}", checks.count(kind), "row")
            for kind in ("agrees", "sign", "size", "no value")
        ),
        ("summer half-year, DE441", clock(halves[0]), ""),
        ("summer half-year, Tycho", clock(halves[1]), ""),
        ("summer half-year, Longomontanus", clock(halves[2]), ""),
        ("through 1588, Longomontanus less DE441, least", f"{track.min():.1f}", "arcminute"),
        ("through 1588, Longomontanus less DE441, greatest", f"{track.max():.1f}", "arcminute"),
        (
            "through 1588, Longomontanus less DE441, root mean square",
            f"{np.sqrt(np.mean(track**2)):.1f}",
            "arcminute",
        ),
        ("through 1588, Tycho less DE441, least", f"{tycho.min():.1f}", "arcminute"),
        ("through 1588, Tycho less DE441, greatest", f"{tycho.max():.1f}", "arcminute"),
        (
            "through 1588, Tycho less DE441, root mean square",
            f"{np.sqrt(np.mean(tycho**2)):.1f}",
            "arcminute",
        ),
    ]
    return [dict(zip(SUMMARY_FIELDS, row, strict=True)) for row in rows]


def study():
    """Rows of the eight output tables."""
    theory = Theory(items())
    ephemeris = load_ephemeris()
    lines = compare(theory, ephemeris)
    equinox_rows, found = equinoxes(theory)
    year_rows = through_the_year(theory)
    return {
        "rows": (ROW_FIELDS, lines),
        "places": (PLACE_FIELDS, by_place(lines)),
        "example": (EXAMPLE_FIELDS, example(theory)),
        "equinoxes": (EQUINOX_FIELDS, equinox_rows),
        "elements": (ELEMENT_FIELDS, elements(theory, found)),
        "authors": (AUTHOR_FIELDS, authors(theory)),
        "year": (YEAR_FIELDS, year_rows),
        "summary": (SUMMARY_FIELDS, summary(theory, lines, found, year_rows, ephemeris)),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"longomontanus-sun-{name}.csv", fields, rows)
    return tables


def folded(longitude):
    """A longitude for the figure, with the days just before the equinox set beside it."""
    return longitude - 360 if longitude > 350 else longitude


def plot(plt, output, tables):
    """Both theories against DE441 through the year, with the places of the 36 days."""
    fig, ax = plt.subplots(figsize=(9.5, 5.0), layout="constrained")
    year = tables["year"][1]
    longitude = np.array([folded(float(row["de441_longitude_degrees"])) for row in year])
    order = np.argsort(longitude)
    for field, color, label in (
        ("tycho_minus_de441_arcmin", "#00699a", "Eccentric with Tycho's elements"),
        ("longomontanus_minus_de441_arcmin", "#c8553d", "Longomontanus's theory"),
    ):
        ax.plot(
            longitude[order],
            np.array([float(row[field]) for row in year])[order],
            color=color,
            lw=2,
            label=label,
        )
    lines = [
        line
        for line in tables["rows"][1]
        if line["place"] != "Copenhagen" and not line["altitude_set_aside"]
    ]
    for field, style, label in (
        (
            "tycho_table_minus_de441_arcmin",
            {"facecolor": "none", "edgecolor": "#00699a", "linewidth": 1.4, "s": 44},
            "Place from Tycho's tables, as Longomontanus prints it",
        ),
        (
            "observed_minus_de441_arcmin",
            {"color": "#996019", "edgecolor": "white", "linewidth": 0.6, "s": 34},
            "Place reduced from the noon altitude",
        ),
    ):
        kept = [line for line in lines if line[field] != ""]
        ax.scatter(
            [folded(float(line["de441_longitude_degrees"])) for line in kept],
            [float(line[field]) for line in kept],
            zorder=3,
            label=label,
            **style,
        )
    ax.axhline(0, color="#89939f", lw=0.8)
    ax.set_xticks(range(0, 316, 45))
    ax.set_xlim(-8, 352)
    ax.set(
        xlabel="Longitude of the Sun (degrees)",
        ylabel="Place − DE441 (arcminutes)",
        title="Longomontanus's Sun and Tycho's against DE441",
    )
    ax.legend(frameon=False, loc="upper center", fontsize=9.5)
    ax.grid(axis="y", alpha=0.18)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "longomontanus-sun.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    for name in ("places", "example", "summary"):
        for row in tables[name][1]:
            print(name, *row.values(), sep=" | ")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
