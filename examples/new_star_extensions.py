"""Kassel's culminations, distances among the reference stars and other printed places.

Run with the public SQLite catalog. --output DIR saves every comparison.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np

import new_star as nova
from new_star_select import BOOK, STARS
from refraction_tables import bennett
from stellar_catalogs import write
from zero_point_select import sign_of


def plate(name):
    if name == "Pole Star":
        return "pole star"
    if name == "extremity of foot of Cassiopeia":
        # Page 346 prints number 6 but names the extremity of the foot, no. 7 on the plate.
        return "7"
    return name.removeprefix("Cassiopeia plate star ")


def mutual(db):
    out = []
    for row in db.execute(
        "SELECT id,printed_page,subject,reference_object,expression,value_exact FROM catalogue "
        "WHERE source_id=? AND printed_page IN (345,346) AND quantity='angular_separation' "
        "AND role='adopted_value' ORDER BY printed_page,subject,reference_object",
        (BOOK,),
    ):
        first, second = (STARS[plate(row[key])][0] for key in ("subject", "reference_object"))
        modern = nova.separation(nova.stars()[first], nova.stars()[second], nova.EPOCH)
        out.append(
            dict(row)
            | dict(
                first_hip=first,
                second_hip=second,
                modern_deg=modern,
                difference_arcsec=float(Fraction(row["value_exact"])) - 3600 * modern,
            )
        )
    return out


def tables(db):
    rows = db.execute(
        "SELECT DISTINCT c.id,c.subject,c.quantity,c.expression,c.value_exact,c.status,"
        "json_extract(x.value_json,'$.attribution_as_stated') AS authority FROM catalogue c "
        "JOIN quantity_contexts q ON c.id=q.id JOIN contexts x USING(context_id) "
        "WHERE c.source_id=? AND c.printed_page=370 AND c.role='historical_input' "
        "AND json_extract(x.value_json,'$.record_type')='source_reference_star_row' "
        "ORDER BY authority,c.subject,c.quantity",
        (BOOK,),
    )
    out = []
    for row in rows:
        key = row["quantity"]
        hip = STARS[plate(row["subject"])][0]
        star = nova.stars()[hip]
        modern = nova.ecliptic(star, nova.EPOCH)
        equatorial = nova.angles(
            nova.base.precession(nova.EPOCH) @ nova.base.star_direction(star, nova.EPOCH)
        )
        value = (
            modern[0]
            if key == "ecliptic_longitude"
            else modern[1]
            if key == "ecliptic_latitude"
            else equatorial[0]
            if key == "right_ascension"
            else equatorial[1]
        )
        historical = None
        if row["status"] == "exact":
            historical = nova.exact(row["value_exact"])
            if key == "ecliptic_longitude":
                sign = sign_of(row["expression"])
                historical = None if sign is None else historical + 30 * sign
        gap = None if historical is None else float(nova.mm.wrapped(historical - value)) * 60
        out.append(dict(row) | dict(hip=hip, modern_deg=value, difference_arcmin=gap))
    return out


def kassel(db):
    rows = db.execute(
        "SELECT c.id,c.printed_page,c.expression,c.value_exact,c.event_id,d.data_json FROM catalogue c "
        "JOIN group_dates g ON c.event_id=g.group_id JOIN dates d ON g.date_id=d.id "
        "WHERE c.source_id=? AND c.printed_page IN (491,492) AND c.subject='New Star of 1572' "
        "AND c.quantity='altitude' AND c.role='recorded_reading'",
        (BOOK,),
    )
    out = []
    for row in rows:
        d = json.loads(row["data_json"])
        day = f"{d['year']:04d}-{d['month']:02d}-{d['day']:02d}"
        az = db.execute(
            "SELECT id,value_exact FROM catalogue WHERE event_id=? AND quantity='azimuth' "
            "AND role='recorded_reading'",
            (row["event_id"],),
        ).fetchall()
        upper = day == "1572-12-26" and len(az) == 1 and nova.exact(az[0]["value_exact"]) == 180
        lower = day in ("1572-12-29", "1573-01-02")
        h = nova.exact(row["value_exact"])
        out.append(
            dict(
                id=row["id"],
                printed_page=row["printed_page"],
                date=day,
                altitude=row["expression"],
                altitude_deg=h,
                azimuth_id=az[0]["id"] if az else "",
                culmination="upper" if upper else "lower" if lower else "",
                refraction_arcsec=float(bennett(h)),
            )
        )
    return sorted(out, key=lambda r: (r["date"], r["id"]))


def observer_fits():
    groups = defaultdict(list)
    for r in nova.read("new-star-series.csv"):
        if r["series"].startswith("Tycho"):
            continue
        groups[r["series"]].append(r)
    out = []
    for group, rs in groups.items():
        if len(rs) < 3:
            continue
        targets = [nova.seen(nova.stars()[r["hip"]], nova.EPOCH) for r in rs]
        origin = nova.seen(nova.REMNANT, nova.EPOCH)
        pos, left, _ = nova.fit(
            [nova.exact(r["distance_arcseconds_exact"]) for r in rs], targets, origin
        )
        east, north = nova.apart(nova.angles(pos), nova.angles(origin))
        out.append(
            dict(
                observer=group,
                distances=len(rs),
                east_arcmin=east / 60,
                north_arcmin=north / 60,
                rms_arcmin=nova.rms(left) / 60,
            )
        )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        data = dict(
            mutual=mutual(db), places=tables(db), kassel=kassel(db), observers=observer_fits()
        )
    print("Counts", {k: len(rs) for k, rs in data.items()})
    for group in ("Cassiopeia", "Pole Star"):
        gaps = [
            r["difference_arcsec"]
            for r in data["mutual"]
            if (r["subject"] == "Pole Star") == (group == "Pole Star")
        ]
        print(group, len(gaps), "median, RMS arcseconds", median(gaps), nova.rms(gaps))
    gaps = defaultdict(list)
    for r in data["places"]:
        if r["difference_arcmin"] is not None:
            gaps[r["authority"], r["quantity"]].append(r["difference_arcmin"])
    for key, ns in gaps.items():
        print(*key, len(ns), "median arcminutes", median(ns))
    (high,) = [r for r in data["kassel"] if r["culmination"] == "upper"]
    for low in [r for r in data["kassel"] if r["culmination"] == "lower"]:
        u, l = high["altitude_deg"], low["altitude_deg"]
        k = np.cos(np.deg2rad(u)) + np.cos(np.deg2rad(l))
        p = (2 * (51 + 16 / 60) - u - l) * 3600 / k
        print(
            low["date"],
            "horizontal parallax in arcminutes, raw, standard air, change per minute of pole height",
            p / 60,
            (p + (high["refraction_arcsec"] + low["refraction_arcsec"]) / k) / 60,
            2 / k,
        )
    for row in data["observers"]:
        print(row)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        for name, rows in data.items():
            write(args.output / f"new-star-extension-{name}.csv", rows)


if __name__ == "__main__":
    main()
