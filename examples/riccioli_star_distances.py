"""Compare the two printed distance collections of Riccioli. Run --rows for the entire selection."""

import argparse
import csv
import json
import math
import sqlite3
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

from stellar_catalogs import HIP, IDS, PLACES, modern_place, read, write
from checked_study_context import check_context, has_study_contexts

HERE = Path(__file__).parent
INPUT = HERE / "riccioli-star-distances.csv"
SUPPLEMENT = HERE / "riccioli-star-distances-hipparcos.csv"


def separation(a, b):
    a1, d1 = map(math.radians, a)
    a2, d2 = map(math.radians, b)
    return (
        2
        * math.degrees(
            math.asin(
                min(
                    1,
                    math.sqrt(
                        math.sin((d2 - d1) / 2) ** 2
                        + math.cos(d1) * math.cos(d2) * math.sin((a2 - a1) / 2) ** 2
                    ),
                )
            )
        )
        * 3600
    )


def supplement(inputs):
    from meridian_stars_catalog import fetch

    known = {r["hip"] for r in read(HIP)}
    ids = {
        int(r[k]) for r in inputs for k in ("first_hip", "second_hip") if r[k] and r[k] not in known
    }
    results = fetch(sorted(ids), allow_missing=True)
    if set(results) != ids:
        raise ValueError("Missing Hipparcos positions")
    fields = ("hip", "ra_1991", "dec_1991", "pm_ra", "pm_dec")
    write(SUPPLEMENT, [dict(zip(fields, (hip, *results[hip]), strict=True)) for hip in sorted(ids)])


def compare(inputs, db):
    reviewed = db is not None and has_study_contexts(db)
    catalog = {r["hip"]: r for r in read(HIP) + read(SUPPLEMENT)}
    epochs = {
        year: {
            hip: modern_place(r, 2451545 + (year - 2000) * 365.25)[:2] for hip, r in catalog.items()
        }
        for year in (1600, 1650)
    }
    tcatalog = defaultdict(list)
    places = {r["context"]: r for r in read(PLACES) if r["author"] == "brahe"}
    for r in read(IDS):
        pos = places.get(r["brahe_context"])
        if r["identification_flag"] == "1" and pos and pos["lon"] and pos["lat"]:
            if db:
                for key in ("lon", "lat"):
                    claim = db.execute(
                        "SELECT i.normalized_json FROM catalogue c JOIN interpretations i ON i.quantity_id=c.id AND i.version=c.version WHERE c.id=? AND c.expression=?",
                        (pos[key + "_id"], pos[key + "_expression"]),
                    ).fetchone()
                    if not claim:
                        raise ValueError("Changed Tycho catalog row: " + pos[key + "_id"])
                    norm = json.loads(claim[0])
                    value = (
                        Fraction(norm["zodiac_longitude_degrees"])
                        if key == "lon"
                        else Fraction(norm["signed_magnitude"]) / 3600
                    )
                    if value != Fraction(pos[key]):
                        raise ValueError("Changed Tycho catalog position: " + pos[key + "_id"])
            tcatalog[r["hip"]].append(tuple(float(Fraction(pos[k])) for k in ("lon", "lat")))
    printed = defaultdict(list)
    for r in read(HERE / "star-distances-printed.csv"):
        if db:
            claim = db.execute(
                "SELECT expression,value_exact FROM catalogue WHERE id=?", (r["id"],)
            ).fetchone()
            if (
                not claim
                or claim[0].split() != r["expression"].split()
                or claim[1] != r["separation_arcseconds_exact"]
            ):
                raise ValueError("Changed directly printed distance: " + r["id"])
        key = tuple(sorted((r["first_hip"], r["second_hip"])))
        printed[key].append((r["id"], float(Fraction(r["separation_arcseconds_exact"]))))
    for r in inputs:
        if db:
            check = db.execute(
                "select printed_page,subject,reference_object,role,expression,status,value_exact from catalogue where id=?",
                (r["id"],),
            ).fetchone()
            if check != (
                int(r["page"]),
                r["first"] or None,
                r["second"] or None,
                r["role"],
                r["expression"],
                r["status"],
                r["value_arcseconds"] or None,
            ):
                raise ValueError("Changed input " + r["id"])
            if reviewed:
                expected = {
                    "first_label": r["first"],
                    "second_label": r["second"],
                    "first_hip": r["first_hip"],
                    "second_hip": r["second_hip"],
                    "source_rubric": r["rubric"],
                }
                check_context(
                    db,
                    r["id"],
                    "riccioli-stellar-distances",
                    expected,
                    optional=not r["first_hip"] and not r["second_hip"],
                )
        one, two = r["first_hip"], r["second_hip"]
        value = float(Fraction(r["value_arcseconds"])) if r["value_arcseconds"] else None
        delta = {
            "modern_1600_arcmin": None,
            "modern_1650_arcmin": None,
            "tycho_catalog_arcmin": None,
            "tycho_direct_ids": "",
            "tycho_direct_residuals_arcmin": "",
        }
        if one and two and value is not None:
            for year, positions in epochs.items():
                delta[f"modern_{year}_arcmin"] = (
                    value - separation(positions[one], positions[two])
                ) / 60
            if len(tcatalog[one]) == len(tcatalog[two]) == 1:
                delta["tycho_catalog_arcmin"] = (
                    value - separation(tcatalog[one][0], tcatalog[two][0])
                ) / 60
            direct = printed[tuple(sorted((one, two)))]
            delta["tycho_direct_ids"] = " | ".join(i for i, _ in direct)
            delta["tycho_direct_residuals_arcmin"] = " | ".join(
                f"{(value - x) / 60:.4f}" for _, x in direct
            )
        yield {**r, **delta}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--hipparcos", action="store_true")
    args = parser.parse_args()
    rows = read(INPUT)
    if args.hipparcos:
        supplement(rows)
    db = (
        sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)
        if args.catalog
        else None
    )
    try:
        allrows = list(compare(rows, db))
    finally:
        if db:
            db.close()
    if args.rows:
        w = csv.DictWriter(sys.stdout, fieldnames=allrows[0])
        w.writeheader()
        w.writerows(allrows)
        return
    for source in sorted({r["source_id"] for r in allrows}):
        book = [r for r in allrows if r["source_id"] == source]
        fit = [r for r in book if r["modern_1650_arcmin"] is not None]
        print(
            source,
            len(fit),
            "/",
            len(book),
            "matched",
            len({tuple(sorted((r["first_hip"], r["second_hip"]))) for r in fit}),
            "different pairs",
        )
        groups = defaultdict(list)
        for r in fit:
            groups[r["role"]].append(r["modern_1650_arcmin"])
        for role, v in sorted(groups.items()):
            print(
                role,
                len(v),
                f"median signed {median(v):+.2f}′, median absolute {median(map(abs, v)):.2f}′",
            )
        tc = [r["tycho_catalog_arcmin"] for r in fit if r["tycho_catalog_arcmin"] is not None]
        direct = [r for r in fit if r["tycho_direct_ids"]]
        print(
            "Tycho catalog",
            len(tc),
            f"median absolute {median(map(abs, tc)):.2f}′; direct printed pair available",
            len(direct),
        )
        print(
            "largest era difference",
            f"{max(abs(r['modern_1600_arcmin'] - r['modern_1650_arcmin']) for r in fit):.2f}′",
        )


if __name__ == "__main__":
    main()
