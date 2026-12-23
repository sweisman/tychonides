"""Run Longomontanus's theory of Mars from its own epochs and measure it from Tycho's logs.

The elements and the three worked examples come from
longomontanus-mars-inputs.csv and the dated longitudes of Mars from
longomontanus-mars-observations.csv, which longomontanus_mars_select.py builds
from the catalog. His theory of the Sun comes from longomontanus-sun-inputs.csv
and his table of oppositions from mars-oppositions.csv. The DE441 positions of
Mars come from longomontanus-mars-ephemeris.csv, which
longomontanus_mars_ephemeris.py caches from JPL Horizons, and from
mars-ephemeris.csv.

    python examples/longomontanus_mars.py --output docs/figures

The theory, as its worked example of 1587 runs it:

1. The mean longitude, the apogee, and the northern node move uniformly from
   their places at the epoch of Christ, counted from the mean equinox. The
   anomaly is the mean longitude less the apogee.
2. Two epicycles give the first inequality and the distance of Mars from the
   center of its orb, which is the Sun.
3. The semidiameter of the annual orb is a least value, plus a part that
   follows the Sun's distance from its perigee, plus eleven tenths of a like
   part that follows Mars's distance from its perigee. Both use the equated
   anomalies. He derives 630,275 for the least value and directs that 631,000
   be used. Both are run.
4. The Sun stands at its true place by his solar theory. Mars is seen from
   the Earth along the sum of the two sides, and the inequality of the
   equinox is added last.
5. The latitude follows from an orb inclined to the ecliptic through the Sun,
   by the triangles he prescribes for Mars.

The printed hour of a row is used as it stands, as the example does. The rows
fall in four sets fixed before any difference was computed: within 60 days of
an opposition of his table, elsewhere from 1580 to 1597, before 1580, and the
years 1599 and 1600, for which the catalog records no calendar.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
import functools
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import longomontanus_sun as ls
import mars_model as mm
import numpy as np
import solar_theory as st
from solstice_altitudes import write_csv

HERE = Path(__file__).parent
YEARS = 1000  # Julian years of the motions he states for the longitude, the apogee, and the node.
PROPORTION = 11 / 10  # Mars's part of the annual orb's inequality to the Sun's, "as 11 to 10".
LEAST = ("as directed", "as derived")
SETS = ("near an opposition", "away from opposition", "before 1580", "1599 and 1600")
MIDDLE = "1580 to 1597"
USES = ("with a printed hour", "with a printed hour, within 30′ of DE441", "every row")
FLAG_ARCMIN = 30  # Rows this far from DE441 are counted, and left out of one line of the summary.
GRID_STEP = 10  # Days between the instants at which the theory is set beside DE441.
BAND = 30  # Degrees of elongation from the Sun in each band of the table by elongation.
GRID = (date(1580, 1, 1), date(1601, 1, 1))
EXAMPLE_TIMES = {  # Date and hours after noon that the page gives for each worked example.
    "1594": (date(1594, 1, 3), 7.0),  # "January, day 3, hour 7 in the evening"
    "1613": (date(1613, 3, 24), 16.0),  # "on 25 March, at 4 a.m."
}
J2000 = 2451545.0
MODERN = {  # Meeus, Astronomical Algorithms (1998), Table 31.A: mean equinox of date.
    "longitude_rate": 19141.6964471,  # Degrees in a Julian century.
    "axis": 1.523679342,
    "eccentricity": (0.09340065, 0.000090484),
    "inclination": (1.849726, -0.0006011),
    "node": (49.558093, 0.7720959),
    "perihelion": (336.060234, 1.8410449),
    "earth_eccentricity": (0.016708634, -0.000042037),
}
ROW_FIELDS = [
    "set",
    "opposition",
    "julian_date",
    "daypart",
    "source_id",
    "printed_page",
    "longitude_id",
    "role",
    "longitude_expression",
    "date_weight",
    "epoch_expression",
    "time_basis",
    "jd_ut",
    "elongation_degrees",
    "de441_minus_log_arcmin",
    "theory_minus_log_arcmin",
    "theory_as_derived_minus_log_arcmin",
    "theory_minus_de441_arcmin",
    "log_latitude_arcmin",
    "de441_latitude_minus_log_arcmin",
    "theory_latitude_minus_log_arcmin",
]
MEASURES = ("theory", "theory_as_derived", "de441")
SUMMARY_FIELDS = (
    ["set", "rows_used", "rows", "dates", "rows_far_from_de441"]
    + [
        f"{measure}_minus_log_{kind}_arcmin"
        for measure in MEASURES
        for kind in ("mean", "rms", "median_absolute")
    ]
    + ["theory_minus_de441_mean_arcmin", "theory_minus_de441_rms_arcmin", "latitudes"]
    + [
        f"{measure}_latitude_minus_log_{kind}_arcmin"
        for measure in ("theory", "de441")
        for kind in ("mean", "rms", "median_absolute")
    ]
)
BAND_FIELDS = [
    "elongation_from_degrees",
    "elongation_to_degrees",
    "instants",
    "theory_minus_de441_mean_arcmin",
    "theory_minus_de441_rms_arcmin",
    "theory_minus_de441_largest_arcmin",
    "theory_as_derived_minus_de441_mean_arcmin",
    "theory_as_derived_minus_de441_rms_arcmin",
    "share_within_5_arcmin",
    "share_within_10_arcmin",
    "share_beyond_20_arcmin",
    "log_rows",
    "theory_minus_log_mean_arcmin",
    "theory_minus_log_rms_arcmin",
    "de441_minus_log_mean_arcmin",
    "de441_minus_log_rms_arcmin",
]
EXAMPLE_FIELDS = [
    "example",
    "quantity",
    "printed",
    "printed_value",
    "recomputed",
    "difference",
    "unit",
]
OPPOSITION_FIELDS = [
    "opposition",
    "julian_date",
    "hours_after_noon",
    "observed_longitude_degrees",
    "printed_computed_degrees",
    "printed_computed_minus_observed_arcmin",
    "eccentric_from_epochs_minus_printed_arcmin",
    "eccentric_from_epochs_minus_observed_arcmin",
    "anomaly_printed_minus_epochs_arcmin",
    "mean_longitude_printed_minus_epochs_arcmin",
    "sun_minus_opposite_arcmin",
    "theory_minus_observed_arcmin",
    "de441_minus_observed_arcmin",
]
CYCLE_FIELDS = [
    "jd_ut",
    "julian_date",
    "elongation_degrees",
    "theory_minus_de441_arcmin",
    "theory_as_derived_minus_de441_arcmin",
    "theory_latitude_minus_de441_arcmin",
]
ELEMENT_FIELDS = ["element", "longomontanus", "modern", "unit"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


@functools.cache
def items():
    """Every printed element and example value of his Mars by name."""
    return {row["item"]: row for row in read("longomontanus-mars-inputs.csv")}


def value(name):
    return st.number(items()[name])


def parts_of(name):
    """A printed count of parts. The catalog holds three of them in the unit of an angle."""
    row = items()[name]
    return st.number(row) / (3600 if row["unit"] == "arcsecond" else 1)


def within(degrees):
    """A difference of two places compared within the sign, in degrees."""
    return (degrees + 15) % 30 - 15


def band(elongation):
    """The 30-degree band of elongation from the Sun that holds an angle from -180 to 180."""
    low = min(int((elongation + 180) // BAND) * BAND - 180, 180 - BAND)
    return low, low + BAND


@functools.cache
def sun():
    """His theory of the Sun, which places the center of Mars's orb."""
    return ls.Theory(ls.items())


def table_days(jd_ut):
    """Days from his epoch to a UT Julian date, in the hours counted at Uraniborg."""
    return float(jd_ut + mm.SITE_EAST_LONGITUDE / 360 - ls.EPOCH)


def seen(sun_place, semidiameter, eccentric, distance):
    """Longitude and distance of Mars from the Earth: the side to the Sun plus the side to Mars."""
    sight = semidiameter * np.exp(1j * np.deg2rad(sun_place))
    sight += distance * np.exp(1j * np.deg2rad(eccentric))
    return float(np.angle(sight, deg=True) % 360), float(abs(sight))


class Theory:
    """Longomontanus's Mars: uniform motions from an epoch, two epicycles, and a changing annual orb."""

    def __init__(self, printed, solar, least="as directed"):
        def number(name):
            return st.number(printed[name])

        span = YEARS * ls.JULIAN_YEAR
        stated = number("motion in longitude in a common year") / 3600 / ls.COMMON_YEAR
        self.sun = solar
        self.large = number("radius of the first epicycle") / 1e5
        self.small = number("radius of the second epicycle") / 1e5
        self.least = number(f"least semidiameter of the annual orb, {least}") / 1e6
        self.half = number("greatest inequality of the annual orb from the Sun") / 2
        self.longitude0 = number("mean longitude at the epoch of Christ") / 3600
        self.apogee0 = number("apogee at the epoch of Christ") / 3600
        self.node0 = number("northern node at the epoch of Christ") / 3600
        self.longitude_rate = ls.tabled_rate(
            number(f"motion in longitude in {YEARS} Julian years") / 3600, YEARS, stated
        )
        self.apogee_rate = number(f"motion of the apogee in {YEARS} Julian years") / 3600 / span
        self.node_rate = (
            number(f"motion of the northern node in {YEARS} Julian years") / 3600 / span
        )
        self.tilt = np.deg2rad(number("inclination") / 3600)

    def apogee(self, days):
        """Longitude of the apogee from the mean equinox, in degrees."""
        return (self.apogee0 + self.apogee_rate * days) % 360

    def node(self, days):
        """Longitude of the northern node from the mean equinox, in degrees."""
        return (self.node0 + self.node_rate * days) % 360

    def mean(self, days):
        """Mean longitude from the mean equinox, and anomaly from the apogee, in degrees."""
        longitude = (self.longitude0 + self.longitude_rate * days) % 360
        return longitude, (longitude - self.apogee(days)) % 360

    def first(self, anomaly):
        """Degrees to add to the mean longitude, and the distance from the center of the orb.

        The center of the second epicycle stands on the first at the anomaly
        from its apogee, and the planet turns on the second at twice that rate.
        """
        turn = np.deg2rad(anomaly)
        place = np.exp(1j * turn) + self.large - self.small * np.exp(2j * turn)
        return float(mm.wrapped(np.angle(place, deg=True) - anomaly)), float(abs(place))

    def analogy(self, anomaly):
        """His table of the annual orb: the parts added at a distance in degrees from an apogee."""
        return float(self.half * (1 + np.cos(np.deg2rad(anomaly))))

    def semidiameter(self, solar_anomaly, mars_anomaly):
        """Semidiameter of the annual orb, with the radius of Mars's orb as one."""
        added = self.analogy(solar_anomaly) + PROPORTION * self.analogy(mars_anomaly)
        return self.least + added / 1e6

    def latitude(self, distance, argument, seen_distance):
        """Degrees of latitude seen from the Earth, for a distance in degrees from the node."""
        lift = np.arcsin(np.sin(self.tilt) * np.sin(np.deg2rad(argument)))
        return float(np.rad2deg(np.arctan2(distance * np.sin(lift), seen_distance)))

    def place(self, days):
        """Every step of the computation at a time in days from the epoch, in degrees."""
        mean, anomaly = self.mean(days)
        equation, distance = self.first(anomaly)
        eccentric = (mean + equation) % 360
        solar_mean, solar_anomaly = self.sun.mean(days)
        center = self.sun.center(solar_anomaly)
        solar_place = (solar_mean + center) % 360
        added = self.analogy(solar_anomaly + center) + PROPORTION * self.analogy(anomaly + equation)
        semidiameter = self.least + added / 1e6
        longitude, seen_distance = seen(solar_place, semidiameter, eccentric, distance)
        equinox = self.sun.equinox(days)
        node = self.node(days)
        return {
            "anomaly_of_equinox": (self.sun.equinox0 + self.sun.equinox_rate * days) % 360,
            "equinox": equinox,
            "solar_mean": solar_mean,
            "solar_anomaly": solar_anomaly,
            "solar_equation": center,
            "sun": solar_place,
            "mean": mean,
            "anomaly": anomaly,
            "equation": equation,
            "distance": distance,
            "eccentric": eccentric,
            "annual_anomaly": (solar_place - eccentric) % 360,
            "added": added,
            "semidiameter": semidiameter,
            "commutation": float(mm.wrapped(longitude - eccentric)),
            "from_mean_equinox": longitude,
            "seen_distance": seen_distance,
            "longitude": (longitude + equinox) % 360,
            "node": node,
            "latitude": self.latitude(distance, eccentric - node, seen_distance),
        }


def example_days(name):
    """Days from the epoch at the hour of a worked example."""
    if name == "1587":
        return ls.day_count(date(1587, 1, 15)) + value("1587: hours after noon") / 86400
    day, hours = EXAMPLE_TIMES[name]
    return ls.day_count(day) + hours / 24


def example_jd(name):
    """UT Julian date of a worked example, with its hour taken at Uraniborg."""
    return example_days(name) + ls.EPOCH - mm.SITE_EAST_LONGITUDE / 360


def observations():
    """The selected rows with their evaluation times, by the rule of the oppositions study."""
    rows = read("longomontanus-mars-observations.csv")
    for row in rows:
        hours, basis = mm.clock(row["daypart"], row["epoch_seconds"])
        row["time_basis"] = basis
        row["jd_ut"] = mm.jd_ut(date.fromisoformat(row["julian_date"]), hours)
    return rows


def grid():
    """Julian day numbers at noon UT, every ten days through the years of the logs."""
    first, last = (mm.julian_day_number(day) for day in GRID)
    return list(range(first, last + 1, GRID_STEP))


def wanted():
    """Key and UT Julian date of every DE441 position that the study uses."""
    rows = [(row["longitude_id"], row["jd_ut"]) for row in observations()]
    examples = [(f"example-{name}", example_jd(name)) for name in ("1587", "1594", "1613")]
    return rows + examples + [(f"grid-{jd}", float(jd)) for jd in grid()]


def load_ephemeris():
    return mm.load_ephemeris(HERE / "longomontanus-mars-ephemeris.csv")


def cached(ephemeris, key, jd):
    found = ephemeris[key]
    if abs(float(found["jd_ut"]) - jd) > 2e-6:
        raise ValueError("Cached ephemeris is stale; run longomontanus_mars_ephemeris.py")
    return float(found["longitude_degrees"]), float(found["latitude_degrees"])


def named(row):
    """The set a row belongs to, from its date and its opposition."""
    year = date.fromisoformat(row["julian_date"]).year
    if year >= 1599:
        return SETS[3]
    if year < 1580:
        return SETS[2]
    return SETS[0] if row["opposition"] else SETS[1]


@functools.cache
def theories():
    return {least: Theory(items(), sun(), least) for least in LEAST}


def minutes(degrees):
    return f"{float(degrees) * 60:.2f}"


def row_records(rows, ephemeris):
    """Each log row beside the theory and DE441 at its time."""
    lines = []
    for row in rows:
        days = table_days(row["jd_ut"])
        directed, derived = (theories()[least].place(days) for least in LEAST)
        modern, modern_latitude = cached(ephemeris, row["longitude_id"], row["jd_ut"])
        log = float(Fraction(row["longitude_degrees_exact"]))
        line = {name: row[name] for name in ROW_FIELDS if name in row}
        line |= {
            "set": named(row),
            "jd_ut": f"{row['jd_ut']:.6f}",
            "elongation_degrees": f"{mm.wrapped(directed['from_mean_equinox'] - directed['sun']):.2f}",
            "de441_minus_log_arcmin": minutes(mm.wrapped(modern - log)),
            "theory_minus_log_arcmin": minutes(mm.wrapped(directed["longitude"] - log)),
            "theory_as_derived_minus_log_arcmin": minutes(mm.wrapped(derived["longitude"] - log)),
            "theory_minus_de441_arcmin": minutes(mm.wrapped(directed["longitude"] - modern)),
            "log_latitude_arcmin": "",
            "de441_latitude_minus_log_arcmin": "",
            "theory_latitude_minus_log_arcmin": "",
        }
        if row["latitude_arcseconds_exact"]:
            latitude = float(Fraction(row["latitude_arcseconds_exact"])) / 3600
            line |= {
                "log_latitude_arcmin": minutes(latitude),
                "de441_latitude_minus_log_arcmin": minutes(modern_latitude - latitude),
                "theory_latitude_minus_log_arcmin": minutes(directed["latitude"] - latitude),
            }
        lines.append(line)
    return lines


def weighted(lines, field):
    """Mean, root mean square, and median size of a column, the rows of one date weighing one."""
    kept = [line for line in lines if line[field] != ""]
    if not kept:
        return "", "", ""
    values = np.array([float(line[field]) for line in kept])
    weights = np.array([float(Fraction(line["date_weight"])) for line in kept])
    mean = np.average(values, weights=weights)
    rms = np.sqrt(np.sum(weights * values**2) / np.sum(weights))
    return f"{mean:.2f}", f"{rms:.2f}", f"{np.median(np.abs(values)):.2f}"


def summary_rows(lines):
    """One line for each set of rows and each choice of the rows used."""
    rows = []
    for name in (*SETS[:2], MIDDLE, *SETS[2:]):
        members = [
            line
            for line in lines
            if line["set"] == name or (name == MIDDLE and line["set"] in SETS[:2])
        ]
        for used in USES:
            chosen = members
            if used != "every row":
                chosen = [line for line in chosen if line["time_basis"].startswith("printed")]
            far = [
                line for line in chosen if abs(float(line["de441_minus_log_arcmin"])) > FLAG_ARCMIN
            ]
            if "within" in used:
                chosen = [line for line in chosen if line not in far]
            row = {
                "set": name,
                "rows_used": used,
                "rows": len(chosen),
                "dates": len({line["julian_date"] for line in chosen}),
                "rows_far_from_de441": len(far) if "within" not in used else 0,
            }
            for measure in MEASURES:
                found = weighted(chosen, f"{measure}_minus_log_arcmin")
                for kind, number in zip(("mean", "rms", "median_absolute"), found, strict=True):
                    row[f"{measure}_minus_log_{kind}_arcmin"] = number
            mean, rms, _ = weighted(chosen, "theory_minus_de441_arcmin")
            row |= {"theory_minus_de441_mean_arcmin": mean, "theory_minus_de441_rms_arcmin": rms}
            row["latitudes"] = sum(1 for line in chosen if line["log_latitude_arcmin"] != "")
            for measure in ("theory", "de441"):
                found = weighted(chosen, f"{measure}_latitude_minus_log_arcmin")
                for kind, number in zip(("mean", "rms", "median_absolute"), found, strict=True):
                    row[f"{measure}_latitude_minus_log_{kind}_arcmin"] = number
            rows.append(row)
    return rows


def elongation_rows(cycle, lines):
    """The theory beside DE441 and beside the log, by Mars's elongation east of the Sun.

    The instants are those of the ten-day grid. The log rows are those of
    1580 to 1597 with a printed hour.
    """
    used = [
        line
        for line in lines
        if line["set"] in SETS[:2] and line["time_basis"].startswith("printed")
    ]
    spans = [(low, low + BAND) for low in range(-180, 180, BAND)] + [(-180, 180)]
    rows = []
    for low, high in spans:

        def held(row, low=low, high=high):
            return high - low == 360 or band(float(row["elongation_degrees"])) == (low, high)

        instants = [row for row in cycle if held(row)]
        directed = np.array([float(row["theory_minus_de441_arcmin"]) for row in instants])
        derived = np.array([float(row["theory_as_derived_minus_de441_arcmin"]) for row in instants])
        logged = [line for line in used if held(line)]
        row = {
            "elongation_from_degrees": str(low),
            "elongation_to_degrees": str(high),
            "instants": len(instants),
            "theory_minus_de441_mean_arcmin": f"{directed.mean():.2f}",
            "theory_minus_de441_rms_arcmin": f"{np.sqrt(np.mean(directed**2)):.2f}",
            "theory_minus_de441_largest_arcmin": f"{directed[np.argmax(np.abs(directed))]:.2f}",
            "theory_as_derived_minus_de441_mean_arcmin": f"{derived.mean():.2f}",
            "theory_as_derived_minus_de441_rms_arcmin": f"{np.sqrt(np.mean(derived**2)):.2f}",
            "share_within_5_arcmin": f"{np.mean(np.abs(directed) < 5):.3f}",
            "share_within_10_arcmin": f"{np.mean(np.abs(directed) < 10):.3f}",
            "share_beyond_20_arcmin": f"{np.mean(np.abs(directed) > 20):.3f}",
            "log_rows": len(logged),
        }
        for measure in ("theory", "de441"):
            mean, rms, _ = weighted(logged, f"{measure}_minus_log_arcmin")
            row[f"{measure}_minus_log_mean_arcmin"] = mean
            row[f"{measure}_minus_log_rms_arcmin"] = rms
        rows.append(row)
    return rows


def spoken(arcsec):
    """Whole arcseconds of an angle, for the table of examples."""
    return f"{arcsec:.0f}"


def example_rows(ephemeris):
    """Each printed step of the three worked examples beside the same step from the epochs."""
    derived, directed = theories()["as derived"], theories()["as directed"]
    lines = []

    def angle(example, quantity, found, within=360, turn=360):
        printed = items()[f"{example}: {quantity}"]
        stated = st.number(printed)
        again = found * 3600 % (within * 3600)
        gap = (again - stated + turn * 1800) % (turn * 3600) - turn * 1800
        lines.append(
            dict(
                zip(
                    EXAMPLE_FIELDS,
                    (
                        example,
                        quantity,
                        printed["expression"],
                        spoken(stated),
                        spoken(again),
                        spoken(gap),
                        "arcsec",
                    ),
                    strict=True,
                )
            )
        )

    def parts(example, quantity, found, scale=1e6):
        printed = items()[f"{example}: {quantity}"]
        stated = parts_of(f"{example}: {quantity}")
        lines.append(
            dict(
                zip(
                    EXAMPLE_FIELDS,
                    (
                        example,
                        quantity,
                        printed["expression"],
                        f"{stated:.0f}",
                        f"{found * scale:.0f}",
                        f"{found * scale - stated:.0f}",
                        "parts",
                    ),
                    strict=True,
                )
            )
        )

    def other(example, quantity, printed, found, unit="arcsec"):
        lines.append(
            dict(
                zip(
                    EXAMPLE_FIELDS,
                    (
                        example,
                        quantity,
                        "",
                        spoken(printed),
                        spoken(found),
                        spoken(found - printed),
                        unit,
                    ),
                    strict=True,
                )
            )
        )

    found = derived.place(example_days("1587"))
    angle("1587", "anomaly of the equinox", found["anomaly_of_equinox"])
    angle("1587", "inequality of the equinox", found["equinox"])
    angle("1587", "simple motion of the Sun", found["solar_mean"])
    angle("1587", "anomaly of the Sun", found["solar_anomaly"])
    angle("1587", "equation of the Sun", found["solar_equation"])
    angle("1587", "place of the Sun from the mean equinox", found["sun"])
    angle("1587", "mean longitude of Mars", found["mean"])
    angle("1587", "anomaly of Mars", found["anomaly"])
    angle("1587", "equation of the eccentric", -found["equation"])
    parts("1587", "distance from the center", found["distance"])
    angle("1587", "place on the eccentric", found["eccentric"])
    angle("1587", "anomaly of the annual orb", found["annual_anomaly"])
    parts("1587", "addition to the semidiameter", found["added"], 1)
    parts("1587", "semidiameter of the annual orb", found["semidiameter"])
    angle("1587", "equation of the annual orb", found["commutation"])
    angle("1587", "longitude from the mean equinox", found["from_mean_equinox"])
    angle("1587", "longitude within Libra", found["longitude"], 30, 30)
    angle("1587", "northern node", found["node"])
    angle("1587", "latitude by his table", found["latitude"])
    again = directed.place(example_days("1587"))
    observed = value("1587: observed longitude within Libra")
    modern, modern_latitude = cached(ephemeris, "example-1587", example_jd("1587"))
    for label, place in (
        ("theory with 630,275", found["longitude"]),
        ("theory with 631,000", again["longitude"]),
        ("DE441", modern),
    ):
        other("1587", f"observed longitude within Libra, and {label}", observed, place % 30 * 3600)
    latitude = value("1587: observed latitude")
    other("1587", "observed latitude, and theory", latitude, found["latitude"] * 3600)
    other("1587", "observed latitude, and DE441", latitude, modern_latitude * 3600)

    found = derived.place(example_days("1594"))
    again = directed.place(example_days("1594"))
    angle("1594", "mean longitude from the true equinox", found["mean"] + found["equinox"])
    angle("1594", "anomaly of Mars", found["anomaly"])
    angle("1594", "equation of the eccentric", found["equation"])
    angle("1594", "place on the eccentric", found["eccentric"] + found["equinox"])
    angle("1594", "place of the Sun within Capricorn", found["sun"] + found["equinox"], 30, 30)
    angle("1594", "anomaly of the annual orb", found["annual_anomaly"])
    parts("1594", "distance from the center", found["distance"], 1e7)
    stated = value("1594: semidiameter of the annual orb from the observation") * 10
    for label, place in (("630,275", found), ("631,000", again)):
        other(
            "1594",
            f"semidiameter from the observation, and by the rule with {label}",
            stated,
            place["semidiameter"] * 1e6,
            "parts",
        )
    observed = value("1594: observed longitude within Aries")
    modern, _ = cached(ephemeris, "example-1594", example_jd("1594"))
    for label, place in (
        ("theory with 630,275", found["longitude"]),
        ("theory with 631,000", again["longitude"]),
        ("DE441", modern),
    ):
        other("1594", f"observed longitude within Aries, and {label}", observed, place % 30 * 3600)

    found = derived.place(example_days("1613"))
    again = directed.place(example_days("1613"))
    angle("1613", "mean longitude from the true equinox", found["mean"] + found["equinox"])
    angle("1613", "anomaly of Mars", found["anomaly"])
    angle("1613", "place of the Sun", found["sun"] + found["equinox"])
    angle("1613", "true anomaly of the Sun", found["solar_anomaly"] + found["solar_equation"])
    angle("1613", "equation of the eccentric", found["equation"])
    angle("1613", "place on the eccentric", found["eccentric"] + found["equinox"])
    parts("1613", "distance from the center", found["distance"])
    parts("1613", "semidiameter of the annual orb", found["semidiameter"])
    angle("1613", "equation of the annual orb", -found["commutation"])
    angle("1613", "longitude within Cancer", found["longitude"], 30, 30)
    observed = value("1613: observed longitude within Cancer")
    modern, _ = cached(ephemeris, "example-1613", example_jd("1613"))
    for label, place in (
        ("theory with 630,275", found["longitude"]),
        ("theory with 631,000", again["longitude"]),
        ("DE441", modern),
    ):
        other("1613", f"observed longitude within Cancer, and {label}", observed, place % 30 * 3600)
    return lines


def opposition_rows():
    """His fourteen oppositions: the printed row beside the theory run from its epochs."""
    theory = theories()["as directed"]
    printed = {row["number"]: row for row in read("mars-oppositions.csv")}
    precession = {n: mm.sexagesimal(row["precession_expression"]) for n, row in printed.items()}
    middle = float(np.median(list(precession.values())))
    modern = mm.load_ephemeris()
    lines = []
    for number, item in mm.load_oppositions().items():
        found = theory.place(table_days(item.jd))
        eccentric = found["eccentric"] + found["equinox"]
        line = {
            "opposition": number,
            "julian_date": item.day.isoformat(),
            "hours_after_noon": f"{item.hours_from_noon:.2f}",
            "observed_longitude_degrees": f"{item.longitude:.4f}",
            "printed_computed_degrees": f"{item.computed:.4f}",
            "printed_computed_minus_observed_arcmin": minutes(
                within(item.computed - item.longitude)
            ),
            "eccentric_from_epochs_minus_printed_arcmin": minutes(
                within(eccentric - item.computed)
            ),
            "eccentric_from_epochs_minus_observed_arcmin": minutes(
                mm.wrapped(eccentric - item.longitude)
            ),
            "anomaly_printed_minus_epochs_arcmin": minutes(
                mm.wrapped(item.anomaly - found["anomaly"])
            ),
            "mean_longitude_printed_minus_epochs_arcmin": "",
            "sun_minus_opposite_arcmin": minutes(
                mm.wrapped(found["sun"] + found["equinox"] - item.longitude - 180)
            ),
            "theory_minus_observed_arcmin": minutes(
                mm.wrapped(found["longitude"] - item.longitude)
            ),
            "de441_minus_observed_arcmin": minutes(
                mm.wrapped(
                    float(modern[f"opposition-{number}"]["longitude_degrees"]) - item.longitude
                )
            ),
        }
        if abs(precession[number] - middle) <= 1:
            simple = mm.sexagesimal(printed[number]["mean_longitude_expression"])
            line["mean_longitude_printed_minus_epochs_arcmin"] = minutes(
                mm.wrapped(simple + precession[number] - found["mean"] - found["equinox"])
            )
        lines.append(line)
    return lines


def calendar(jd):
    """Julian-calendar date of a Julian day number at noon."""
    return date.fromordinal(int(jd) - 1721425) - timedelta(days=10)


def cycle_rows(ephemeris):
    """The theory beside DE441 every ten days from 1580 to 1601."""
    lines = []
    for jd in grid():
        modern, modern_latitude = cached(ephemeris, f"grid-{jd}", float(jd))
        directed, derived = (theories()[least].place(table_days(jd)) for least in LEAST)
        lines.append(
            {
                "jd_ut": f"{jd:.1f}",
                "julian_date": calendar(jd).isoformat(),
                "elongation_degrees": f"{mm.wrapped(directed['from_mean_equinox'] - directed['sun']):.2f}",
                "theory_minus_de441_arcmin": minutes(mm.wrapped(directed["longitude"] - modern)),
                "theory_as_derived_minus_de441_arcmin": minutes(
                    mm.wrapped(derived["longitude"] - modern)
                ),
                "theory_latitude_minus_de441_arcmin": minutes(
                    directed["latitude"] - modern_latitude
                ),
            }
        )
    return lines


def modern_at(name, centuries):
    start, rate = MODERN[name]
    return start + rate * centuries


def greatest_equation(eccentricity):
    """Greatest equation of the center of an ellipse, in degrees."""
    mean = np.linspace(0, np.pi, 20001)
    eccentric = mean.copy()
    for _ in range(40):
        eccentric = mean + eccentricity * np.sin(eccentric)
    true = 2 * np.arctan2(
        np.sqrt(1 + eccentricity) * np.sin(eccentric / 2),
        np.sqrt(1 - eccentricity) * np.cos(eccentric / 2),
    )
    return float(np.rad2deg(np.max(true - mean)))


def element_rows():
    """His elements beside the modern elements of Mars for the end of 1600."""
    theory = theories()["as directed"]
    days = ls.day_count(date(1601, 1, 1))
    centuries = (days + ls.EPOCH - J2000) / 36525
    eccentricity = modern_at("eccentricity", centuries)
    earth = modern_at("earth_eccentricity", centuries)
    century = 36525
    equations = [abs(theory.first(anomaly)[0]) for anomaly in np.arange(0, 360, 0.01)]
    mean_orb = value("mean semidiameter of the annual orb") / 1e6
    rows = [
        (
            "motion in longitude in a day",
            f"{theory.longitude_rate:.7f}",
            f"{MODERN['longitude_rate'] / century:.7f}",
            "degrees",
        ),
        (
            "apogee at the end of 1600",
            f"{theory.apogee(days):.3f}",
            f"{(modern_at('perihelion', centuries) - 180) % 360:.3f}",
            "degrees from the mean equinox",
        ),
        (
            "motion of the apogee in a century",
            f"{theory.apogee_rate * century:.4f}",
            f"{MODERN['perihelion'][1]:.4f}",
            "degrees",
        ),
        (
            "greatest first inequality",
            f"{max(equations):.3f}",
            f"{greatest_equation(eccentricity):.3f}",
            "degrees",
        ),
        (
            "greatest distance from the Sun over the mean",
            f"{theory.first(0.0)[1]:.4f}",
            f"{1 + eccentricity:.4f}",
            "ratio",
        ),
        (
            "least distance from the Sun over the mean",
            f"{theory.first(180.0)[1]:.4f}",
            f"{1 - eccentricity:.4f}",
            "ratio",
        ),
        (
            "mean semidiameter of the annual orb",
            f"{mean_orb:.5f}",
            f"{1 / MODERN['axis']:.5f}",
            "radius of Mars's orb",
        ),
        (
            "inequality of the annual orb from the Sun over the mean",
            f"{theory.half / 1e6 / mean_orb:.5f}",
            f"{earth:.5f}",
            "ratio",
        ),
        (
            "inequality of the annual orb from Mars over the mean",
            f"{PROPORTION * theory.half / 1e6 / mean_orb:.5f}",
            "0.00000",
            "ratio",
        ),
        (
            "northern node at the end of 1600",
            f"{theory.node(days):.3f}",
            f"{modern_at('node', centuries):.3f}",
            "degrees from the mean equinox",
        ),
        (
            "motion of the node in a century",
            f"{theory.node_rate * century:.4f}",
            f"{MODERN['node'][1]:.4f}",
            "degrees",
        ),
        (
            "inclination",
            f"{np.rad2deg(theory.tilt):.4f}",
            f"{modern_at('inclination', centuries):.4f}",
            "degrees",
        ),
    ]
    return [dict(zip(ELEMENT_FIELDS, row, strict=True)) for row in rows]


def study():
    """Rows of the seven output tables."""
    ephemeris = load_ephemeris()
    lines = row_records(observations(), ephemeris)
    cycle = cycle_rows(ephemeris)
    return {
        "examples": (EXAMPLE_FIELDS, example_rows(ephemeris)),
        "oppositions": (OPPOSITION_FIELDS, opposition_rows()),
        "rows": (ROW_FIELDS, lines),
        "summary": (SUMMARY_FIELDS, summary_rows(lines)),
        "cycle": (CYCLE_FIELDS, cycle),
        "elongation": (BAND_FIELDS, elongation_rows(cycle, lines)),
        "elements": (ELEMENT_FIELDS, element_rows()),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"longomontanus-mars-{name}.csv", fields, rows)
    return tables


def year_of(day):
    """A date as a year with its fraction, for the figure."""
    start = date(day.year, 1, 1)
    return day.year + (day - start).days / 365.25


def plot(plt, output, tables):
    """The theory and DE441 measured from the log, with the theory beside DE441 between the rows."""
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.6), sharex=True, layout="constrained")
    cycle = tables["cycle"][1]
    when = [year_of(date.fromisoformat(row["julian_date"])) for row in cycle]
    lines = [
        line
        for line in tables["rows"][1]
        if line["time_basis"].startswith("printed") and line["set"] in SETS[:2]
    ]
    dated = [year_of(date.fromisoformat(line["julian_date"])) for line in lines]
    for ax, curve, theory, modern, title in (
        (
            axes[0],
            "theory_minus_de441_arcmin",
            "theory_minus_log_arcmin",
            "de441_minus_log_arcmin",
            "Longitude",
        ),
        (
            axes[1],
            "theory_latitude_minus_de441_arcmin",
            "theory_latitude_minus_log_arcmin",
            "de441_latitude_minus_log_arcmin",
            "Latitude",
        ),
    ):
        ax.plot(
            when,
            [float(row[curve]) for row in cycle],
            color="#c8553d",
            lw=1.1,
            alpha=0.55,
            label="theory less DE441, every ten days",
        )
        for field, style, label in (
            (
                modern,
                {"color": "#5b6672", "marker": "^", "s": 18, "linewidth": 0},
                "DE441 less the log",
            ),
            (
                theory,
                {"color": "#c8553d", "edgecolor": "white", "linewidth": 0.5, "s": 30},
                "theory less the log",
            ),
        ):
            kept = [
                (x, float(line[field])) for x, line in zip(dated, lines, strict=True) if line[field]
            ]
            ax.scatter(*zip(*kept, strict=True), zorder=3, label=label, **style)
        ax.axhline(0, color="#89939f", lw=0.8)
        ax.set(ylabel="Difference (arcminutes)", title=title)
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylim(-45, 45)
    axes[1].set_ylim(-20, 20)
    axes[1].set_xlabel("Year")
    axes[1].set_xlim(1580, 1601)
    axes[1].set_xticks(range(1580, 1602, 2))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="outside lower center", ncols=3, fontsize=9.5)
    fig.suptitle(
        "The theory of Mars in the Astronomia Danica, from its own epochs", fontweight="bold"
    )
    fig.savefig(output / "longomontanus-mars.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    for row in tables["summary"][1]:
        if row["set"] == MIDDLE:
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
