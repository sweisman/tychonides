"""Prepare the 1595 explorer from the published comparisons and their catalog citations."""

import argparse
import csv
import json
import sqlite3
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from mars_select import clean

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs" / "figures"
OUTPUT = FIGURES / "mars-explorer.json"


def read(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def dataset(db):
    release = json.loads(
        db.execute("SELECT value_json FROM metadata WHERE key='release_id'").fetchone()[0]
    )
    pages = {}
    premises = {}
    clocks = {}
    distances, longitudes, steps = [], [], []
    declinations = {}

    def evidence(key):
        row = db.execute(
            "SELECT printed_page,source_page_url,expression,role,value_exact FROM catalogue "
            "WHERE id=? AND source_id='tycho-oo-12'",
            (key,),
        ).fetchone()
        if not row or not row[1]:
            raise ValueError(f"Missing volume XII citation for {key}")
        page, url, expression, role, exact = row
        if pages.setdefault(str(page), url) != url:
            raise ValueError(f"Conflicting printed page links for {page}")
        return {
            "id": key,
            "page": str(page),
            "reading": clean(expression),
            "role": role,
            "exact": exact,
        }

    for r in read(FIGURES / "mars-1595-measurement-comparisons.csv"):
        item = evidence(r["id"])
        if item["exact"] != r["arcseconds"]:
            raise ValueError(f"Distance mismatch for {r['id']}")
        for clock in (r["clock_id"], r["corrected_clock_id"]):
            if clock and clock not in clocks:
                clocks[clock] = evidence(clock)
        distances.append(
            item
            | {
                "date": r["julian_date"],
                "star": "Aldebaran" if r["hip"] == "21421" else r["reference"],
                "printed_star": r["reference"],
                "hip": r["hip"],
                "clock": r["clock_expression"],
                "clock_id": r["clock_id"],
                "corrected_clock": r["corrected_clock_expression"],
                "corrected_clock_id": r["corrected_clock_id"],
                "daypart": r["daypart"],
                "seconds_from_noon": r["seconds_from_noon"],
                "instrument": r["instrument"],
                "qualification": r["qualification"],
                "cases": r["longitude_series_ids"].split(),
                "jd_ut": r["jd_ut"],
                "computed": r["computed_refracted_arcsec"],
                "difference": r["measured_minus_computed_arcmin"],
            }
        )

    tracks = {r["longitude_id"]: r for r in read(FIGURES / "mars-1595-results.csv")}
    for r in read(FIGURES / "mars-1595-measurement-trace.csv"):
        item = evidence(r["longitude_id"])
        track = tracks.pop(item["id"])
        longitudes.append(
            item
            | {
                "date": r["julian_date"],
                "degrees": r["longitude_degrees_exact"],
                "kind": r["result_kind"],
                "method": r["instruments_or_method"],
                "site": r["site"],
                "hours": r["source_hours"],
                "corrections": r["corrections"],
                "relation": r["link_to_readings"],
                "operands": r["worksheet_distance_ids"].split(),
                "check_ids": r["independent_check_ids"].split(),
                "repeat": r["explicit_repeated_reading_id"],
                "computed": track["de441_longitude_degrees"],
                "difference": track["de441_minus_log_arcmin"],
                "time_basis": track["time_basis"],
                "jd_ut": track["jd_ut"],
            }
        )
    if tracks:
        raise ValueError("The explorer is missing longitude cases")
    dates = {r["id"]: r["date"] for r in longitudes}
    for r in read(HERE / "mars-1595-measurement-worksheet.csv"):
        key = r["quantity_id"]
        if key not in premises:
            item = evidence(key)
            if item["exact"] != r["value_exact"]:
                raise ValueError(f"Worksheet value mismatch for {key}")
            premises[key] = item | {
                "label": r["reference_object"] or r["subject"],
                "quantity": r["quantity"],
            }
        if r["subject"] == "Mars" and r["quantity"] == "declination":
            date = dates[r["longitude_id"]]
            item = declinations.setdefault(
                key,
                premises[key]
                | {"date": date, "degrees": float(Fraction(r["value_exact"]) / 3600), "cases": []},
            )
            if item["date"] != date or "south" in item["reading"].lower():
                raise ValueError(f"Recheck date or hemisphere for declination {key}")
            if r["longitude_id"] not in item["cases"]:
                item["cases"].append(r["longitude_id"])
    for r in read(FIGURES / "mars-1595-measurement-reconstructions.csv"):
        steps.append(
            {
                "case": r["longitude_id"],
                "step": r["step"],
                "quantity": r["quantity"],
                "basis": r["comparison_basis"],
                "computed": r["computed_degrees"],
                "printed": r["printed_degrees"],
                "difference": r["computed_minus_printed_arcsec"],
                "inputs": r["input_ids"].split(),
            }
        )
    ids = set(premises) | {r["id"] for r in distances + longitudes}
    if any(key not in ids for step in steps for key in step["inputs"]):
        raise ValueError("Unresolved worksheet input")
    return {
        "release": release,
        "pages": pages,
        "distances": distances,
        "longitudes": longitudes,
        "declinations": list(declinations.values()),
        "premises": premises,
        "clocks": clocks,
        "steps": steps,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = dataset(db)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
