"""Measure the refraction that Tycho's own series for the Sun and for Spica show.

    python examples/refraction_logs.py --output docs/figures

The script reads the inputs written by refraction_logs_select.py and the
positions cached by refraction_logs_ephemeris.py, and runs offline. For each
row it finds how far the body stood above its place without refraction. An
azimuth is not changed by refraction, so a recorded azimuth and the body's
declination give the altitude the body would have had. A recorded declination
with its recorded altitude gives the same azimuth, so it serves in the same
way. Neither way uses the clock. The printed clock gives a third value for the
Sun. The Sun's declination is the apparent one of DE441. Spica's place comes
from modern data with precession and aberration. Each result is set beside
Tycho's printed tables and a modern formula. The tables need NumPy. The figure
needs Matplotlib.
"""

import argparse
import csv
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
from planetary_parallax import LATITUDE
from refraction_tables import (
    COLD,
    MODERN_SOLAR_PARALLAX,
    STANDARD,
    TYCHO_SOLAR_DISTANCE,
    bennett,
    load,
)
from solar_theory import equation_of_time

HERE = Path(__file__).parent
PHI = float(LATITUDE)
SPICA, REGULUS = "65474", "49669"
LOG_DECLINATION = -(8 + 57.5 / 60)  # The log's true declination of Spica, 8° 57½′ south.
LOG_DISTANCE = 49 + 19.5 / 60  # Its true equatorial distance from the heart of Leo.
SERIES = (  # date, half of the day, first and last cached hour of local apparent time
    ("1587-03-03", "evening", 15, 19),
    ("1587-03-10", "evening", 15, 19),
    ("1587-03-11", "morning", 5, 8),
)
BANDS = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 8), (8, 11), (11, 15), (15, 18))
MEASURES = (
    ("Sun", "azimuth and altitude", "by_azimuth"),
    ("Sun", "declination and altitude", "by_declination"),
    ("Sun", "clock and altitude", "by_clock"),
    ("Spica", "declination and altitude", "by_declination"),
    ("Spica", "declination and altitude, with the log's declination", "by_log_declination"),
)
SUN_FIELDS = [
    "julian_date",
    "half",
    "clock_expression",
    "altitude_expression",
    "altitude_degrees",
    "azimuth_expression",
    "declination_expression",
    "declination_side",
    "pinnule",
    "modern_declination_arcmin",
    "by_azimuth_arcmin",
    "by_declination_arcmin",
    "by_clock_arcmin",
    "declination_lift_arcmin",
    "modern_declination_lift_arcmin",
    "azimuth_ahead_arcmin",
    "clock_ahead_seconds",
    "tycho_sun_arcmin",
    "tycho_stars_arcmin",
    "modern_arcmin",
    "altitude_id",
    "azimuth_id",
    "declination_id",
]
SPICA_FIELDS = [
    "julian_date",
    "clock_expression",
    "altitude_expression",
    "altitude_degrees",
    "declination_expression",
    "lack_from_modern_arcmin",
    "by_declination_arcmin",
    "lack_from_log_arcmin",
    "by_log_declination_arcmin",
    "distance_expression",
    "distance_lack_from_log_arcmin",
    "distance_lack_from_modern_arcmin",
    "expected_distance_lack_arcmin",
    "distance_excess_arcmin",
    "instrument",
    "qualified",
    "qualification",
    "tycho_stars_arcmin",
    "modern_arcmin",
    "altitude_id",
    "declination_id",
    "distance_id",
]
BAND_FIELDS = [
    "body",
    "measure",
    "band_degrees",
    "readings",
    "mean_altitude_degrees",
    "refraction_arcmin",
    "standard_error_arcmin",
    "tycho_sun_arcmin",
    "tycho_stars_arcmin",
    "modern_arcmin",
    "modern_cold_arcmin",
]
TABLE_FIELDS = [
    "altitude_degrees",
    "printed_declination_arcmin",
    "printed_ascension_arcmin",
    "vertical_from_printed_arcmin",
    "readings",
    "lack_from_log_arcmin",
    "lack_from_modern_arcmin",
    "distance_readings",
    "distance_lack_from_log_arcmin",
    "expected_distance_change_arcmin",
    "tycho_stars_arcmin",
    "modern_arcmin",
    "modern_component_arcmin",
]
SUMMARY_FIELDS = [
    "case",
    "altitudes_degrees",
    "readings",
    "minus_modern_arcmin",
    "scatter_arcmin",
    "minus_tycho_sun_arcmin",
    "minus_tycho_stars_arcmin",
    "with_tycho_parallax_minus_tycho_sun_arcmin",
]
PLACE_FIELDS = ["quantity", "log_arcmin", "modern_arcmin", "modern_minus_log_arcmin"]
CHECK_FIELDS = ["check", "date", "readings", "mean", "scatter", "unit"]
TYCHO_SOLAR_PARALLAX = float(base.ARCSECONDS * np.arcsin(1 / TYCHO_SOLAR_DISTANCE))
RANGES = ((0, 4), (4, 18))
LOG_SUN = (  # The log's statements of the Sun's true declination (pp. 133 and 134).
    ("1587-03-10", "evening", 5 * 3600 + 37 * 60 + 30, -11.5, "evening of March 10, 1587, at 3⅛°"),
    ("1587-03-11", "morning", 6 * 3600 + 20 * 60, 1.0, "morning of March 11, 1587, at 6⅓ hours"),
)


def named(day):
    """A date such as March 10, 1587."""
    when = date.fromisoformat(day)
    return f"{when:%B} {when.day}, {when.year}"


def altitude_at(hour_angle, declination):
    """True altitude in degrees at an hour angle and a declination, both in degrees."""
    hour, tilt = np.deg2rad(hour_angle), np.deg2rad(declination)
    return float(
        np.rad2deg(
            np.arcsin(np.sin(PHI) * np.sin(tilt) + np.cos(PHI) * np.cos(tilt) * np.cos(hour))
        )
    )


def azimuth_at(hour_angle, declination):
    """Azimuth in degrees from the south toward the west."""
    hour, tilt = np.deg2rad(hour_angle), np.deg2rad(declination)
    return float(
        np.rad2deg(
            np.arctan2(
                np.cos(tilt) * np.sin(hour),
                np.sin(PHI) * np.cos(tilt) * np.cos(hour) - np.cos(PHI) * np.sin(tilt),
            )
        )
    )


def altitude_from_azimuth(azimuth, declination, *, pole=PHI):
    """Altitude at which a body of a given declination stands on a given azimuth."""
    bearing, tilt = np.deg2rad(azimuth), np.deg2rad(declination)
    first, second = np.sin(pole), np.cos(pole) * np.cos(bearing)
    return float(
        np.rad2deg(np.arcsin(np.sin(tilt) / np.hypot(first, second)) + np.arctan2(second, first))
    )


def azimuth_from_declination(altitude, declination, *, pole=PHI):
    """Azimuth from the south on which a body of a given declination has a given altitude."""
    height, tilt = np.deg2rad(altitude), np.deg2rad(declination)
    cosine = (np.sin(pole) * np.sin(height) - np.sin(tilt)) / (np.cos(pole) * np.cos(height))
    return float(np.rad2deg(np.arccos(np.clip(cosine, -1, 1))))


def declination_on(azimuth, altitude, *, pole=PHI):
    """Declination of a point at an azimuth from the south and an altitude."""
    bearing, height = np.deg2rad(azimuth), np.deg2rad(altitude)
    return float(
        np.rad2deg(
            np.arcsin(
                np.sin(pole) * np.sin(height) - np.cos(pole) * np.cos(height) * np.cos(bearing)
            )
        )
    )


def hour_angle_on(azimuth, declination):
    """Hour angle in degrees at which a body of a given declination stands on an azimuth."""
    height = np.deg2rad(altitude_from_azimuth(azimuth, declination))
    bearing = np.deg2rad(azimuth)
    return float(
        np.rad2deg(
            np.arctan2(
                np.sin(bearing) * np.cos(height),
                np.sin(height) * np.cos(PHI) + np.cos(height) * np.sin(PHI) * np.cos(bearing),
            )
        )
    )


def declination_component(seen, declination, lift):
    """Arcseconds toward the north by which a lift in arcseconds changes a declination."""
    bearing = azimuth_from_declination(seen - lift / 3600, declination)
    return (declination_on(bearing, seen) - declination) * 3600


def vertical(seen, declination, component):
    """Lift in arcseconds that changes a declination by a component toward the north."""
    bearing = azimuth_from_declination(seen, declination + component / 3600)
    return (seen - altitude_from_azimuth(bearing, declination)) * 3600


def moment(row):
    """UT Julian date of a row of the Sun whose clock shows apparent time at Uraniborg."""
    hours = float(Fraction(row["clock_seconds"])) / 3600 + (12 if row["half"] == "evening" else 0)
    mean = mm.jd_ut(date.fromisoformat(row["julian_date"]), hours)
    return mean - equation_of_time(mean)


def hour_angle(row):
    """Hour angle of the Sun in degrees at the printed clock."""
    hours = float(Fraction(row["clock_seconds"])) / 3600
    return 15 * (hours if row["half"] == "evening" else hours - 12)


def grid():
    """Every UT Julian date cached from the ephemeris, as text."""
    wanted = []
    for day, _half, first, last in SERIES:
        for hour in range(first, last + 1):
            mean = mm.jd_ut(date.fromisoformat(day), hour)
            wanted.append(f"{mean - equation_of_time(mean):.6f}")
    return wanted


class Sun:
    """Apparent declination of the Sun, read between the cached hours."""

    def __init__(self, rows=None):
        rows = rows or base.read("refraction-logs-ephemeris.csv")
        self.times = np.array([float(row["jd_ut"]) for row in rows])
        self.values = np.array([float(row["dec_degrees"]) for row in rows])

    def declination(self, jd):
        after = int(np.searchsorted(self.times, jd))
        inside = 0 < after < len(self.times) and self.times[after] - self.times[after - 1] < 0.05
        if not inside and not np.any(np.abs(self.times - jd) < 1e-7):
            raise KeyError(f"no cached hours around {jd:.6f}")
        return float(np.interp(jd, self.times, self.values))


def lifted(seen, true, parallax=0.0):
    """Refraction in arcseconds that raises a true altitude to the one seen."""
    return (seen - true) * 3600 + parallax * np.cos(np.deg2rad(seen))


def exact(row, name):
    return float(Fraction(row[name])) / 3600 if row.get(name) else None


def printed_tables():
    tables = load()
    sun, stars = tables[("Tycho", "Sun", "")], tables[("Tycho", "fixed stars", "")]

    def reader(rows):
        heights = [row["altitude"] for row in rows]
        values = [row["refraction"] for row in rows]
        return lambda seen: float(np.interp(seen, heights, values, right=0.0))

    return reader(sun), reader(stars)


def sun_records(sun, rows):
    """Refraction of each row of the Sun, with the checks its other columns allow.

    A printed declination with its altitude fixes the azimuth of the Sun, and
    so the apparent time. The Sun's declination is taken at that time. A row
    without a declination takes it at the printed clock.
    """
    records = []
    for row in rows:
        seen, true = exact(row, "altitude_arcseconds_exact"), sun.declination(moment(row))
        bearing, tilt = (
            exact(row, "azimuth_arcseconds_exact"),
            exact(row, "declination_arcseconds_exact"),
        )
        turn = 1 if row["half"] == "evening" else -1
        record = dict(row) | {
            "body": "Sun",
            "altitude_degrees": seen,
            "by_azimuth": None,
            "by_declination": None,
            "by_clock": lifted(seen, altitude_at(hour_angle(row), true), MODERN_SOLAR_PARALLAX),
            "declination_lift": None,
            "azimuth_ahead": None,
            "clock_ahead": None,
        }
        if tilt is not None:
            signed = tilt if row["declination_side"] == "north" else -tilt
            implied = azimuth_from_declination(seen, signed)
            for _ in range(2):
                ahead = (hour_angle(row) - turn * hour_angle_on(implied, true)) * 240
                true = sun.declination(moment(row) - ahead / 86400)
            record |= {
                "by_declination": lifted(
                    seen, altitude_from_azimuth(implied, true), MODERN_SOLAR_PARALLAX
                ),
                "declination_lift": (signed - true) * 3600,
                "clock_ahead": ahead,
            }
            if bearing is not None:
                record["azimuth_ahead"] = (bearing - implied) * 3600
        if bearing is not None:
            record["by_azimuth"] = lifted(
                seen, altitude_from_azimuth(bearing, true), MODERN_SOLAR_PARALLAX
            )
        records.append(record | {"true_declination": true})
    return records


def star_place(hip, day):
    """Right ascension and declination of date in degrees, with aberration, about 6 in the morning."""
    star = next(row for row in base.read("mars-parallax-stars.csv") if row["hip"] == hip)
    jd = mm.jd_ut(date.fromisoformat(day), 6)
    seen = base.of_date(base.star_direction(star, jd), jd)
    return float(np.rad2deg(np.arctan2(seen[1], seen[0])) % 360), float(
        np.rad2deg(np.arcsin(seen[2]))
    )


def apparent_distance(seen, day, air=STANDARD):
    """Spica minus the heart of Leo in right ascension, in degrees, as refraction shows it.

    Spica stands east of the meridian at the apparent altitude `seen`. Both
    stars are raised by the refraction of `air`.
    """
    (spica_ra, spica_dec), (leo_ra, leo_dec) = star_place(SPICA, day), star_place(REGULUS, day)
    true = seen - float(bennett(seen, *air)) / 3600
    cosine = (np.sin(np.deg2rad(true)) - np.sin(PHI) * np.sin(np.deg2rad(spica_dec))) / (
        np.cos(PHI) * np.cos(np.deg2rad(spica_dec))
    )
    up = base.unit(np.deg2rad(spica_ra) - np.arccos(cosine), PHI)
    ascensions = []
    for ra, dec in ((spica_ra, spica_dec), (leo_ra, leo_dec)):
        raised = base.raised(base.unit(np.deg2rad(ra), np.deg2rad(dec)), up, air)
        ascensions.append(np.rad2deg(np.arctan2(raised[1], raised[0])))
    return float((ascensions[0] - ascensions[1]) % 360)


def spica_records(rows):
    records = []
    for row in rows:
        seen = exact(row, "altitude_arcseconds_exact")
        tilt = exact(row, "declination_arcseconds_exact")
        apart = exact(row, "distance_arcseconds_exact")
        ascension, true = star_place(SPICA, row["julian_date"])
        record = dict(row) | {
            "body": "Spica",
            "altitude_degrees": seen,
            "lack_from_modern": None,
            "lack_from_log": None,
            "by_declination": None,
            "by_log_declination": None,
            "distance_lack_from_log": None,
            "distance_lack_from_modern": None,
            "expected_distance_lack": None,
            "distance_excess": None,
            # A reading that the log itself qualifies stays out of the means.
            "in_means": tilt is not None and row.get("qualified") != "row",
            "distance_in_means": apart is not None and not row.get("qualified"),
        }
        if tilt is not None:
            observed = -tilt
            implied = azimuth_from_declination(seen, observed)
            record |= {
                "lack_from_modern": (observed - true) * 3600,
                "lack_from_log": (observed - LOG_DECLINATION) * 3600,
                "by_declination": lifted(seen, altitude_from_azimuth(implied, true)),
                "by_log_declination": lifted(seen, altitude_from_azimuth(implied, LOG_DECLINATION)),
            }
        if apart is not None:
            modern = (ascension - star_place(REGULUS, row["julian_date"])[0]) % 360
            expected = apparent_distance(seen, row["julian_date"])
            record |= {
                "distance_lack_from_log": (LOG_DISTANCE - apart) * 3600,
                "distance_lack_from_modern": (modern - apart) * 3600,
                "expected_distance_lack": (modern - expected) * 3600,
                "distance_excess": (apart - expected) * 3600,
            }
        records.append(record)
    return records


def synthetic_sun(sun, row, air):
    """The row as it would read under the refraction of `air`, for the tests."""
    true_declination, hour = sun.declination(moment(row)), abs(hour_angle(row))
    true, bearing = altitude_at(hour, true_declination), azimuth_at(hour, true_declination)
    seen = true
    for _ in range(8):
        seen = (
            true
            + (float(bennett(seen, *air)) - MODERN_SOLAR_PARALLAX * np.cos(np.deg2rad(seen))) / 3600
        )
    tilt = declination_on(bearing, seen)
    return dict(row) | {
        "altitude_arcseconds_exact": repr(float(seen * 3600)),
        "azimuth_arcseconds_exact": repr(float(bearing * 3600)),
        "declination_arcseconds_exact": repr(float(abs(tilt) * 3600)),
        "declination_side": "north" if tilt >= 0 else "south",
    }


def synthetic_spica(row, air):
    """The row as it would read under the refraction of `air`, for the tests."""
    seen = exact(row, "altitude_arcseconds_exact")
    _, true = star_place(SPICA, row["julian_date"])
    bearing = azimuth_from_declination(seen - float(bennett(seen, *air)) / 3600, true)
    return dict(row) | {
        "declination_arcseconds_exact": repr(float(-declination_on(bearing, seen) * 3600)),
        "distance_arcseconds_exact": "",
    }


def minutes(value, places=2):
    return "" if value is None else f"{value / 60:.{places}f}"


def band_rows(records, sun_table, star_table):
    rows = []
    for body, measure, key in MEASURES:
        for low, high in BANDS:
            members = [
                record
                for record in records
                if record["body"] == body
                and record.get("in_means", True)
                and record.get(key) is not None
                and low <= record["altitude_degrees"] < high
            ]
            if not members:
                continue
            values = np.array([member[key] for member in members])
            height = float(np.mean([member["altitude_degrees"] for member in members]))
            spread = values.std(ddof=1) / np.sqrt(len(values)) if len(values) > 1 else None
            rows.append(
                {
                    "body": body,
                    "measure": measure,
                    "band_degrees": f"{low} to {high}",
                    "readings": len(members),
                    "mean_altitude_degrees": f"{height:.2f}",
                    "refraction_arcmin": minutes(values.mean()),
                    "standard_error_arcmin": minutes(spread),
                    "tycho_sun_arcmin": minutes(sun_table(height)),
                    "tycho_stars_arcmin": minutes(star_table(height)),
                    "modern_arcmin": minutes(float(bennett(height, *STANDARD))),
                    "modern_cold_arcmin": minutes(float(bennett(height, *COLD))),
                }
            )
    return rows


def table_rows(printed, records, star_table):
    """The log's table for Spica beside the readings within half a degree of each altitude."""
    rows = []
    day = "1586-11-02"
    edge = apparent_distance(15.0, day)
    for line in printed:
        height = float(line["altitude_degrees"])
        tilt = float(Fraction(line["declination_arcseconds_exact"]))
        close = [r for r in records if abs(r["altitude_degrees"] - height) < 0.5]
        near = [r for r in close if r["in_means"]]
        apart = [r for r in close if r["distance_in_means"] and not r["instrument"]]
        modern = float(bennett(height, *STANDARD))
        rows.append(
            {
                "altitude_degrees": line["altitude_degrees"],
                "printed_declination_arcmin": minutes(tilt),
                "printed_ascension_arcmin": minutes(
                    float(Fraction(line["ascension_arcseconds_exact"]))
                ),
                "vertical_from_printed_arcmin": minutes(vertical(height, LOG_DECLINATION, tilt)),
                "readings": len(near),
                "lack_from_log_arcmin": minutes(
                    float(np.mean([r["lack_from_log"] for r in near])) if near else None
                ),
                "lack_from_modern_arcmin": minutes(
                    float(np.mean([r["lack_from_modern"] for r in near])) if near else None
                ),
                "distance_readings": len(apart),
                "distance_lack_from_log_arcmin": minutes(
                    float(np.mean([r["distance_lack_from_log"] for r in apart])) if apart else None
                ),
                "expected_distance_change_arcmin": minutes(
                    (edge - apparent_distance(height, day)) * 3600
                ),
                "tycho_stars_arcmin": minutes(star_table(height)),
                "modern_arcmin": minutes(modern),
                "modern_component_arcmin": minutes(
                    declination_component(height, star_place(SPICA, day)[1], modern)
                ),
            }
        )
    return rows


def summary_rows(sunny, starry, sun_table, star_table):
    """Mean of measured minus tabulated refraction for each series, below and above 4 degrees."""
    cases = [(f"Sun, all three days, {name}", key, sunny) for _body, name, key in MEASURES[:2]]
    cases += [
        (f"Sun, {named(day)}, {name}", key, [r for r in sunny if r["julian_date"] == day])
        for day in sorted({r["julian_date"] for r in sunny})
        for _body, name, key in MEASURES[:3]
    ]
    # The table of March 10 gives its declinations under two pinnules of the instrument.
    cases += [
        (
            f"Sun, {named('1587-03-10')}, {MEASURES[1][1]}, {name} pinnule",
            "by_declination",
            [r for r in sunny if r["julian_date"] == "1587-03-10" and r["pinnule"] == tag],
        )
        for name, tag in (("former", ""), ("other", "other"))
    ]
    cases += [(f"Spica, {name}", key, starry) for _body, name, key in MEASURES[3:]]
    cases += [
        (
            f"Spica, {named(day)}, {MEASURES[3][1]}",
            "by_declination",
            [r for r in starry if r["julian_date"] == day],
        )
        for day in sorted({r["julian_date"] for r in starry})
    ]
    rows = []
    for label, key, members in cases:
        for low, high in RANGES:
            chosen = [
                r
                for r in members
                if r.get("in_means", True)
                and r.get(key) is not None
                and low <= r["altitude_degrees"] < high
            ]
            if not chosen:
                continue
            values = np.array([r[key] for r in chosen])
            heights = [r["altitude_degrees"] for r in chosen]
            modern = values - np.array([float(bennett(height, *STANDARD)) for height in heights])
            # With the parallax Tycho gave the Sun, each value rises by the difference
            # of the two parallaxes in altitude.
            wider = (TYCHO_SOLAR_PARALLAX - MODERN_SOLAR_PARALLAX) * np.cos(np.deg2rad(heights))
            rows.append(
                {
                    "case": label,
                    "altitudes_degrees": f"{low} to {high}",
                    "readings": len(chosen),
                    "minus_modern_arcmin": minutes(modern.mean()),
                    "scatter_arcmin": minutes(modern.std(ddof=1) if len(chosen) > 1 else None),
                    "minus_tycho_sun_arcmin": minutes(
                        float(np.mean(values - np.array([sun_table(h) for h in heights])))
                    ),
                    "minus_tycho_stars_arcmin": minutes(
                        float(np.mean(values - np.array([star_table(h) for h in heights])))
                    ),
                    "with_tycho_parallax_minus_tycho_sun_arcmin": minutes(
                        float(np.mean(values + wider - np.array([sun_table(h) for h in heights])))
                    )
                    if label.startswith("Sun")
                    else "",
                }
            )
    return rows


def check_rows(sunny, starry):
    """Checks that do not rest on refraction: azimuths, clocks, and Spica's distances."""
    rows = []

    def add(check, when, values, unit, scale):
        values = np.array(values) / scale
        rows.append(
            {
                "check": check,
                "date": when,
                "readings": len(values),
                "mean": f"{values.mean():.2f}",
                "scatter": f"{values.std(ddof=1):.2f}" if len(values) > 1 else "",
                "unit": unit,
            }
        )

    sun_days = sorted({record["julian_date"] for record in sunny})
    for key, check, unit, scale in (
        (
            "azimuth_ahead",
            "recorded azimuth minus the azimuth from declination and altitude",
            "arcmin",
            60,
        ),
        (
            "clock_ahead",
            "printed clock minus the apparent time from declination and altitude",
            "seconds",
            1,
        ),
    ):
        for day in sun_days:
            values = [r[key] for r in sunny if r["julian_date"] == day and r[key] is not None]
            if values:
                add(check, named(day), values, unit, scale)
    check = "equatorial distance of Spica from the heart of Leo, measured minus expected"
    measured = [record for record in starry if record["distance_in_means"]]
    apart = [record for record in measured if not record["instrument"]]
    for day in sorted({record["julian_date"] for record in apart}):
        values = [r["distance_excess"] for r in apart if r["julian_date"] == day]
        add(check, named(day), values, "arcmin", 60)
    add(check, "all days", [r["distance_excess"] for r in apart], "arcmin", 60)
    # On November 11 the log repeats the distance "with the instrument fixed".
    fixed = [record for record in measured if record["instrument"] == "fixed"]
    for day in sorted({record["julian_date"] for record in fixed}):
        values = [r["distance_excess"] for r in fixed if r["julian_date"] == day]
        add(f"{check}, with the instrument fixed", named(day), values, "arcmin", 60)
    return rows


def place_rows(sun):
    """True places that the log states beside the same places from modern data."""
    ascension, declination = star_place(SPICA, "1586-11-02")
    apart = (ascension - star_place(REGULUS, "1586-11-02")[0]) % 360
    pairs = [
        ("declination of Spica, November 1586", LOG_DECLINATION * 60, declination * 60),
        (
            "Spica less the heart of Leo in right ascension, November 1586",
            LOG_DISTANCE * 60,
            apart * 60,
        ),
    ]
    for day, half, seconds, stated, words in LOG_SUN:
        row = {"julian_date": day, "half": half, "clock_seconds": str(seconds)}
        pairs.append(
            (f"declination of the Sun, {words}", stated, sun.declination(moment(row)) * 60)
        )
    return [
        {
            "quantity": quantity,
            "log_arcmin": f"{stated:.2f}",
            "modern_arcmin": f"{modern:.2f}",
            "modern_minus_log_arcmin": f"{modern - stated:.2f}",
        }
        for quantity, stated, modern in pairs
    ]


def study():
    sun_table, star_table = printed_tables()
    sun = Sun()
    sunny = sun_records(sun, base.read("refraction-logs-sun.csv"))
    starry = spica_records(base.read("refraction-logs-spica.csv"))
    for record in sunny + starry:
        seen = record["altitude_degrees"]
        record |= {
            "altitude_degrees_text": f"{seen:.3f}",
            "tycho_sun_arcmin": minutes(sun_table(seen)),
            "tycho_stars_arcmin": minutes(star_table(seen)),
            "modern_arcmin": minutes(float(bennett(seen, *STANDARD))),
        }
    sun_out = [
        record
        | {
            "altitude_degrees": record["altitude_degrees_text"],
            "modern_declination_arcmin": f"{record['true_declination'] * 60:.2f}",
            "by_azimuth_arcmin": minutes(record["by_azimuth"]),
            "by_declination_arcmin": minutes(record["by_declination"]),
            "by_clock_arcmin": minutes(record["by_clock"]),
            "declination_lift_arcmin": minutes(record["declination_lift"]),
            "modern_declination_lift_arcmin": minutes(
                declination_component(
                    record["altitude_degrees"],
                    record["true_declination"],
                    float(bennett(record["altitude_degrees"], *STANDARD))
                    - MODERN_SOLAR_PARALLAX * np.cos(np.deg2rad(record["altitude_degrees"])),
                )
            ),
            "azimuth_ahead_arcmin": minutes(record["azimuth_ahead"]),
            "clock_ahead_seconds": ""
            if record["clock_ahead"] is None
            else f"{record['clock_ahead']:.0f}",
        }
        for record in sunny
    ]
    spica_out = [
        record
        | {
            "altitude_degrees": record["altitude_degrees_text"],
            "lack_from_modern_arcmin": minutes(record["lack_from_modern"]),
            "by_declination_arcmin": minutes(record["by_declination"]),
            "lack_from_log_arcmin": minutes(record["lack_from_log"]),
            "by_log_declination_arcmin": minutes(record["by_log_declination"]),
            "distance_lack_from_log_arcmin": minutes(record["distance_lack_from_log"]),
            "distance_lack_from_modern_arcmin": minutes(record["distance_lack_from_modern"]),
            "expected_distance_lack_arcmin": minutes(record["expected_distance_lack"]),
            "distance_excess_arcmin": minutes(record["distance_excess"]),
        }
        for record in starry
    ]
    tables = {
        "sun": (SUN_FIELDS, sun_out),
        "spica": (SPICA_FIELDS, spica_out),
        "bands": (BAND_FIELDS, band_rows(sunny + starry, sun_table, star_table)),
        "table": (
            TABLE_FIELDS,
            table_rows(base.read("refraction-logs-table.csv"), starry, star_table),
        ),
        "summary": (SUMMARY_FIELDS, summary_rows(sunny, starry, sun_table, star_table)),
        "places": (PLACE_FIELDS, place_rows(sun)),
        "checks": (CHECK_FIELDS, check_rows(sunny, starry)),
    }
    return tables, sunny, starry


def write_tables(output):
    tables, sunny, starry = study()
    for name, (fields, rows) in tables.items():
        with (output / f"refraction-logs-{name}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(
                handle, fieldnames=fields, lineterminator="\n", extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(rows)
    return tables, sunny, starry


def plot(plt, output, tables, sunny, starry):
    """Measured refraction against altitude for the Sun and for Spica, with the tables."""
    sun_table, star_table = printed_tables()
    heights = np.linspace(0.15, 17.5, 300)
    curves = (
        ("printed table for the Sun", [sun_table(h) / 60 for h in heights], "#996019", "--"),
        (
            "printed table for the fixed stars",
            [star_table(h) / 60 for h in heights],
            "#7a5195",
            "-.",
        ),
        ("modern refraction, 10 °C", bennett(heights, *STANDARD) / 60, "#263445", "-"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained", sharey=True)
    panels = (
        (
            axes[0],
            "The Sun, March 3, 10, and 11, 1587",
            sunny,
            (
                ("by_azimuth", "from azimuth and altitude", "#00699a", "o"),
                ("by_declination", "from declination and altitude", "#5c6670", "^"),
            ),
        ),
        (
            axes[1],
            "Spica, October 31 to November 11, 1586",
            starry,
            (("by_declination", "from declination and altitude", "#5c6670", "^"),),
        ),
    )
    for ax, title, records, marks in panels:
        for label, values, color, style in curves:
            ax.plot(heights, values, color=color, ls=style, lw=1.4, label=label)
        for key, label, color, marker in marks:
            chosen = [r for r in records if r.get("in_means", True) and r.get(key) is not None]
            ax.scatter(
                [r["altitude_degrees"] for r in chosen],
                [r[key] / 60 for r in chosen],
                s=26,
                color=color,
                marker=marker,
                edgecolor="white",
                linewidth=0.5,
                zorder=3,
                label=label,
            )
        ax.set(title=title, xlabel="Recorded altitude (degrees)", xlim=(0, 17.5))
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    rows = tables["table"][1]
    axes[1].scatter(
        [float(row["altitude_degrees"]) for row in rows],
        [float(row["vertical_from_printed_arcmin"]) for row in rows],
        s=30,
        facecolor="none",
        edgecolor="#996019",
        marker="s",
        zorder=2,
        label="table for Spica in the log, as a lift",
    )
    axes[0].set_ylim(bottom=0)
    axes[0].set_ylabel("Refraction (arcminutes)")
    handles = {}
    for ax in axes:
        for handle, label in zip(*ax.get_legend_handles_labels(), strict=True):
            handles.setdefault(label, handle)
    fig.legend(
        handles.values(),
        handles.keys(),
        loc="outside lower center",
        ncols=3,
        frameon=False,
        fontsize=9,
    )
    fig.suptitle("Refraction measured from the Sun and from Spica in the logs", fontweight="bold")
    fig.savefig(output / "refraction-logs.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables, sunny, starry = write_tables(args.output)
    for row in tables["places"][1]:
        print(row["quantity"], row["log_arcmin"], row["modern_arcmin"])
    if not args.tables_only:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plot(plt, args.output, tables, sunny, starry)


if __name__ == "__main__":
    main()
