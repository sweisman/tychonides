"""Compare reviewed 1589 sextant distances, meridian altitudes and instrument declinations."""

import argparse
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import median

import meridian_stars as meridian
import new_star
from mars_model import jd_ut
from stellar_catalogs import HERE, HIP, read, write
from zero_point_extensions import hip_j2000

BINARY = {"32349", "37279", "36850"}


def angles(r):
    return float(Fraction(r["arcseconds"])) / 3600


def campaign(places):
    for row in read(HERE / "star-distances-campaign.csv"):
        first, second = row["hip"], row["reference_hip"]
        modern = None
        if (
            row["flag"] in ("1", "2")
            and row["reference_flag"] in ("1", "2")
            and first in places
            and second in places
            and not {first, second} & BINARY
        ):
            modern = new_star.separation(
                places[first], places[second], jd_ut(date.fromisoformat(row["day"]), 12)
            )
        yield dict(
            row,
            modern_deg=modern,
            difference_arcmin=None if modern is None else (angles(row) - modern) * 60,
        )


def meridians(places):
    for row in read(HERE / "meridian-stars-reviewed.csv"):
        hip = row["hip"]
        seen = angles(row)
        gap = dec_mod = dec_from_alt = None
        if row["date"] and row["site"] == "Hven" and hip in places and hip not in BINARY:
            jd = jd_ut(date.fromisoformat(row["date"]), 12)
            dec_mod = meridian.declination(places[hip], jd)
            if row["kind"] == "altitude":
                # A circumpolar star has two visible crossings. Magnitude of
                # the reported altitude cannot establish which one was meant.
                crossing = row["culmination"] or (
                    "upper" if meridian.crossing(dec_mod, "lower")[1] < 0 else ""
                )
                if not crossing:
                    yield dict(
                        row,
                        modern_declination=dec_mod,
                        declination_from_altitude=None,
                        difference_arcmin=None,
                    )
                    continue
                side, h = meridian.crossing(dec_mod, crossing)
                true = seen - meridian.modern_refraction(seen) / 3600
                gap = (true - h) * 60
                # Observed altitude converted back to a declination at the nominal site.
                dec_from_alt = dec_mod + (true - h) * (1 if side != "north" else -1)
            else:
                # The signs can be implicit. Preserve the comparison of magnitudes.
                gap = (seen - abs(dec_mod)) * 60
        yield dict(
            row,
            modern_declination=dec_mod,
            declination_from_altitude=dec_from_alt,
            difference_arcmin=gap,
        )


def verify(db, rows):
    for row in rows:
        q = db.execute(
            "SELECT status,value_exact FROM catalogue WHERE id=?", (row["id"],)
        ).fetchone()
        if not q or q != ("exact", row["arcseconds"]):
            raise ValueError(f"Historical input changed for {row['id']}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    places = {r["hip"]: hip_j2000(r) for r in read(HIP)}
    distances = list(campaign(places))
    heights = list(meridians(places))
    tests = read(HERE / "star-distances-standard.csv")
    for row in tests:
        modern = new_star.separation(
            places["21421"], places["9884"], jd_ut(date.fromisoformat(row["day"]), 12)
        )
        row["modern_deg"] = modern
        row["difference_arcsec"] = (
            float(Fraction(row["arcseconds"])) - 3600 * modern if row["arcseconds"] else None
        )
    if args.catalog:
        with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
            verify(db, distances + heights)
            verify(db, [r for r in tests if r["arcseconds"]])
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        write(args.output / "star-distances-campaign.csv", distances)
        write(args.output / "meridian-stars-reviewed.csv", heights)
        write(args.output / "star-distances-standard.csv", tests)
    for label, rows, groupers in [
        ("campaign", distances, ("figure", "instrument")),
        ("meridian", heights, ("kind", "instrument", "year")),
    ]:
        found = [r for r in rows if r["difference_arcmin"] is not None]
        print(
            label,
            len(rows),
            len(found),
            "all median arcmin",
            median(r["difference_arcmin"] for r in found),
        )
        for group in groupers:
            groups = defaultdict(list)
            for r in found:
                k = r["date"][:4] if group == "year" else r[group] or "unstated"
                kind = r.get("kind", "distance")
                groups[k, kind].append(r["difference_arcmin"])
            print(group, {k: (len(v), round(median(v), 2)) for k, v in sorted(groups.items())})
    paired = defaultdict(lambda: defaultdict(list))
    for row in heights:
        if row["difference_arcmin"] is None:
            continue
        key = (row["hip"], row["date"])
        if row["kind"] == "altitude":
            paired[key]["from_alt"].append(abs(row["declination_from_altitude"]))
        elif row["instrument"] == "armillae":
            paired[key]["arms"].append(angles(row))
    pairs = [
        60 * (median(v["arms"]) - median(v["from_alt"]))
        for v in paired.values()
        if v["arms"] and v["from_alt"]
    ]
    print(
        "same star/day armillae minus altitude |declination|",
        len(pairs),
        "median arcmin",
        median(pairs),
    )
    print(
        "meridian comparison new vs earlier sample",
        Counter(
            (r["kind"], r["previously_selected"])
            for r in heights
            if r["difference_arcmin"] is not None
        ),
    )


if __name__ == "__main__":
    main()
