"""Compare the five historical comets against their JPL Horizons orbit solutions.

Use --refresh to request the observer tables again, --output to save per-epoch
differences. The default compares the two public input CSVs offline.
"""

import argparse
import csv
from collections import defaultdict
from datetime import date
from fractions import Fraction
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

import mars_ephemeris as api
import mars_model as mm

HERE = Path(__file__).resolve().parent
TARGETS = {
    1580: "DES=C/1580 T1;",
    1585: "DES=C/1585 T1;",
    1590: "DES=C/1590 E1;",
    1607: "90000025;",
    1618: "DES=C/1618 W1;",
}
NAMES = {
    1580: "C/1580 T1",
    1585: "C/1585 T1",
    1590: "C/1590 E1",
    1607: "1P/Halley",
    1618: "C/1618 W1",
}
CPH = 12.57  # east longitude, degrees; Copenhagen
CACHE = HERE / "later-comet-ephemeris.csv"
AXES = ("longitude", "latitude", "right_ascension", "declination")
# Horizons record, observation count and data arc of the solution used here.
FITS = {
    1580: ("90001574", "10", "1580-10-11 to 1580-11-12"),
    1585: ("90001576", "28", "1585-10-28 to 1585-11-22"),
    1590: ("90001577", "32", "1590-03-05 to 1590-03-16"),
    1607: ("90000025", "161", "1607-1759"),
    1618: ("90001582", "42", "1618-11-30 to 1619-01-22"),
}


def select(db):
    found = db.execute(
        """SELECT q.id,q.printed_page,c.value_json FROM quantities q
           JOIN quantity_contexts r ON q.id=r.id
           JOIN contexts c USING(context_id,scope_id)
           WHERE ((q.source_id='tycho-oo-13' AND q.printed_page IN (330,331,370,371,387))
               OR (q.source_id='longomontanus-astronomia-danica' AND q.printed_page IN (29,35)))
             AND c.kind='source_observation_context' AND json_extract(c.value_json,'$.study')='later-comets'"""
    )
    places = {}
    for identifier, page, raw in found:
        info = json.loads(raw)
        day = info["julian_calendar_date"]
        head = dict(
            year=int(day[:4]),
            series=info["table_series"],
            printed_page=page,
            julian_date=day,
            local_hour=info["local_civil_hour_exact"],
            clock_id=info.get("source_clock_id", ""),
        )
        locator = info["row_locator_id"]
        if locator not in places:
            cells = {f"{axis}_{field}": "" for axis in AXES for field in ("degrees", "id")}
            places[locator] = head | cells
        row = places[locator]
        axis = info["coordinate"]
        if any(row[k] != v for k, v in head.items()) or axis not in AXES or row[axis + "_id"]:
            raise ValueError("Ambiguous comet table row: " + locator)
        row[axis + "_degrees"] = info["coordinate_degrees_exact"]
        row[axis + "_id"] = identifier
    if not places:
        raise ValueError("Use a catalog containing the reviewed later comet tables.")
    for locator, row in places.items():
        expected = AXES if row["year"] < 1600 else ("longitude", "declination")
        if locator != row["longitude_id"] or any(not row[axis + "_id"] for axis in expected):
            raise ValueError("Incomplete comet table row: " + locator)
    return sorted(
        places.values(),
        key=lambda r: (r["year"], r["series"], r["julian_date"], Fraction(r["local_hour"])),
    )


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def jd(year, day, hour):
    lon = mm.SITE_EAST_LONGITUDE if year < 1600 else CPH
    return round(
        mm.julian_day_number(date.fromisoformat(day))
        - 0.5
        + float(Fraction(hour)) / 24
        - lon / 360,
        7,
    )


def wanted(rows):
    epochs = defaultdict(set)
    for r in rows:
        y = int(r["year"])
        epochs[y].add(jd(y, r["julian_date"], r["local_hour"]))
    for y, day, hour in [
        (1607, "1607-09-18", "77/4"),
        (1618, "1618-12-16", "58/3"),
        (1618, "1618-12-17", "73/12"),
    ]:
        epochs[y].add(jd(y, day, hour))
    return epochs


def requests(rows):
    for year, times in sorted(wanted(rows).items()):
        epochs = sorted(times)
        for i in range(0, len(epochs), api.CHUNK):
            batch = epochs[i : i + api.CHUNK]
            settings = {
                **api.SETTINGS,
                "OBJ_DATA": "'YES'",
                "COMMAND": f"'{TARGETS[year]}'",
                "QUANTITIES": "'2,20,31'",
                "TLIST": "'" + " ".join(f"{t:.7f}" for t in batch) + "'",
            }
            yield year, batch, api.API + "?" + urlencode(settings)


def parse(text, year, epochs):
    record, observations, arc = FITS[year]
    header = re.search(r"^Rec #:(\d+).*?# obs:\s*(\d+)\b", text, re.MULTILINE)
    if not header or header.groups() != (record, observations) or arc not in text:
        raise ValueError("Horizons orbit record or observation arc has changed")
    if not any(
        l.startswith("Target body name:") and NAMES[year] in l for l in text.splitlines()
    ) or not any(
        l.startswith("Center body name: Earth (399)") and "DE441" in l for l in text.splitlines()
    ):
        raise ValueError("Unexpected Horizons target or Earth ephemeris")
    lines = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    if len(lines) != len(epochs):
        raise ValueError("Incomplete Horizons result")
    for epoch, line in zip(epochs, lines, strict=True):
        when, ra, dec, distance, _, lon, lat = api.numbers(line)
        if abs(when - epoch) > 1e-7:
            raise ValueError("Unexpected Horizons time")
        yield dict(
            year=year,
            jd_ut=epoch,
            longitude=lon,
            latitude=lat,
            right_ascension=ra,
            declination=dec,
            distance_au=distance,
        )


def refresh(rows):
    result = []
    for year, epochs, url in requests(rows):
        with urlopen(url, timeout=90) as stream:
            result.extend(parse(stream.read().decode(), year, epochs))
    write(CACHE, result)


def unit(lon, lat):
    a, b = np.radians([lon, lat])
    return np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])


def separation(u, v):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v)), np.dot(u, v))) * 60


def smooth(rows):
    """Withhold each date; interpolate between its two preceding and two following dates."""
    means = {}
    for day in sorted({r["julian_date"] for r in rows}):
        group = [r for r in rows if r["julian_date"] == day]
        means[day] = (
            np.mean([r["jd_ut"] for r in group]),
            np.mean([unit(r["longitude"], r["latitude"]) for r in group], axis=0),
        )
    days = list(means)
    for r in rows:
        i = days.index(r["julian_date"])
        if i < 2 or i + 2 >= len(days):
            continue
        neighbors = [means[days[i + k]] for k in (-2, -1, 1, 2)]
        times = np.array([t - r["jd_ut"] for t, _ in neighbors])
        fit = np.polynomial.polynomial.polyfit(times, np.stack([v for _, v in neighbors]), 3)[0]
        r["interpolation_separation_arcmin"] = separation(unit(r["longitude"], r["latitude"]), fit)


def results(places, cache):
    groups = defaultdict(list)
    for p in places:
        year = int(p["year"])
        t = jd(year, p["julian_date"], p["local_hour"])
        modern = cache[year, t]
        row = dict(
            year=year,
            series=p["series"],
            julian_date=p["julian_date"],
            jd_ut=t,
            longitude_id=p["longitude_id"],
        )
        for k in ("longitude", "latitude", "right_ascension", "declination"):
            raw = p[k + "_degrees"]
            value = float(Fraction(raw)) if raw else None
            if k == "longitude" and year == 1580:
                value -= 17 / 60  # the reduction explicitly prescribed for the globe
            row[k] = value
            row[k + "_minus_orbit_arcmin"] = (
                float(mm.wrapped(value - float(modern[k]))) * 60 if raw else None
            )
        row["sky_separation_arcmin"] = (
            separation(
                unit(row["longitude"], row["latitude"]),
                unit(float(modern["longitude"]), float(modern["latitude"])),
            )
            if row["latitude"] is not None
            else None
        )
        row["interpolation_separation_arcmin"] = None
        groups[year, p["series"]].append(row)
    for (year, _), rows in groups.items():
        if year < 1600:
            smooth(rows)
    return groups


def parallax(cache):
    # Two directions from the printed longitude and latitude on September 18.
    sep = separation(unit(150 + 11 + 57 / 60, 40 + 5 / 60), unit(162, 40 + 4 / 60))
    # Altitude angles and distances printed in the 1607 construction.
    alts = np.radians([20, 25.5])
    shell = np.degrees(np.arcsin(860 / 873 * np.cos(alts)))
    print(
        f"1607 direction difference {sep:.2f} arcmin; shell differential {60 * (shell[0] - shell[1]):.1f} arcmin"
    )
    # The extrema are Longomontanus's two estimates of the daily declination motion.
    observed = 53 + 5 / 6
    remainder = observed - np.array([85, 86]) * 10.75 / 24
    factor = np.cos(np.radians(24 + 25 / 60)) + np.cos(np.radians(80 + 6 / 60))
    radii = factor / np.radians(remainder / 60)
    t1 = jd(1618, "1618-12-16", "58/3")
    t2 = jd(1618, "1618-12-17", "73/12")
    dr = (float(cache[1618, t2]["declination"]) - float(cache[1618, t1]["declination"])) * 60
    modern_pi = (
        np.degrees(np.arcsin(6378.137 / (149597870.7 * float(cache[1618, t1]["distance_au"]))))
        * 3600
    )
    print(
        f"1618 declination remainder {remainder.round(2)} arcmin; inferred radius {radii.round(1)} Earth radii; orbit declination change {dr:.2f} arcmin, horizontal parallax {modern_pi:.1f} arcsec"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument(
        "--select", type=Path, metavar="CATALOG", help="regenerate the historical table"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    values = HERE / "later-comet-places.csv"
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(values, select(db))
    places = read(values)
    if args.refresh:
        refresh(places)
    cache = {(int(r["year"]), float(r["jd_ut"])): r for r in read(CACHE)}
    if set(cache) != {(y, t) for y, times in wanted(places).items() for t in times}:
        raise ValueError("Cached epochs do not match source rows")
    groups = results(places, cache)
    for key, rows in groups.items():
        print(key, len(rows), "rows on", len({r["julian_date"] for r in rows}), "dates")
        for k in (
            "longitude_minus_orbit_arcmin",
            "declination_minus_orbit_arcmin",
            "sky_separation_arcmin",
            "interpolation_separation_arcmin",
        ):
            values = [r[k] for r in rows if r[k] is not None]
            if values:
                print(
                    k,
                    len(values),
                    "median",
                    round(float(np.median(values)), 2),
                    "rms",
                    round(float(np.mean(np.square(values)) ** 0.5), 2),
                    "max abs",
                    round(max(map(abs, values)), 2),
                )
    parallax(cache)
    if args.output:
        write(args.output, [r for rows in groups.values() for r in rows])


if __name__ == "__main__":
    main()
