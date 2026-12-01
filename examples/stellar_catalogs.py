"""Compare corresponding rows of Longomontanus's and Tycho's star catalogs.

Run offline for the results. --select CATALOG regenerates the historical inputs.
"""

import argparse
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np

from mars_model import jd_ut, wrapped
from mars_parallax_1587 import J2000, precession
from solar_theory import mean_elements

HERE = Path(__file__).resolve().parent
IDS = HERE / "stellar-catalog-identifications.csv"
PLACES = HERE / "stellar-catalog-places.csv"
HIP = HERE / "stellar-catalog-hipparcos.csv"
EPOCH = jd_ut(date(1600, 12, 31), 12)
QUANTITIES = {
    "ecliptic_longitude": "lon",
    "ecliptic_latitude": "lat",
    "stellar_magnitude_class": "mag",
}


def read(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write(path, rows):
    temp = path.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    temp.replace(path)


def select(db, identities):
    """Select the three preserved quantities for each reviewed row, retaining gaps."""
    out = []
    for r in identities:
        for author in ("longomontanus", "brahe"):
            context = r[author + "_context"]
            if not context:
                continue
            res = dict(
                author=author,
                constellation=r["constellation"],
                ordinal=r["ordinal"],
                context=context,
            )
            fields = {}
            for identifier, kind, expression, normalized in db.execute(
                "SELECT c.id,c.quantity,c.expression,i.normalized_json FROM quantity_contexts q "
                "JOIN catalogue c ON c.id=q.id JOIN interpretations i ON i.quantity_id=c.id "
                "AND i.version=c.version WHERE q.context_id=? AND c.role NOT IN ('printed_correction','editorial_variant')",
                (context,),
            ):
                key = QUANTITIES.get(kind)
                if not key:
                    continue
                if key in fields:
                    raise ValueError(f"Duplicate {kind} at {context}")
                norm = json.loads(normalized)
                number = None
                if norm["status"] == "exact":
                    if key == "lon":
                        number = norm.get("zodiac_longitude_degrees")
                    elif key == "lat" and norm["signed_magnitude"] is not None:
                        number = str(Fraction(norm["signed_magnitude"]) / 3600)
                    elif key == "mag":
                        number = norm["magnitude"]
                fields[key] = (identifier, expression, number if number is not None else "")
            for key in ("lon", "lat", "mag"):
                res[key + "_id"], res[key + "_expression"], res[key] = fields.get(key, ("", "", ""))
            out.append(res)
    if len(out) != 1555 or len({r["context"] for r in out}) != len(out):
        raise ValueError("Incomplete catalog rows")
    return out


def modern_place(row, jd):
    """Carry the Hipparcos tangent-plane motion from epoch 1991.25 to the mean sky of date."""
    a, d = np.deg2rad([float(row["ra_1991"]), float(row["dec_1991"])])
    east = np.array([-np.sin(a), np.cos(a), 0])
    north = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    u = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    years = (jd - J2000) / 365.25 + 8.75
    u += np.deg2rad(years / 3600000) * (float(row["pm_ra"]) * east + float(row["pm_dec"]) * north)
    x, y, z = precession(jd) @ (u / np.linalg.norm(u))
    e = np.deg2rad(mean_elements(jd)[2])
    return (
        float(np.rad2deg(np.arctan2(y * np.cos(e) + z * np.sin(e), x)) % 360),
        float(np.rad2deg(np.arcsin(z * np.cos(e) - y * np.sin(e)))),
        float(np.rad2deg(np.arctan2(y, x)) % 360),
        float(np.rad2deg(np.arcsin(z))),
    )


def results(places, ids, modern):
    places = {r["context"]: r for r in places}
    for row in ids:
        long = places[row["longomontanus_context"]]
        tycho = places.get(row["brahe_context"], {})
        out = {k: row[k] for k in ("constellation", "ordinal", "hip", "identification_flag")}
        for key in ("lon", "lat", "mag"):
            a, b = long[key], tycho.get(key)
            difference = None
            if a and b:
                diff = float(Fraction(a) - Fraction(b))
                difference = (
                    diff if key == "mag" else 60 * (wrapped(diff) if key == "lon" else diff)
                )
            out[key + "_difference"] = difference
        star = modern.get(row["hip"]) if row["identification_flag"] in ("1", "2") else None
        for author, place in (("brahe", tycho), ("longomontanus", long)):
            sep = None
            if star and place.get("lon") and place.get("lat"):
                x, y = np.deg2rad([float(Fraction(place["lon"])), float(Fraction(place["lat"]))])
                a, d = np.deg2rad(star[:2])
                hav = np.sin((d - y) / 2) ** 2 + np.cos(d) * np.cos(y) * np.sin((a - x) / 2) ** 2
                sep = float(np.rad2deg(2 * np.arcsin(np.sqrt(np.clip(hav, 0, 1))))) * 60
            out[author + "_offset_arcmin"] = sep
        out["longomontanus_magnitude"] = long["mag"]
        out["visual_magnitude"] = (
            float(row["visual_magnitude"]) if star and row["visual_magnitude"] else None
        )
        yield out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path)
    parser.add_argument(
        "--hipparcos", action="store_true", help="refresh secure IDs from VizieR I/311/hip2"
    )
    parser.add_argument("--output", type=Path, help="write all differences as CSV")
    args = parser.parse_args()
    identities = read(IDS)
    if args.hipparcos:
        from meridian_stars_catalog import fetch

        numbers = sorted(
            {
                int(r["hip"])
                for r in identities
                if r["hip"] and r["identification_flag"] in ("1", "2")
            }
        )
        positions = {}
        for start in range(0, len(numbers), 40):
            positions.update(fetch(numbers[start : start + 40], allow_missing=True))
        if set(numbers) - set(positions) != {55203}:
            raise ValueError("The Hipparcos coverage changed; review the returned IDs")
        fields = ("hip", "ra_1991", "dec_1991", "pm_ra", "pm_dec")
        write(
            HIP,
            [dict(zip(fields, (key, *positions[key]), strict=True)) for key in sorted(positions)],
        )
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(PLACES, select(db, identities))
    modern = {s["hip"]: modern_place(s, EPOCH) for s in read(HIP)}
    rows = list(results(read(PLACES), identities, modern))
    if args.output:
        write(args.output, rows)
    for key in (
        "lon_difference",
        "lat_difference",
        "mag_difference",
        "brahe_offset_arcmin",
        "longomontanus_offset_arcmin",
    ):
        ns = [r[key] for r in rows if r[key] is not None]
        print(key, len(ns), "median", median(ns), "within one", sum(abs(x) <= 1.000001 for x in ns))
    print(
        "longitude change in arcminutes",
        Counter(
            round(r["lon_difference"], 3) for r in rows if r["lon_difference"] is not None
        ).most_common(8),
    )
    classes = defaultdict(list)
    for r in rows:
        if r["longomontanus_magnitude"] and r["visual_magnitude"] is not None:
            classes[r["longomontanus_magnitude"]].append(r["visual_magnitude"])
    print(
        "magnitude class, number, median V",
        [(k, len(v), median(v)) for k, v in sorted(classes.items())],
    )


if __name__ == "__main__":
    main()
