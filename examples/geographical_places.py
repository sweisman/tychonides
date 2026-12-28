"""Compare the 184 geographical and meridian-time entries in Astronomia Danica."""

import argparse
import re
import sqlite3
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

from danica_readings import reading
from lunar_inequalities import read, write

HERE = Path(__file__).resolve().parent
INPUT = HERE / "geographical-places-inputs.csv"
IDENTITIES = HERE / "geographical-places-identities.csv"
OUTPUT = HERE.parent / "docs/figures"
COPENHAGEN = "HAFNIA Dan. [Copenhagen]"
QUANTITIES = {
    "geographical_longitude": ("longitude", "arcsecond"),
    "geographical_latitude": ("latitude", "arcsecond"),
    "meridian_time_difference": ("time", "second_of_time"),
}
REGIONS = {
    "Western Europe": "AT BE CH DE FR LU NL",
    "Northern Europe": "DK GB IS NO SE",
    "Southern Europe": "ES IT PT",
    "Eastern Europe": "CZ HU PL RU SK",
    "Northern Africa": "EG",
    "Western Asia": "IQ",
}


def select(db):
    places = defaultdict(dict)
    for identifier, page, quantity, unit, value, expression, native, indicator in db.execute("""
        SELECT c.id,c.printed_page,c.quantity,c.unit,c.value_exact,c.expression,
               json_extract(s.value_json,'$.native_place'),
               json_extract(s.value_json,'$.native_unlabelled_indicator')
          FROM catalogue c JOIN quantity_contexts q ON c.id=q.id
          JOIN contexts s USING(context_id,scope_id)
         WHERE c.source_id='longomontanus-astronomia-danica'
           AND c.printed_page IN (199,200)
           AND c.quantity IN ('geographical_longitude','geographical_latitude','meridian_time_difference')
           AND json_extract(s.value_json,'$.native_place') IS NOT NULL
        """):
        field, expected = QUANTITIES[quantity]
        native = re.sub(r"\[\^ed\d+\]", "", native)
        if native == "Morsburg [Moersburg]" and page == 200:
            native = "Morsburg [Merseburg]"
        if field == "latitude" and native == "Morsburg [Merseburg]":
            expression, value = reading(
                identifier, expression, value, page, native, "historical_input"
            )
        row = places[native]
        if unit != expected or field in row or indicator not in {"S", "A", "O"}:
            raise ValueError(f"Unexpected column or unit for {native}")
        if row and (row["indicator"], row["page"]) != (indicator, page):
            raise ValueError(f"Mixed source rows for {native}")
        row.update(native_place=native, page=page, indicator=indicator)
        row[field] = value
        row[field + "_id"] = identifier
        if field == "latitude":
            row["latitude_expression"] = expression
    if len(places) != 184 or any(len(row) != 10 for row in places.values()):
        raise ValueError("Expected three catalog quantities for each of 184 places")
    fields = [
        "native_place",
        "page",
        "indicator",
        "longitude",
        "longitude_id",
        "latitude",
        "latitude_id",
        "latitude_expression",
        "time",
        "time_id",
    ]
    return [{k: row[k] for k in fields} for _, row in sorted(places.items())]


def calculate(records, crosswalk):
    entries = {row["native_place"]: row for row in records}
    modern = {row["native_place"]: row for row in crosswalk}
    if entries.keys() != modern.keys() or len(modern) != len(crosswalk):
        raise ValueError(f"Inconsistent place names: {entries.keys() ^ modern.keys()}")
    reference = Fraction(entries[COPENHAGEN]["longitude"])
    greenwich = float(modern[COPENHAGEN]["longitude"])
    countries = {code: region for region, codes in REGIONS.items() for code in codes.split()}
    rows, regional = [], defaultdict(list)
    for name, r in entries.items():
        site = modern[name]
        longitude = (Fraction(r["longitude"]) - reference) / 3600
        disputed = not r["latitude"]
        if disputed:
            if r["latitude_expression"] != "59 [recte: 39?] | 12":
                raise ValueError(f"Unreviewed latitude variant: {name}")
            latitude = Fraction(59 * 60 + 12, 60)
        else:
            latitude = Fraction(r["latitude"]) / 3600
        time = Fraction(r["time"]) * {"A": 1, "O": 0, "S": -1}[r["indicator"]]
        if r["indicator"] == "O" and Fraction(r["time"]):
            raise ValueError(f"Nonzero interval on the reference meridian: {name}")
        out = dict(
            native_place=name,
            identification=site["identification"],
            basis=site["basis"],
            longitude_from_copenhagen_deg=round(float(longitude), 5),
            historical_latitude_deg=round(float(latitude), 5),
            signed_time_seconds=str(time),
            time_minus_longitude_conversion_seconds=str(time - 240 * longitude),
            region="",
            modern_from_copenhagen_deg="",
            longitude_difference_arcmin="",
            latitude_difference_arcmin="",
            alternate_latitude_difference_arcmin="",
            time_minus_modern_seconds="",
        )
        if site["latitude"]:
            relative = float(site["longitude"]) - greenwich
            dlon = 60 * (float(longitude) - relative)
            dlat = 60 * (float(latitude) - float(site["latitude"]))
            region = countries[site["modern_country"]]
            out.update(
                region=region,
                modern_from_copenhagen_deg=round(relative, 5),
                longitude_difference_arcmin=round(dlon, 2),
                latitude_difference_arcmin=round(dlat, 2),
                time_minus_modern_seconds=round(float(time) - 240 * relative, 1),
            )
            if disputed:
                out["alternate_latitude_difference_arcmin"] = round(dlat - 20 * 60, 2)
            if name != COPENHAGEN and not site["basis"].startswith("conditional"):
                regional[region].append((abs(dlon), abs(dlat)))
        rows.append(out)
    summary = [
        dict(
            region=name,
            places=len(values),
            median_absolute_relative_longitude_arcmin=round(median(x for x, _ in values), 2),
            median_absolute_latitude_arcmin=round(median(y for _, y in values), 2),
        )
        for name, values in sorted(regional.items())
    ]
    return rows, summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
    rows, regions = calculate(read(INPUT), read(IDENTITIES))
    write(OUTPUT / "geographical-places.csv", rows)
    write(OUTPUT / "geographical-regions.csv", regions)
