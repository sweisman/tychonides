"""Measure the Earth's shadow from observed lunar eclipses.

The observations come from eclipse-shadow-inputs.csv beside this script, which
eclipse_shadow_select.py builds from the catalog. The Moon's path past the
axis of the shadow comes from eclipse-shadow-ephemeris.csv, which
eclipse_shadow_ephemeris.py caches from JPL Horizons (DE441). The printed
shadows of Tycho and Riccioli come from semidiameters-inputs.csv.

    python examples/eclipse_shadow.py --output docs/figures

The script does three things.

1. For each partial eclipse in Tycho's list it turns the digits he reports
   into the semidiameter of the shadow, given how near the Moon's centre
   passed to the axis.
2. For each observer of the eclipse of April 14, 1642 it finds the shadow
   that makes the partial eclipse last as long as the observer timed it, and
   the shadow that makes the total phase last as long.
3. It sets each measured shadow beside the cone that the modern Moon and Sun
   give, the same cone widened for the Earth's atmosphere, and the shadows
   that Tycho's and Riccioli's tables print for the Moon's and the Sun's
   anomaly of that night.

An eclipse is seen at the same instant everywhere, so a duration needs no
longitude and no correction of the clock.
"""

import argparse
import csv
import math
import statistics
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np
from mars_model import julian_day_number
from refraction_tables import ARCSECONDS, MODERN_SOLAR_PARALLAX
from semidiameters import ENLARGEMENT, SUN_SEMIDIAMETER, write_csv
from semidiameters import load as printed_tables

HERE = Path(__file__).parent
EARTH_RADIUS = 6378.14  # Kilometers, equatorial.
ASTRONOMICAL_UNIT = 149597870.7  # Kilometers.
MOON_RATIO = 0.2725076  # Radius of the Moon in equatorial radii of the Earth.
TIMED = "1642-04-14"
QUERIED = (
    "D. Vincentius Reiner., Pisis"  # Its printed end stands where other rows have the emersion.
)
PAIRS = (  # A length, the two contacts that bound it, and whether they are the outer contacts.
    ("partial", "beginning", "end", True),
    ("total", "immersion", "emersion", False),
)
DIAL = 12 * 3600  # Seconds of the dial on which the logs count the hours.
STRUCK_OUT = {  # Accounts that the page strikes out. They are listed and not counted.
    ("1578-09-15", "time rectified by the star, struck out"),
}
OBSERVERS = {  # Observer and place as printed, and the name the study gives the row.
    "Ego, & P. Grimaldus, Bononiæ": "Riccioli and Grimaldi, Bologna",
    "P. Vinc. Maria Grim., Mantuæ": "V. M. Grimaldi, Mantua",
    "Heuelius, Dantisci": "Hevelius, Danzig",
    "P. Georg. Furnier, Parisijs": "Fournier, Paris",
    "Bullialdus, Parisijs": "Boulliau, Paris",
    "Gassendi, Parisijs": "Gassendi, Paris",
    "Vuendelin., Hercij": "Wendelin, Herk",
    "PP. Soc. Iesu, Paderbonæ": "Jesuit fathers, Paderborn",
    "P. Marcell. Soc. Iesu, Herbipoli": "Father Marcellus, Würzburg",
    "P. Iacob. Viua Soc. Iesu, Ingolstadij": "Father Viva, Ingolstadt",
    "PP. Curt. & Arzet S.I., Eychstadij": "Fathers Curtz and Arzet, Eichstätt",
    "Eychstadius, Stetini": "Eichstadt, Stettin",
    "D. Vincentius Reiner., Pisis": "Renieri, Pisa",
    "Innominatus, Leydæ": "Unnamed observer, Leiden",
}
CIRCUMSTANCE_FIELDS = [
    "eclipse",
    "calendar",
    "middle_jd_ut",
    "least_separation_arcsec",
    "moon_semidiameter_arcsec",
    "moon_parallax_arcsec",
    "sun_semidiameter_arcsec",
    "sun_parallax_arcsec",
    "cone_arcsec",
    "modern_shadow_arcsec",
    "partial_minutes",
    "total_minutes",
    "moon_anomaly_from_apogee",
    "sun_anomaly_from_apogee",
    "tycho_table_arcsec",
    "riccioli_table_arcsec",
]
DIGIT_FIELDS = [
    "eclipse",
    "printed_digits",
    "digits_by_modern_shadow",
    "digits_by_tycho_table",
    "shadow_from_digits_arcsec",
    "minus_cone_arcsec",
    "minus_modern_shadow_arcsec",
    "minus_tycho_table_arcsec",
    "clock_minus_middle_ut_minutes",
]
TIMED_FIELDS = [
    "observer",
    "printed_row",
    "partial_minutes",
    "total_minutes",
    "shadow_from_partial_arcsec",
    "shadow_from_total_arcsec",
    "partial_minus_modern_arcsec",
    "total_minus_modern_arcsec",
]
LOG_FIELDS = [
    "eclipse",
    "account",
    "place",
    "counted",
    "partial_minutes",
    "total_minutes",
    "modern_partial_minutes",
    "modern_total_minutes",
    "shadow_from_partial_arcsec",
    "shadow_from_total_arcsec",
    "modern_shadow_arcsec",
    "tycho_table_arcsec",
    "partial_minus_modern_arcsec",
    "total_minus_modern_arcsec",
]
SUMMARY_FIELDS = [
    "sample",
    "measurements",
    "mean_arcsec",
    "median_arcsec",
    "standard_error_arcsec",
    "mean_minus_cone_arcsec",
    "mean_minus_modern_shadow_arcsec",
    "median_minus_modern_shadow_arcsec",
    "mean_minus_tycho_table_arcsec",
    "mean_minus_riccioli_table_arcsec",
    "solar_parallax_from_mean_arcsec",
    "solar_parallax_from_median_arcsec",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def load():
    """Observed values by group, row, and panel."""
    groups = {}
    for row in read("eclipse-shadow-inputs.csv"):
        value = float(Fraction(row["value_exact"]))
        groups.setdefault(row["group"], {}).setdefault(row["row"], {})[row["panel"]] = value
    return groups


def accounts():
    """Times of the lunar eclipses in Tycho's logs, in seconds, by eclipse and account.

    Each account also gives the place that the page states for its times, which is empty for
    the log's own station.
    """
    found = {}
    for row in read("eclipse-phases-inputs.csv"):
        if not row["account"] or row["body"] != "Moon":
            continue
        if row["unit"] != "second_of_time":
            raise ValueError(f"{row['id']} is not a time in seconds")
        entry = found.setdefault((row["eclipse"], row["account"]), {"place": row["place"]})
        entry[row["phase"]] = float(Fraction(row["value_exact"]))
    return found


def length(first, last):
    """Seconds from one printed time to a later one, whichever count of the hours each uses."""
    return (last - first) % DIAL


def eclipses():
    """Recorded date and calendar of every eclipse of the study."""
    julian = set(load()["Tycho's list"]) | {eclipse for eclipse, _ in accounts()}
    return [(when, "Julian") for when in sorted(julian)] + [(TIMED, "Gregorian")]


def offset(moon_longitude, moon_latitude, sun_longitude, sun_latitude):
    """Arcseconds of the Moon's centre from the axis of the shadow, along and across the ecliptic."""
    along = ((moon_longitude - sun_longitude) % 360 - 180) * math.cos(math.radians(moon_latitude))
    return along * 3600, (moon_latitude + sun_latitude) * 3600


def shadow_from_digits(digits, least, moon):
    """Semidiameter of a shadow that covers the given twelfths of the Moon's diameter."""
    return least - moon + 2 * moon * digits / 12


def digits_for_shadow(shadow, least, moon):
    """Twelfths of the Moon's diameter that a shadow covers at the least separation."""
    return 12 * (shadow + moon - least) / (2 * moon)


def crossings(seconds, edge, shadow):
    """Seconds at which the edge of the Moon's disc enters a shadow and leaves it, if it does."""
    inside = np.flatnonzero(edge < shadow)
    if inside.size == 0:
        return None
    first, last = inside[0], inside[-1]
    if first == 0 or last == len(edge) - 1:
        raise ValueError("The track does not cover the contacts")
    start = np.interp(shadow, edge[[first, first - 1]], seconds[[first, first - 1]])
    stop = np.interp(shadow, edge[[last, last + 1]], seconds[[last, last + 1]])
    return float(start), float(stop)


def span(seconds, edge, shadow):
    """Seconds for which the edge of the Moon's disc lies inside a shadow."""
    found = crossings(seconds, edge, shadow)
    return found[1] - found[0] if found else 0.0


def shadow_for_duration(seconds, separation, moon, duration, outer):
    """Semidiameter of the shadow for which a phase of the eclipse lasts the given seconds.

    The outer contacts bound the partial eclipse and the inner contacts the total phase.
    """
    edge = separation - moon if outer else separation + moon
    low, high = float(edge.min()), float(min(edge[0], edge[-1])) - 1e-6
    for _ in range(60):
        middle = (low + high) / 2
        if span(seconds, edge, middle) < duration:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def interpolate(column, anomaly):
    """A table's value at an anomaly from apogee in degrees, on either side of the apogee."""
    folded = anomaly % 360
    folded = 360 - folded if folded > 180 else folded
    known = sorted((key, value) for key, value in column.items() if value is not None)
    return float(np.interp(folded, [key for key, _ in known], [value for _, value in known]))


def clock_lead(day, clock, middle):
    """Minutes by which a clock time after noon of a Julian-calendar date leads a UT Julian date."""
    return (julian_day_number(date.fromisoformat(day)) + clock / 86400 - middle) * 1440


def anomalies(julian):
    """Mean anomalies of the Moon and the Sun from apogee, in degrees (Meeus, chapter 47)."""
    centuries = (julian - 2451545.0) / 36525
    moon = 134.9633964 + 477198.8675055 * centuries + 0.0087414 * centuries**2
    sun = 357.5291092 + 35999.0502909 * centuries - 0.0001536 * centuries**2
    return (moon + 180) % 360, (sun + 180) % 360


class Track:
    """The Moon's path past the axis of the shadow on one night, second by second."""

    def __init__(self, rows):
        julian = np.array([float(row["jd_ut"]) for row in rows])
        self.origin = float(julian[len(julian) // 2])
        hours = (julian - self.origin) * 24
        placed = [
            offset(
                float(row["moon_longitude_degrees"]),
                float(row["moon_latitude_degrees"]),
                float(row["sun_longitude_degrees"]),
                float(row["sun_latitude_degrees"]),
            )
            for row in rows
        ]
        moon = np.array([float(row["moon_distance_au"]) for row in rows]) * ASTRONOMICAL_UNIT
        sun = np.array([float(row["sun_distance_au"]) for row in rows])
        series = {
            "along": [along for along, _ in placed],
            "across": [across for _, across in placed],
            "moon_parallax": np.arcsin(EARTH_RADIUS / moon) * ARCSECONDS,
            "moon": np.arcsin(MOON_RATIO * EARTH_RADIUS / moon) * ARCSECONDS,
            "sun": SUN_SEMIDIAMETER / sun,
            "sun_parallax": MODERN_SOLAR_PARALLAX / sun,
        }
        self.seconds = np.arange(hours[0] * 3600, hours[-1] * 3600 + 1)
        curves = {
            name: np.polynomial.Polynomial.fit(hours, values, 6) for name, values in series.items()
        }
        self.misfit = max(
            float(np.abs(curves[name](hours) - series[name]).max()) for name in ("along", "across")
        )
        fitted = {name: curve(self.seconds / 3600) for name, curve in curves.items()}
        self.separation = np.hypot(fitted["along"], fitted["across"])
        self.moon = fitted["moon"]
        index = int(self.separation.argmin())
        self.middle = self.origin + self.seconds[index] / 86400
        self.least = float(self.separation[index])
        self.at = {name: float(values[index]) for name, values in fitted.items()}
        self.cone = self.at["moon_parallax"] + self.at["sun_parallax"] - self.at["sun"]
        self.modern = self.cone * (1 + ENLARGEMENT)

    def lengths(self, shadow):
        """Seconds that the partial eclipse and the total phase last for a shadow."""
        return (
            span(self.seconds, self.separation - self.moon, shadow),
            span(self.seconds, self.separation + self.moon, shadow),
        )

    def contacts(self, shadow):
        """UT Julian date of each phase of the eclipse for a shadow.

        The middle is the least separation. An eclipse that is not total has no immersion
        and no emersion.
        """
        found = {"middle": self.middle}
        for _name, first, last, outer in PAIRS:
            edge = self.separation - self.moon if outer else self.separation + self.moon
            crossed = crossings(self.seconds, edge, shadow)
            if crossed:
                found[first] = self.origin + crossed[0] / 86400
                found[last] = self.origin + crossed[1] / 86400
        return found


def tracks():
    by_eclipse = {}
    for row in read("eclipse-shadow-ephemeris.csv"):
        by_eclipse.setdefault(row["eclipse"], []).append(row)
    return {key: Track(rows) for key, rows in by_eclipse.items()}


def printed_shadow(table, track):
    """A printed shadow for the night: the table's value less its variation for the Sun."""
    moon, sun = anomalies(track.middle)
    shadow = interpolate({row: cells["shadow"] for row, cells in table.items()}, moon)
    variation = interpolate({row: cells["shadow variation"] for row, cells in table.items()}, sun)
    return shadow - variation


def summary(name, measured):
    """Mean and median of a sample of shadows, and of its differences from each reference.

    Each measurement comes with the references of its own night: the cone, the modern shadow,
    the two printed shadows, and the solar parallax that the measurement implies.
    """
    values = [value for value, _ in measured]
    gaps = {
        key: [value - night[key] for value, night in measured]
        for key in ("cone", "modern", "tycho", "riccioli")
    }
    implied = [value + night["sun"] - night["moon_parallax"] for value, night in measured]
    error = statistics.stdev(gaps["modern"]) / math.sqrt(len(values))
    return {
        "sample": name,
        "measurements": len(values),
        "mean_arcsec": f"{statistics.fmean(values):.0f}",
        "median_arcsec": f"{statistics.median(values):.0f}",
        "standard_error_arcsec": f"{error:.0f}",
        "mean_minus_cone_arcsec": f"{statistics.fmean(gaps['cone']):.0f}",
        "mean_minus_modern_shadow_arcsec": f"{statistics.fmean(gaps['modern']):.0f}",
        "median_minus_modern_shadow_arcsec": f"{statistics.median(gaps['modern']):.0f}",
        "mean_minus_tycho_table_arcsec": f"{statistics.fmean(gaps['tycho']):.0f}",
        "mean_minus_riccioli_table_arcsec": f"{statistics.fmean(gaps['riccioli']):.0f}",
        "solar_parallax_from_mean_arcsec": f"{statistics.fmean(implied):.0f}",
        "solar_parallax_from_median_arcsec": f"{statistics.median(implied):.0f}",
    }


def study():
    """Rows of the four output tables."""
    groups, paths, tables = load(), tracks(), printed_tables()
    tycho = tables["table of semidiameters"]
    riccioli = tables["Riccioli, table of semidiameters"]
    printed = {key: printed_shadow(tycho, track) for key, track in paths.items()}

    circumstances = []
    for key, calendar in eclipses():
        track = paths[key]
        moon, sun = anomalies(track.middle)
        partial_length, total_length = track.lengths(track.modern)
        circumstances.append(
            {
                "eclipse": key,
                "calendar": calendar,
                "middle_jd_ut": f"{track.middle:.4f}",
                "least_separation_arcsec": f"{track.least:.0f}",
                "moon_semidiameter_arcsec": f"{track.at['moon']:.1f}",
                "moon_parallax_arcsec": f"{track.at['moon_parallax']:.1f}",
                "sun_semidiameter_arcsec": f"{track.at['sun']:.1f}",
                "sun_parallax_arcsec": f"{track.at['sun_parallax']:.1f}",
                "cone_arcsec": f"{track.cone:.0f}",
                "modern_shadow_arcsec": f"{track.modern:.0f}",
                "partial_minutes": f"{partial_length / 60:.1f}",
                "total_minutes": f"{total_length / 60:.1f}",
                "moon_anomaly_from_apogee": f"{moon:.0f}",
                "sun_anomaly_from_apogee": f"{sun:.0f}",
                "tycho_table_arcsec": f"{printed[key]:.0f}",
                "riccioli_table_arcsec": f"{printed_shadow(riccioli, track):.0f}",
            }
        )

    digits, from_digits = [], {}
    for key, entry in sorted(groups["Tycho's list"].items()):
        track = paths[key]
        shadow = shadow_from_digits(entry["digits"], track.least, track.at["moon"])
        from_digits[key] = shadow
        by_modern = digits_for_shadow(track.modern, track.least, track.at["moon"])
        by_table = digits_for_shadow(printed[key], track.least, track.at["moon"])
        digits.append(
            {
                "eclipse": key,
                "printed_digits": f"{entry['digits']:.2f}",
                "digits_by_modern_shadow": f"{by_modern:.2f}",
                "digits_by_tycho_table": f"{by_table:.2f}",
                "shadow_from_digits_arcsec": f"{shadow:.0f}",
                "minus_cone_arcsec": f"{shadow - track.cone:.0f}",
                "minus_modern_shadow_arcsec": f"{shadow - track.modern:.0f}",
                "minus_tycho_table_arcsec": f"{shadow - printed[key]:.0f}",
                "clock_minus_middle_ut_minutes": (
                    f"{clock_lead(key, entry['clock'], track.middle):.0f}"
                ),
            }
        )

    track = paths[TIMED]
    timed, partial, total = [], {}, {}
    for row, contacts in groups["eclipse of 1642"].items():
        spans = {}
        for name, first, last, outer in PAIRS:
            if first in contacts and last in contacts:
                duration = contacts[last] - contacts[first]
                spans[name] = (
                    duration,
                    shadow_for_duration(
                        track.seconds, track.separation, track.moon, duration, outer
                    ),
                )
        if "partial" in spans:
            partial[row] = spans["partial"][1]
        if "total" in spans:
            total[row] = spans["total"][1]
        timed.append(
            {
                "observer": OBSERVERS[row],
                "printed_row": row,
                "partial_minutes": f"{spans['partial'][0] / 60:.1f}" if "partial" in spans else "",
                "total_minutes": f"{spans['total'][0] / 60:.1f}" if "total" in spans else "",
                "shadow_from_partial_arcsec": f"{partial[row]:.0f}" if row in partial else "",
                "shadow_from_total_arcsec": f"{total[row]:.0f}" if row in total else "",
                "partial_minus_modern_arcsec": (
                    f"{partial[row] - track.modern:.0f}" if row in partial else ""
                ),
                "total_minus_modern_arcsec": (
                    f"{total[row] - track.modern:.0f}" if row in total else ""
                ),
            }
        )
    timed.sort(key=lambda item: item["observer"])

    def night(key):
        return {
            "cone": paths[key].cone,
            "modern": paths[key].modern,
            "tycho": printed[key],
            "riccioli": printed_shadow(riccioli, paths[key]),
            "sun": paths[key].at["sun"],
            "moon_parallax": paths[key].at["moon_parallax"],
        }

    def sample(shadows):
        return [(value, night(TIMED)) for value in shadows]

    # The eclipses that Tycho's logs time. Each account of an eclipse gives a length, and an
    # eclipse counts once, with the median of its accounts.
    logged, counted, elsewhere = [], {name: {} for name, *_ in PAIRS}, set()
    for (key, account), times in sorted(accounts().items()):
        track = paths[key]
        modern = dict(zip([name for name, *_ in PAIRS], track.lengths(track.modern), strict=True))
        keep = (key, account) not in STRUCK_OUT
        if times["place"]:
            elsewhere.add(key)
        spans = {}
        for name, first, last, outer in PAIRS:
            if first in times and last in times:
                duration = length(times[first], times[last])
                shadow = shadow_for_duration(
                    track.seconds, track.separation, track.moon, duration, outer
                )
                spans[name] = (duration, shadow)
                if keep:
                    counted[name].setdefault(key, []).append(shadow)
        entry = {
            "eclipse": key,
            "account": account,
            "place": times["place"],
            "counted": "yes" if keep else "no, struck out on the page",
            "modern_shadow_arcsec": f"{track.modern:.0f}",
            "tycho_table_arcsec": f"{printed[key]:.0f}",
        }
        for name in spans:
            entry[f"{name}_minutes"] = f"{spans[name][0] / 60:.1f}"
            entry[f"modern_{name}_minutes"] = f"{modern[name] / 60:.1f}"
            entry[f"shadow_from_{name}_arcsec"] = f"{spans[name][1]:.0f}"
            entry[f"{name}_minus_modern_arcsec"] = f"{spans[name][1] - track.modern:.0f}"
        logged.append({field: entry.get(field, "") for field in LOG_FIELDS})

    def nights(name, own_station=False):
        return [
            (statistics.median(shadows), night(key))
            for key, shadows in sorted(counted[name].items())
            if not (own_station and key in elsewhere)
        ]

    kept = [value for row, value in partial.items() if row != QUERIED]
    rows = [
        summary("Tycho's digits", [(from_digits[key], night(key)) for key in sorted(from_digits)]),
        summary("1642, length of the partial eclipse", sample(partial.values())),
        summary("1642, length of the partial eclipse, without Pisa", sample(kept)),
        summary("1642, length of the total phase", sample(total.values())),
        summary("1642, both lengths", sample([*partial.values(), *total.values()])),
        summary("1642, both lengths, without Pisa", sample([*kept, *total.values()])),
        summary("Tycho's logs, length of the partial eclipse", nights("partial")),
        summary(
            "Tycho's logs, length of the partial eclipse, at his own station",
            nights("partial", own_station=True),
        ),
        summary("Tycho's logs, length of the total phase", nights("total")),
        summary("Tycho's logs, both lengths", nights("partial") + nights("total")),
        summary(
            "Tycho's logs, both lengths, at his own station",
            nights("partial", own_station=True) + nights("total", own_station=True),
        ),
    ]
    return circumstances, digits, timed, logged, rows


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    circumstances, digits, timed, logged, rows = study()
    write_csv(output / "eclipse-shadow-circumstances.csv", CIRCUMSTANCE_FIELDS, circumstances)
    write_csv(output / "eclipse-shadow-digits.csv", DIGIT_FIELDS, digits)
    write_csv(output / "eclipse-shadow-1642.csv", TIMED_FIELDS, timed)
    write_csv(output / "eclipse-shadow-logs.csv", LOG_FIELDS, logged)
    write_csv(output / "eclipse-shadow-summary.csv", SUMMARY_FIELDS, rows)
    return circumstances, digits, timed, logged, rows


def plot(plt, output):
    """The measured shadows beside the modern shadow and Tycho's printed one, in arcminutes."""
    circumstances, digits, timed, _logged, _rows = study()
    nights = {row["eclipse"]: row for row in circumstances}
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11.5, 5.6), layout="constrained", gridspec_kw={"width_ratios": [1, 1.5]}
    )
    for position, row in enumerate(digits):
        night = nights[row["eclipse"]]
        left.plot(
            [position - 0.28, position + 0.28],
            [float(night["modern_shadow_arcsec"]) / 60] * 2,
            color="#00699a",
            lw=2.4,
            solid_capstyle="butt",
        )
        left.plot(
            position, float(night["tycho_table_arcsec"]) / 60, "D", ms=7, color="#263445", zorder=3
        )
        left.plot(
            position,
            float(row["shadow_from_digits_arcsec"]) / 60,
            "o",
            ms=8,
            color="#c8553d",
            zorder=4,
        )
    left.set_xticks(range(len(digits)), [row["eclipse"][:4] for row in digits])
    left.set_xlim(-0.6, len(digits) - 0.4)
    left.set_ylim(37.4, 44.4)
    left.set_ylabel("Semidiameter of the shadow, arcminutes")
    left.set_title("Tycho's four partial eclipses", loc="left")
    left.plot([], [], "o", ms=8, color="#c8553d", label="From the digits he lists")
    left.plot([], [], "D", ms=7, color="#263445", label="His printed table")
    left.plot([], [], color="#00699a", lw=2.4, label="Modern shadow")
    left.legend(loc="upper left", frameon=False, fontsize=9.5)

    night = nights[TIMED]
    ordered = sorted(timed, key=lambda row: row["observer"], reverse=True)
    low = 37.8
    for position, row in enumerate(ordered):
        for key, filled in (
            ("shadow_from_partial_arcsec", True),
            ("shadow_from_total_arcsec", False),
        ):
            if not row[key]:
                continue
            value = float(row[key]) / 60
            right.plot(
                max(value, low + 0.15),
                position,
                "o" if value > low else "<",
                ms=7.5,
                color="#c8553d",
                markerfacecolor="#c8553d" if filled else "white",
                markeredgewidth=1.4,
                zorder=3,
            )
            if value < low:
                right.text(low + 0.42, position, f"{value:.1f}′", va="center", fontsize=9)
    for key, color, style in (
        ("modern_shadow_arcsec", "#00699a", "-"),
        ("tycho_table_arcsec", "#263445", (0, (5, 3))),
    ):
        right.axvline(float(night[key]) / 60, color=color, lw=1.8, ls=style, zorder=1)
    top = len(ordered) - 0.2
    right.text(
        float(night["modern_shadow_arcsec"]) / 60 - 0.08,
        top,
        "Modern shadow",
        color="#00699a",
        ha="right",
        va="bottom",
        fontsize=9.5,
    )
    right.text(
        float(night["tycho_table_arcsec"]) / 60 + 0.08,
        top,
        "Tycho's table",
        color="#263445",
        ha="left",
        va="bottom",
        fontsize=9.5,
    )
    right.set_yticks(
        range(len(ordered)), [row["observer"] for row in ordered], fontsize=9.5, color="#263445"
    )
    right.set_ylim(-0.8, len(ordered) + 0.7)
    right.set_xlim(low, 49.6)
    right.set_xlabel("Semidiameter of the shadow, arcminutes")
    right.set_title("The eclipse of April 14, 1642", loc="left")
    right.plot([], [], "o", ms=7.5, color="#c8553d", label="From the length of the partial eclipse")
    right.plot(
        [],
        [],
        "o",
        ms=7.5,
        color="#c8553d",
        markerfacecolor="white",
        markeredgewidth=1.4,
        label="From the length of the total phase",
    )
    right.legend(
        loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, frameon=False, fontsize=9.5
    )
    right.grid(axis="y", color="#e3e7ec", lw=0.6)
    right.set_axisbelow(True)
    right.tick_params(axis="y", length=0)
    for ax in (left, right):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.savefig(output / "eclipse-shadow.png", dpi=170)
    plt.close(fig)


def plot_logs(plt, output):
    """The shadow from each account of an eclipse in Tycho's logs, in arcminutes."""
    _circumstances, _digits, _timed, logged, _rows = study()
    ordered = logged[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 5.4), layout="constrained")
    for position, row in enumerate(ordered):
        ax.plot(
            [float(row["modern_shadow_arcsec"]) / 60] * 2,
            [position - 0.32, position + 0.32],
            color="#00699a",
            lw=2.4,
            solid_capstyle="butt",
            zorder=2,
        )
        ax.plot(
            float(row["tycho_table_arcsec"]) / 60, position, "D", ms=6.5, color="#263445", zorder=3
        )
        for key, filled in (
            ("shadow_from_partial_arcsec", True),
            ("shadow_from_total_arcsec", False),
        ):
            if row[key]:
                ax.plot(
                    float(row[key]) / 60,
                    position,
                    "o",
                    ms=8,
                    color="#c8553d",
                    markerfacecolor="#c8553d" if filled else "white",
                    markeredgewidth=1.4,
                    alpha=1 if row["counted"] == "yes" else 0.45,
                    zorder=4,
                )
    names = [f"{row['eclipse'][:4]}, {row['account']}" for row in ordered]
    ax.set_yticks(range(len(ordered)), names, fontsize=9.5, color="#263445")
    ax.set_ylim(-0.8, len(ordered) - 0.2)
    ax.set_xlabel("Semidiameter of the shadow, arcminutes")
    ax.set_title("The eclipses timed in Tycho's logs", loc="left")
    ax.plot([], [], "o", ms=8, color="#c8553d", label="From the length of the partial eclipse")
    ax.plot(
        [],
        [],
        "o",
        ms=8,
        color="#c8553d",
        markerfacecolor="white",
        markeredgewidth=1.4,
        label="From the length of the total phase",
    )
    ax.plot([], [], "D", ms=6.5, color="#263445", label="His printed table")
    ax.plot([], [], color="#00699a", lw=2.4, label="Modern shadow")
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.13), ncol=2, frameon=False, fontsize=9.5)
    ax.grid(axis="y", color="#e3e7ec", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.savefig(output / "eclipse-shadow-logs.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    _circumstances, _digits, _timed, _logged, rows = write_tables(args.output)
    means = ", ".join(f"{row['mean_arcsec']}″" for row in rows)
    print(f"{len(rows)} samples; mean shadow by sample: {means}")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output)
    plot_logs(plt, args.output)


if __name__ == "__main__":
    main()
