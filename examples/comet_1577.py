"""Reconstruct the 1577 comet's within-evening distance test from the catalog.

Pass --catalog DATABASE to regenerate the input CSV. With no arguments the
analysis reads that CSV and the project's Hipparcos reference stars offline.
"""

import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

import numpy as np

import mars_parallax_1587 as geometry

HERE = Path(__file__).resolve().parent
INPUT = HERE / "comet-1577-distances.csv"
MOUTH = "mouth of Pegasus"
VULTURE = "bright star of the Vulture"
HAND = "the hand of Antinous"
SHOULDER = "the left shoulder of Aquarius"
SCHEAT = "Scheat of Pegasus"
NIGHT = "1577-11-23"
FIELDS = (
    "id",
    "printed_page",
    "julian_date",
    "star",
    "instrument",
    "separation_arcsec",
    "clock_id",
    "clock_seconds",
)
QUERY = """
SELECT c.id, c.printed_page, d.data_json, c.reference_object, cx.value_json,
       c.value_exact, t.id, t.value_exact
FROM contexts cx JOIN quantity_contexts qc USING(context_id,scope_id)
JOIN catalogue c ON c.id=qc.id
JOIN catalogue t ON t.id=json_extract(cx.value_json,'$.clock_quantity_id')
JOIN quantity_dates qd ON qd.quantity_id=c.id JOIN dates d ON d.id=qd.date_id
WHERE cx.source_id='tycho-oo-13'
  AND json_extract(cx.value_json,'$.review')='reviewed_timed_reading'
  AND c.subject='comet' AND c.quantity='angular_separation'
  AND c.status='exact' AND c.unit='arcsecond' AND c.role='recorded_reading'
  AND c.printed_page BETWEEN 288 AND 304
  AND t.unit='second_of_time' AND t.status='exact'
"""


def select(db):
    """Use the reviewed clock link, printed date and reference object of each reading."""
    records = []
    for id_, page, date_json, star, context, arc, clock, seconds in db.execute(QUERY):
        date = json.loads(date_json)
        day = "{year:04}-{month:02}-{day:02}".format(**date)
        if day in ("1577-11-21", NIGHT, "1577-11-25"):
            if star not in (MOUTH, VULTURE, HAND, SHOULDER):
                continue
        elif day in ("1577-12-13", "1577-12-31", "1578-01-02"):
            if star != SCHEAT:
                continue
        else:
            continue
        note = json.loads(context)["basis"]["statement"]
        instrument = next((s for s in ("sextant", "radius") if f"with the {s}." in note), "")
        records.append(
            dict(zip(FIELDS, (id_, page, day, star, instrument, arc, clock, seconds), strict=True))
        )
    return sorted(records, key=lambda r: (r["julian_date"], Fraction(r["clock_seconds"]), r["id"]))


def series(rows, date, star, instrument=None):
    return sorted(
        (
            r
            for r in rows
            if r["julian_date"] == date
            and r["star"] == star
            and (instrument is None or r["instrument"] == instrument)
        ),
        key=lambda r: Fraction(r["clock_seconds"]),
    )


def value(row):
    return float(Fraction(row["separation_arcsec"]) / 60)


def hour(row):
    return float(Fraction(row["clock_seconds"]) / 3600)


def comet_directions(star, other, radius, second_radius):
    """Both intersections of the circles given by the two stellar distances."""
    normals = np.vstack((star, other))
    cosines = np.cos(np.deg2rad([radius / 60, second_radius / 60]))
    foot = normals.T @ np.linalg.solve(normals @ normals.T, cosines)
    axis = np.cross(star, other)
    axis /= np.linalg.norm(axis)
    height = np.sqrt(1 - foot @ foot)
    return (foot + height * axis, foot - height * axis)


def sensitivity(rows, peg, rate, clock_offset=0):
    first, last = peg[0], peg[-1]
    start, end = [
        geometry.instant(dict(row, clock_origin="noon")) + clock_offset / 1440
        for row in (first, last)
    ]
    stars = {
        r["hip"]: geometry.of_date(geometry.star_direction(r, start), start)
        for r in geometry.read("meridian-stars-catalog.csv")
        if r["hip"] in ("107315", "97649", "106278")
    }
    enif, altair = stars["107315"], stars["97649"]
    vulture = series(rows, NIGHT, VULTURE, "sextant")[0]
    zeniths = [geometry.zenith(jd) for jd in (start, end)]
    # The two stellar distances were taken seven minutes apart. Hold the initial direction
    # fixed over this short interval, and give both geometrical branches in the output.
    candidates = comet_directions(enif, altair, value(first), value(vulture))
    length = hour(last) - hour(first)
    change = value(last) - value(first)
    for branch in candidates:
        towards = enif - (enif @ branch) * branch
        towards /= np.linalg.norm(towards)
        shoulder = series(rows, NIGHT, SHOULDER)[0]
        travel = np.deg2rad(rate * (hour(shoulder) - hour(first)) / 60)
        check = branch * np.cos(travel) + towards * np.sin(travel)
        shoulder_difference = geometry.angle(check, stars["106278"]) / 3600 - value(shoulder) / 60
        motion = np.deg2rad(rate * length / 60)
        directions = [branch, branch * np.cos(motion) + towards * np.sin(motion)]
        factors, air, heights = [], [], []
        for d, up in zip(directions, zeniths, strict=True):
            # Derivative of angular distance to a fixed star for a unit
            # horizontal parallax. The diagonal (rad/rad) also applies to arcmin.
            tangent = enif - (enif @ d) * d
            factors.append(up @ (tangent / np.linalg.norm(tangent)))
            heights.append(float(np.rad2deg(np.arcsin(up @ d))))
            if min(up @ d, up @ enif) <= 0:
                air.append(float("nan"))
            else:
                air.append(
                    (
                        geometry.angle(
                            geometry.raised(d, up, geometry.STANDARD),
                            geometry.raised(enif, up, geometry.STANDARD),
                        )
                        - geometry.angle(d, enif)
                    )
                    / 60
                )
        delta_factor = factors[1] - factors[0]
        residual = change + rate * length
        yield (
            heights,
            shoulder_difference,
            delta_factor,
            residual / delta_factor,
            (residual - (air[1] - air[0])) / delta_factor,
        )


def study(rows):
    peg = series(rows, NIGHT, MOUTH, "sextant")
    if len(peg) != 5:
        raise ValueError("The printed sextant series has five distances to the mouth of Pegasus")
    earlier = series(rows, "1577-11-21", MOUTH)[0]
    later = series(rows, "1577-11-25", MOUTH)[0]
    rate = (value(earlier) - value(later)) / (96 + hour(later) - hour(earlier))
    print(f"November 21–25 mean closing rate {rate:.3f} arcmin/hour")
    for star, instrument, sign in (
        (MOUTH, "sextant", -1),
        (MOUTH, "radius", -1),
        (HAND, "sextant", 1),
    ):
        records = series(rows, NIGHT, star, instrument)
        first, last = records[0], records[-1]
        elapsed, moved = hour(last) - hour(first), sign * (value(last) - value(first))
        print(
            star,
            instrument,
            f"{elapsed * 60:.0f} min, advance {moved:.0f} arcmin; deficits",
            *(f"{r * elapsed - moved:.2f}" for r in (7.5, 5, rate)),
        )
    for r in (7.5, 5, rate):
        for shift in (-10, 0, 10):
            for heights, shoulder, factor, no_air, air in sensitivity(rows, peg, r, shift):
                print(
                    f"{r:.3f}/h clock {shift:+d} min, alt {heights[0]:.1f} to {heights[1]:.1f}, "
                    f"third-star difference {shoulder:+.2f} deg, factor {factor:+.3f}, "
                    f"horizontal parallax {no_air:+.1f} / {air:+.1f} arcmin"
                )
    # The separately printed 21° 4′ on p. 292 is an alternative to 20° 58′
    # (assertion-v13-aa9ff2712014ac3a6e32), not a sixth sextant reading.
    alternate = [dict(peg[0], separation_arcsec=(21 * 60 + 4) * 60), *peg[1:]]
    values = []
    for selected in (peg, alternate):
        for shift in (-10, 0, 10):
            for _heights, third, _factor, no_air, air in sensitivity(rows, selected, 5, shift):
                if abs(third) < 1:
                    values.extend([no_air, air])
                    if shift == 0:
                        print(
                            f"First distance {value(selected[0]) / 60:.4f}°, corrected rate, "
                            f"horizontal parallax {no_air:+.1f} / {air:+.1f} arcmin"
                        )
    print(f"Signed sensitivity range {min(values):+.1f} to {max(values):+.1f} arcmin")
    for day in ("1577-12-13", "1577-12-31", "1578-01-02"):
        records = series(rows, day, SCHEAT)
        if day == "1577-12-13":
            # The edition brackets the last five rows as the sextant series.
            records = [r for r in records if hour(r) >= 7 + 40 / 60]
        first, last = records[0], records[-1]
        print(
            day,
            len(records),
            f"{60 * (hour(last) - hour(first)):.0f} min, "
            f"closing distance {value(first) - value(last):.0f} arcmin",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    if args.catalog:
        with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
            rows = select(db)
        study(rows)
        with INPUT.open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    else:
        with INPUT.open(encoding="utf-8", newline="") as source:
            study(list(csv.DictReader(source)))
