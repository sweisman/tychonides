"""Compare Tycho's worked lunar variation and his timed table of December 1594.

Run offline for the results. --select CATALOG rebuilds the historical input;
--ephemeris rebuilds the DE441 cache for the same epochs.
"""

import argparse
import csv
import json
import math
import sqlite3
import sys
from statistics import median
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

from mars_ephemeris import fetch
from mars_model import SITE_EAST_LONGITUDE, jd_ut, wrapped
from mars_select import date_claim
from solar_theory import SITE_LATITUDE, equation_of_time

HERE = Path(__file__).resolve().parent
INPUT = HERE / "lunar-inequalities-places.csv"
CACHE = HERE / "lunar-inequalities-ephemeris.csv"
WORKED = HERE / "lunar-inequalities-worked.csv"
SITE = f"{SITE_EAST_LONGITUDE},{SITE_LATITUDE:.8f},0"


def read(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write(path, rows):
    temp = path.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def clock_id(db, identifier):
    rows = db.execute(
        "SELECT value_json FROM quantity_contexts q JOIN contexts c "
        "ON q.context_id=c.context_id AND q.scope_id=c.scope_id "
        "WHERE q.id=? AND json_extract(c.value_json,'$.review')='reviewed_timed_reading'",
        (identifier,),
    ).fetchall()
    if not rows:
        return None
    if len(rows) != 1:
        raise ValueError(f"Expected one reviewed hour for {identifier}")
    return json.loads(rows[0][0])["clock_quantity_id"]


def select(db, hour=clock_id):
    groups = defaultdict(dict)
    for identifier, role, model, normalized in db.execute(
        "SELECT c.id,c.role,c.model_name,i.normalized_json FROM catalogue c "
        "JOIN interpretations i ON i.quantity_id=c.id AND i.version=c.version "
        "WHERE c.source_id='tycho-oo-12' AND c.printed_page=330 AND c.subject='Moon' "
        "AND c.quantity='ecliptic_longitude' AND c.status='exact'"
    ):
        day, _, _, reason = date_claim(db, identifier)
        if reason or not day or not (date(1594, 12, 10) <= day <= date(1594, 12, 27)):
            continue
        day = day.isoformat()
        # The printed comparison and the details above it share a leaf.
        # Their quantities have distinct context and identities.
        key = hour(db, identifier)
        if key is None:
            continue
        group = groups[day, key]
        label = "observed" if role == "reduction" else model
        if label in group:
            raise ValueError(f"Repeated {label} in one timed group")
        group[label] = (identifier, json.loads(normalized)["zodiac_longitude_degrees"])
    rows = []
    for (day, clock), values in sorted(groups.items()):
        if not {"Magini", "Leovitius", "observed"} <= values.keys():
            continue
        expression, seconds = db.execute(
            "SELECT expression,value_exact FROM catalogue WHERE id=? AND unit='second_of_time'",
            (clock,),
        ).fetchone()
        row = dict(
            julian_date=day,
            clock_id=clock,
            clock_expression=expression,
            seconds=seconds,
            daypart="PM" if day < "1594-12-20" else "AM",
        )
        for column, model in [
            ("observed", "observed"),
            ("magini", "Magini"),
            ("cyprian", "Leovitius"),
        ]:
            row[column + "_id"], row[column + "_degrees"] = values[model]
        rows.append(row)
    if len(rows) != 10 or len({r["julian_date"] for r in rows}) != 10:
        raise ValueError("Expected the ten complete dated rows on XII p. 330")
    return rows


def instant(row):
    hours = float(Fraction(row["seconds"])) / 3600 + (12 if row["daypart"] == "PM" else 0)
    mean = jd_ut(date.fromisoformat(row["julian_date"]), hours)
    return float(mean - equation_of_time(mean))


def cache(places):
    epochs = [instant(row) for row in places]
    geo = fetch(epochs, "301", source="DE441")
    sun = fetch(epochs, "10", source="DE441")
    local = fetch(epochs, "301", site=SITE, source="DE441")
    # Repeat fifteen minutes later to express clock sensitivity in this observable.
    later = fetch([jd + 15 / 1440 for jd in epochs], "301", site=SITE, source="DE441")
    return [
        dict(
            julian_date=row["julian_date"],
            jd_ut=f"{jd:.6f}",
            moon_geocentric=f"{g[0]:.7f}",
            sun_geocentric=f"{s[0]:.7f}",
            moon_topocentric=f"{t[0]:.7f}",
            moon_15min_later=f"{l[0]:.7f}",
        )
        for row, jd, g, s, t, l in zip(places, epochs, geo, sun, local, later, strict=True)
    ]


def differences(places, ephemeris):
    for row, eph in zip(places, ephemeris, strict=True):
        if (
            row["julian_date"] != eph["julian_date"]
            or abs(instant(row) - float(eph["jd_ut"])) > 1e-6
        ):
            raise ValueError("The cached date or epoch differs from the reconstructed instant")
        longitude = float(Fraction(row["observed_degrees"]))
        geocentric = float(eph["moon_geocentric"])
        local = float(eph["moon_topocentric"])
        distance = (geocentric - float(eph["sun_geocentric"])) % 360
        yield dict(
            julian_date=row["julian_date"],
            elongation=round(distance, 2),
            variation=round(40.5 * math.sin(math.radians(2 * distance)), 2),
            magini=round(60 * wrapped(float(Fraction(row["magini_degrees"])) - longitude), 2),
            cyprian=round(60 * wrapped(float(Fraction(row["cyprian_degrees"])) - longitude), 2),
            observed_minus_topocentric=round(60 * wrapped(longitude - local), 2),
            observed_minus_geocentric=round(60 * wrapped(longitude - geocentric), 2),
            clock_15min=round(60 * wrapped(float(eph["moon_15min_later"]) - local), 2),
        )


def select_worked(db):
    """The geometrical example in the Progymnasmata and the log's longitude for August 18."""
    prefix = "assertion-sbrahe-progymnasmata-erara-"
    identifiers = {
        "amplitude": prefix + "0ff85b3b2407a14e2f44",
        "doubled_elongation": prefix + "9df3381eefd6c8df77f2",
        "first_equated": prefix + "75382d445fae3d00204b",
        "eccentricity_term": prefix + "a9a95e34cc11b854405e",
        "variation_term": prefix + "e5d0fabba49528ceb603",
        "orbit_to_ecliptic": prefix + "70c8dfcc49f69e70f434",
        "printed_final": prefix + "3c51c0062efd10dfbd05",
        "log_position": "assertion-v11-c0333004cc204a93475b",
    }
    rows = []
    for name, identifier in identifiers.items():
        expression, seconds = db.execute(
            "SELECT expression,value_exact FROM catalogue "
            "WHERE id=? AND status='exact' AND unit='arcsecond'",
            (identifier,),
        ).fetchone()
        rows.append(
            dict(name=name, quantity_id=identifier, expression=expression, arcseconds=seconds)
        )
    return rows


def worked_example():
    values = {r["name"]: int(r["arcseconds"]) for r in read(WORKED)}
    variation = values["amplitude"] * math.sin(math.radians(values["doubled_elongation"] / 3600))
    longitude = (
        values["first_equated"] % (30 * 3600)
        - values["eccentricity_term"]
        - values["variation_term"]
        - values["orbit_to_ecliptic"]
    )
    return (
        variation,
        longitude,
        values["log_position"] - longitude,
        values["log_position"] - values["printed_final"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path)
    parser.add_argument("--ephemeris", action="store_true")
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
            write(WORKED, select_worked(db))
    places = read(INPUT)
    if args.ephemeris:
        write(CACHE, cache(places))
    results = list(differences(places, read(CACHE)))
    variation, longitude, difference, printed_difference = worked_example()
    print(
        f"Worked example: {variation:.2f} arcsec variation, {longitude} arcsec "
        f"within Gemini, log minus calculation {difference} arcsec; "
        f"log minus printed longitude {printed_difference} arcsec.",
        file=sys.stderr,
    )
    for field in ("magini", "cyprian", "observed_minus_topocentric"):
        print(
            f"{field} median absolute difference: "
            f"{median(abs(r[field]) for r in results):.2f} arcmin",
            file=sys.stderr,
        )
    writer = csv.DictWriter(sys.stdout, fieldnames=results[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)


if __name__ == "__main__":
    main()
