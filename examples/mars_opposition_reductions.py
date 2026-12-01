"""Trace Tycho's Mars reductions and compare their extension to Longomontanus's true Sun."""

import argparse
import csv
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

from scipy.optimize import brentq

import longomontanus_sun as solar
import mars_model as mm
from printed_predictions import write_csv
from zero_point_select import SIGNS, TYCHO_OBLIQUITY

HERE = Path(__file__).parent
SIGN_ORIGINS = {name: 30 * i for i, (name, _) in enumerate(SIGNS)}


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def inputs(db=None):
    groups = defaultdict(dict)
    for row in read("mars-opposition-reduction-inputs.csv"):
        if db is not None:
            found = db.execute(
                "SELECT volume, printed_page, quantity, expression, value_exact, unit FROM catalogue WHERE id=?",
                (row["quantity_id"],),
            ).fetchone()
            if found is None or (
                str(found[0]),
                str(found[1]),
                found[2],
                found[3].replace("\xa0", " "),
                *found[4:],
            ) != tuple(
                row[k]
                for k in ("volume", "printed_page", "quantity", "expression", "value_exact", "unit")
            ):
                raise ValueError(f"Catalog mismatch for {row['quantity_id']}")
        group = groups[row["case"]]
        if row["field"] in group:
            raise ValueError(f"Duplicate {row['case']} {row['field']}")
        group[row["field"]] = Fraction(row["value_exact"])
    return groups


def instant(day, clock):
    """Julian day number plus the printed fraction of a day after local noon."""
    hour = sum(Fraction(int(x), 60**i) for i, x in enumerate(clock.split(":")))
    return mm.julian_day_number(date.fromisoformat(day)) + hour / 24


def longitude(value, sign):
    """The selected catalogue quantities give arcseconds within the sign."""
    if not 0 <= value < 30 * 3600:
        raise ValueError("Expected a longitude within its zodiac sign")
    return SIGN_ORIGINS[sign] + value / 3600


def fmt(value):
    return "" if value is None else f"{float(value):.3f}"


def oppositions(groups):
    theory = solar.Theory(solar.items())
    table = {r["number"]: r for r in read("mars-oppositions.csv")}
    result = []
    for e in read("mars-opposition-reduction-epochs.csv"):
        v = groups[e["case"]]
        start = instant(e["start_julian_date"], e["start_from_noon"])
        mars = longitude(v["mars"], e["mars_sign"])
        span = (
            instant(e["end_julian_date"], e["end_from_noon"]) - start
            if e["end_julian_date"]
            else None
        )
        two_night_rate = (v["mars"] - v["mars_end"]) / span if "mars_end" in v else None
        rate = v.get("mars_rate", two_night_rate)
        if rate is None or rate <= 0:
            raise ValueError(f"Missing retrograde rate for {e['case']}")

        def mars_at(offset, mars=mars, rate=rate):
            return mars - offset * rate / 3600

        reported_offset = (
            instant(e["reported_julian_date"], e["reported_from_noon"]) - start
            if e["reported_julian_date"]
            else None
        )
        mean_crossing = None
        if "sun" in v:
            if "sun_end" in v:
                sun_rate = (v["sun_end"] - v["sun"]) / span
            elif "joint_rate" in v:
                sun_rate = v["joint_rate"] - rate
            else:
                sun_rate = v.get("sun_rate", groups["1587"]["sun_rate"])
            sun = longitude(v["sun"], e["sun_sign"])
            gap = (mars - sun) % 360 - 180
            mean_crossing = 3600 * gap / (sun_rate + rate)

        def true_gap(offset, mean_clock=False, start=start, mars_at=mars_at):
            days = float(start - solar.EPOCH) + offset
            if mean_clock:
                days = solar.table_time(float(start) + offset - mm.SITE_EAST_LONGITUDE / 360)
            true_sun = theory.longitude(days)
            return float(mm.wrapped(float(mars_at(offset)) - true_sun - 180))

        true_crossing = brentq(true_gap, -12, 12)
        mean_clock_crossing = brentq(true_gap, -12, 12, args=(True,))
        tab = table[e["opposition"]]
        tab_instant = instant(
            f"{tab['year']}-{int(tab['month']):02}-{int(tab['day']):02}",
            f"{tab['hour']}:{tab['minute']}",
        )
        printed = longitude(v["reported"], e["mars_sign"]) if "reported" in v else None
        reported_check = mean_crossing if mean_crossing is not None else reported_offset
        tab_lon = Fraction(tab["observed_longitude_degrees_exact"])
        result.append(
            {
                "case": e["case"],
                "table_row": e["opposition"],
                "table_quantity_id": tab["observed_longitude_id"],
                "mars_retrograde_arcseconds_per_day": fmt(rate),
                "two_night_rate_arcseconds_per_day": fmt(two_night_rate),
                "mean_crossing_days_from_start": fmt(mean_crossing),
                "computed_minus_reported_mean_time_minutes": fmt(
                    1440 * (mean_crossing - reported_offset) if mean_crossing is not None else None
                ),
                "longitude_check_basis": (
                    "computed mean opposition"
                    if mean_crossing is not None
                    else "printed mean-opposition time"
                    if reported_offset is not None
                    else ""
                ),
                "computed_minus_reported_mars_arcseconds": fmt(
                    3600 * (mars_at(reported_check) - printed) if printed is not None else None
                ),
                "true_crossing_days_from_start": f"{true_crossing:.7f}",
                "computed_true_longitude_degrees": f"{mars_at(true_crossing):.7f}",
                "true_crossing_minus_table_minutes": fmt(
                    1440 * (true_crossing - float(tab_instant - start))
                ),
                "mean_clock_change_in_crossing_minutes": fmt(
                    1440 * (mean_clock_crossing - true_crossing)
                ),
                "mars_at_true_crossing_minus_table_arcminutes": fmt(
                    60 * (mars_at(true_crossing) - float(tab_lon))
                ),
                "mars_at_printed_epoch_minus_table_arcminutes": fmt(
                    60 * (mars_at(tab_instant - start) - tab_lon)
                ),
            }
        )
    return result


def ra_offset(distance, star_dec, mars_dec):
    """Unsigned right ascension difference from the spherical cosine rule, in degrees."""
    d, s, m = map(math.radians, (distance, star_dec, mars_dec))
    return math.degrees(
        math.acos((math.cos(d) - math.sin(s) * math.sin(m)) / (math.cos(s) * math.cos(m)))
    )


def ecliptic(ra, dec, obliquity):
    a, d, e = map(math.radians, (ra, dec, obliquity))
    x = math.cos(a) * math.cos(d)
    y = math.sin(a) * math.cos(d)
    z = math.sin(d)
    return (
        math.degrees(math.atan2(y * math.cos(e) + z * math.sin(e), x)) % 360,
        math.degrees(math.asin(z * math.cos(e) - y * math.sin(e))),
    )


def stellar_steps(groups):
    rows = []

    def record(case, step, value, printed=None):
        rows.append(
            {
                "case": case,
                "step": step,
                "computed_arcseconds": fmt(value),
                "printed_arcseconds": fmt(printed),
                "computed_minus_printed_arcseconds": fmt(
                    value - printed if printed is not None else None
                ),
            }
        )

    for year, sign in (("1582", "Cancer"), ("1595", "Taurus"), ("1600", "Leo")):
        v = groups[year + " stellar reduction"]
        declination = v["mars_declination"] / 3600
        if year == "1582":
            delta = (
                ra_offset(v["star_distance"] / 3600, v["star_declination"] / 3600, declination)
                * 3600
            )
            record(year, "RA difference from lower foot of Erichthonius", delta, v["ra_difference"])
            record(year, "Mars RA from that distance", float(v["star_ra"]) + delta, v["mars_ra"])
        elif year == "1595":
            for star, direction in (
                ("first_aries", 1),
                ("bright_aries", 1),
                ("aldebaran", -1),
                ("gemini_foot", -1),
            ):
                delta = (
                    ra_offset(
                        v[star + "_distance"] / 3600, v[star + "_declination"] / 3600, declination
                    )
                    * 3600
                )
                record(
                    year,
                    "Mars RA from " + star.replace("_", " "),
                    float(v[star + "_ra"]) + direction * delta,
                    v[star + "_result"],
                )
        else:
            for star in ("foot", "regulus", "pollux", "wing"):
                record(
                    year,
                    "adopted minus first measured distance, " + star,
                    v[star + "_adopted"] - v[star + "_reading"],
                )
        # Follow each log's adopted RA for the coordinate conversion.
        # The 1582 triangle prints 23°31′; show the sensitivity to Tycho's 23°31½′.
        for label, eps in (
            ("23°31′", groups["1582 stellar reduction"]["obliquity"] / 3600),
            ("23°31½′", TYCHO_OBLIQUITY),
        ):
            lon, lat = ecliptic(v["mars_ra"] / 3600, declination, eps)
            record(
                year,
                "longitude from adopted RA at " + label,
                lon * 3600,
                longitude(v["longitude"], sign) * 3600,
            )
            if "latitude" in v:
                record(year, "latitude from adopted RA at " + label, lat * 3600, v["latitude"])
        if year == "1595":
            record(
                year,
                "longitude after stated one-arcminute addition",
                longitude(v["longitude"], sign) * 3600 + 60,
                longitude(v["corrected_longitude"], sign) * 3600,
            )
    return rows


def write_tables(output, db=None):
    groups = inputs(db)
    for name, rows in (
        ("mars-opposition-reductions", oppositions(groups)),
        ("mars-opposition-stellar-steps", stellar_steps(groups)),
    ):
        write_csv(output / (name + ".csv"), rows[0].keys(), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, help="check the input quantities in the release")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.catalog:
        with closing(sqlite3.connect(f"{args.catalog.resolve().as_uri()}?mode=ro", uri=True)) as db:
            write_tables(args.output, db)
    else:
        write_tables(args.output)
