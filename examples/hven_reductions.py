"""Check Tycho's 1594 altitude corrections with paired Hven stars. All angles
in arcseconds except sight heights in degrees. No planetary ephemeris.
"""

import argparse
from contextlib import closing
import csv
from fractions import Fraction
from math import asin, cos, degrees, radians, sin, sqrt
from pathlib import Path
import sqlite3
from statistics import median

from archive_angles import save
import refraction_parallax as ref

HERE = Path(__file__).resolve().parent
DATES = ("1594-11-29", "1594-12-10")
LOG = "assertion-v11-38747c549cf64407cf2c"
# Initial and final north latitudes corresponding to the two ordered
# longitude pairs in the reviewed worksheets on XII, pp. 347 and 348.
LATITUDES = {
    DATES[0]: ("assertion-v12-bd01d852924fcacfae10", "assertion-v12-3335323065db71f8a8ea"),
    DATES[1]: ("assertion-v12-fc5e3233e29ea376eadf", "assertion-v12-96c4893a358265bb9bcd"),
}


def csv_rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def steps(db):
    """Use only the reviewed before and after identifiers. Check event membership."""
    db.row_factory = sqlite3.Row
    table = HERE.parent / "docs/figures/optical/mars-steps.csv"
    for row in csv_rows(table):
        day = row["date"]
        if day not in DATES:
            continue
        records = db.execute(
            """SELECT id,quantity,value_exact,role,expression FROM catalogue
               WHERE source_id='tycho-oo-12' AND subject='Mars' AND unit='arcsecond'
               AND printed_page=? AND event_id=(SELECT event_id FROM catalogue WHERE id=?)""",
            (int(row["page"]), row["before_id"]),
        ).fetchall()
        by_id = {r["id"]: r for r in records}

        def cell(key, quantity, lookup=by_id):
            r = lookup[key]
            if r["quantity"] != quantity or r["role"] != "reduction":
                raise ValueError(key)
            return int(r["value_exact"])

        lng = [row["before_id"], row["after_id"]]
        lat = LATITUDES[day]
        lon1, lon2 = (cell(k, "ecliptic_longitude") for k in lng)
        lat1, lat2 = (cell(k, "ecliptic_latitude") for k in lat)
        out = dict(
            date=day,
            page=row["page"],
            lon1=lon1,
            lon2=lon2,
            lat1=lat1,
            lat2=lat2,
            longitude_ids=" ".join(lng),
            latitude_ids=" ".join(lat),
        )
        for key, kind in (
            ("height", "altitude"),
            ("air", "refraction_angle"),
            ("parallax", "parallax_angle"),
            ("net", "net_refraction_parallax"),
            ("east", "longitude_correction"),
            ("south", "latitude_correction"),
        ):
            role = "historical_input" if key == "height" else "historical_correction"
            (value,) = [r for r in records if r["quantity"] == kind and r["role"] == role]
            out[key] = int(value["value_exact"])
            out[key + "_id"] = value["id"]
        if out["air"] - out["parallax"] != out["net"]:
            raise ValueError(day)
        out["height"] /= 3600
        yield out


def separation(lat, east, south):
    """Great-circle arc between two ecliptic positions."""
    a, b, x = (radians(v / 3600) for v in (lat, lat - south, east))
    return 7200 * degrees(asin(sqrt(sin((a - b) / 2) ** 2 + cos(a) * cos(b) * sin(x / 2) ** 2)))


def audit(r):
    net, lat, east, south = r["net"], r["lat1"], r["east"], r["south"]
    stated = separation(lat, east, south)
    actual = separation(lat, r["lon2"] - r["lon1"], lat - r["lat2"])
    # Hold the longitude correction fixed and ask which latitude movement
    # would preserve the length. The southward branch applies to both sights.
    low, high = 0, net
    if not separation(lat, east, low) <= net <= separation(lat, east, high):
        raise ValueError("No southward solution in this interval")
    for _ in range(45):
        mid = (low + high) / 2
        if separation(lat, east, mid) < net:
            low = mid
        else:
            high = mid
    return dict(
        **r,
        stated_arc=stated,
        places_arc=actual,
        stated_minus_net=stated - net,
        south_for_exact_arc=(low + high) / 2,
        lon_closure=r["lon2"] - r["lon1"] - east,
        lat_closure=r["lat2"] - lat + south,
        # Linear decomposition at the worksheet's own component ratios.
        air_east=east * r["air"] / net,
        parallax_east=-east * r["parallax"] / net,
        air_south=south * r["air"] / net,
        parallax_south=-south * r["parallax"] / net,
        air_to_hold_net_at_one_twentieth=net + r["parallax"] / 20,
    )


def lift(height, seen_dec, true_dec, pole):
    """Apparent minus true altitude along the bearing of the sight."""
    bearing = ref.rl.azimuth_from_declination(height, seen_dec, pole=pole)
    return 3600 * (height - ref.rl.altitude_from_azimuth(bearing, true_dec, pole=pole))


def bracketing(rows, h, limit=2):
    """Closest readings on each side on one date. No extrapolation."""
    low = [r for r in rows if h - limit <= r["h"] <= h]
    high = [r for r in rows if h <= r["h"] <= h + limit]
    if low and high:
        return max(low, key=lambda r: r["h"]), min(high, key=lambda r: r["h"])
    return None


def matches(db, target_heights):
    inputs = {r["item"]: r for r in csv_rows(HERE / "meridian-stars-inputs.csv")}
    pole = radians(int(inputs["pole_altitude"]["arcseconds_exact"]) / 3600)
    (log_dec,) = db.execute(
        "SELECT value_exact FROM catalogue WHERE id=? AND role='adopted_value' AND subject='Spica' AND quantity='declination'",
        (LOG,),
    ).fetchone()
    anchors = {"log": int(log_dec), "book": int(inputs["spica_declination"]["arcseconds_exact"])}
    src = {r["event_id"]: r for r in ref.sky.read("refraction-logs-spica.csv")}
    by_day = {}
    for s in ref.spica():
        raw = src[s["event"]]
        dec = -float(Fraction(raw["declination_arcseconds_exact"])) / 3600
        by_day.setdefault(s["day"], []).append(
            dict(h=s["height"], dec=dec, ids=raw["altitude_id"] + " " + raw["declination_id"])
        )
    for target, h in target_heights.items():
        for day, rows in by_day.items():
            pair = bracketing(rows, h)
            if not pair:
                continue
            a, b = pair
            w = (h - a["h"]) / (b["h"] - a["h"]) if b["h"] != a["h"] else 0
            record = dict(
                target=target,
                height=h,
                day=day,
                lower=a["h"],
                upper=b["h"],
                lower_ids=a["ids"],
                upper_ids=b["ids"],
            )
            for name, anchor in anchors.items():
                low, high = (lift(r["h"], r["dec"], -anchor / 3600, pole) for r in pair)
                record[name] = low + w * (high - low)
            near = [r for r in rows if abs(r["h"] - h) <= 0.5]
            record["near_ids"] = " ".join(r["ids"] for r in near)
            record["within_half"] = (
                median(lift(r["h"], r["dec"], -anchors["log"] / 3600, pole) for r in near)
                if near
                else None
            )
            yield record


def controls(db, worksheets):
    laws = ref.models()
    north = csv_rows(HERE / "refraction-components.csv")
    groups = {}
    for r in north:
        if r["case"].endswith("reduction 2"):
            groups.setdefault(r["case"].split(",")[0], {})[r["field"]] = r
    pole = int(groups.pop("Pole altitude")["latitude"]["arcseconds"])
    target = {day: r["height"] for day, r in worksheets.items()}
    for star, g in groups.items():
        target[star] = int(g["lower altitude"]["arcseconds"]) / 3600
    pairs = list(matches(db, target))
    summary = []
    for label, h in target.items():
        rows = [r for r in pairs if r["target"] == label]
        above = 0
        if label in groups:
            g = groups[label]
            above = int(g["upper altitude"]["arcseconds"]) / 3600
            observed = (
                int(g["lower altitude"]["arcseconds"])
                - int(g["upper altitude"]["arcseconds"])
                + 180 * 3600
                - 2 * pole
            )
            ids = " ".join(g[k]["id"] for k in ("lower altitude", "upper altitude"))
        else:
            observed = worksheets[label]["air"]
            ids = worksheets[label]["air_id"]
        record = dict(
            target=label,
            height=h,
            upper=above or None,
            worksheet=observed,
            ids=ids,
            mornings=len(rows),
        )
        for key in ("log", "book", "within_half"):
            vals = [r[key] for r in rows if r[key] is not None]
            record[key] = median(vals) if vals else None
        for key in ("Tycho", "Flamsteed", "Bennett"):
            rule = laws[key][0]
            record[key] = rule(h) - (rule(above) if above else 0)
        summary.append(record)
    return pairs, summary


def gradients(pairs, summary):
    """Take two heights on one morning before comparing any other date."""
    by_date = {(r["target"], r["day"]): r for r in pairs}
    benchmarks = {r["target"]: r["worksheet"] for r in summary}
    for first, second in (DATES, ("bright star of Lyra", "head of Medusa")):
        for day in sorted({r["day"] for r in pairs}):
            lo, hi = by_date.get((first, day)), by_date.get((second, day))
            if not lo or not hi:
                continue
            yield dict(
                lower=first,
                higher=second,
                day=day,
                worksheet=benchmarks[first] - benchmarks[second],
                log=lo["log"] - hi["log"],
                book=lo["book"] - hi["book"],
            )


def alternatives(worksheets, summary):
    for row in summary:
        if row["target"] not in worksheets:
            continue
        r = worksheets[row["target"]]
        for key in ("worksheet", "log", "book", "within_half", "Tycho", "Flamsteed", "Bennett"):
            if row[key] is None:
                continue
            for fraction in (1, 0.05):
                net = row[key] - r["parallax"] * fraction
                yield dict(
                    date=r["date"],
                    law=key,
                    fraction=fraction,
                    air=row[key],
                    parallax=r["parallax"] * fraction,
                    net=net,
                    change_net=net - r["net"],
                    change_east=r["east"] * (net / r["net"] - 1),
                    change_south=r["south"] * (net / r["net"] - 1),
                    required_parallax_for_original_net=row[key] - r["net"],
                )


def write(db, out):
    sheets = {r["date"]: r for r in steps(db)}
    if tuple(sheets) != DATES:
        raise ValueError("Missing 1594 worksheet")
    pairs, summary = controls(db, sheets)
    save(out, "hven-reductions-steps", [audit(r) for r in sheets.values()])
    save(out, "hven-reductions-stars", pairs)
    save(out, "hven-reductions-comparison", summary)
    save(out, "hven-reductions-gradients", gradients(pairs, summary))
    save(out, "hven-reductions-trials", alternatives(sheets, summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(
        sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)
    ) as database:
        write(database, args.output)
