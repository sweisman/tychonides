"""Build the Mars explorer from the released catalog and the published study inputs."""

import argparse
import csv
import json
import math
import sqlite3
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from mars_select import clean
from mars_explorer_parallax import parallax_dataset

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs" / "figures"
OUTPUT = FIGURES / "mars-explorer.json"
LOG_ALONE = ("readings", "blocks", "summary")


def read(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def sky_field(distances):
    """The 1595 reference field at opposition and the daily anchored Keplerian path."""
    from mars_1595_measurements import STARS, sky_model
    from mars_model import load_oppositions, models
    from mars_opposition_reductions import ecliptic
    from mars_parallax_1587 import of_date, star_direction
    from solar_theory import mean_elements

    opposition = load_oppositions()["VIII"]
    jd = opposition.jd
    stars = sky_model().stars
    obliquity = mean_elements(jd)[2]
    field = []
    for hip, name in sorted({(r["hip"], r["star"]) for r in distances}):
        x, y, z = of_date(star_direction(stars[hip], jd), jd)
        lon, lat = ecliptic(math.degrees(math.atan2(y, x)), math.degrees(math.asin(z)), obliquity)
        field.append(
            dict(hip=hip, name=name, code=STARS[name][0], lon=round(lon, 6), lat=round(lat, 6))
        )
    days = range(-57, 57)
    track = models(days, opposition)[-1]
    path = [
        dict(jd=round(jd + day, 6), lon=round(float(lon), 6), lat=round(float(lat), 6))
        for day, lon, lat in zip(days, track.longitude, track.latitude, strict=True)
    ]
    return dict(star_jd=round(jd, 6), stars=field, path=path)


def orbital_geometry(longitudes):
    """Trails and sight lines in the native plane of each published construction."""
    from mars_model import load_oppositions, models

    opposition = load_oppositions()["VIII"]
    days = list(range(-140, 161, 3))
    offsets = days + [float(r["jd_ut"]) - opposition.jd for r in longitudes]
    result = {}
    for track in models(offsets, opposition):
        points = []
        for earth, mars, guide in zip(track.earth, track.mars, track.guide, strict=True):
            points.append(
                [round(float(v), 8) for z in (earth, mars, guide) for v in (z.real, z.imag)]
            )
        result[track.key] = dict(
            name=track.name,
            guide="Epicycle center" if track.key == "ptolemaic" else "Sun",
            trail=points[: len(days)],
            epochs={r["id"]: p for r, p in zip(longitudes, points[len(days) :], strict=True)},
        )
    return dict(trail_jd=[round(opposition.jd + d, 6) for d in days], models=result)


def campaigns(db, cases):
    from mars_model import KEYS

    dated = read(FIGURES / "mars-oppositions-summary.csv")
    result = {
        r["opposition"]: dict(date=r["opposition_date"], reductions=[], predictions=[])
        for r in dated
    }
    raw = {r["longitude_id"]: r for r in read(HERE / "mars-observations.csv")}
    printed = {r["longitude_id"]: r for r in read(HERE / "mars-predictions.csv")}
    tenth = {
        r["longitude_id"]: r
        for r in read(FIGURES / "mars-1600.csv")
        if r["scenario"] == "source reading"
    }
    tables = {r["prediction_id"]: r for r in read(FIGURES / "mars-1600-predictions.csv")}
    derived = {case["id"] for case in cases if case["kind"] == "computed opposition"}

    def citation(item):
        key = item["longitude_id"]
        source, page, url, role = db.execute(
            "SELECT source_id,printed_page,source_page_url,role FROM catalogue WHERE id=?", (key,)
        ).fetchone()
        if (source, str(page)) != (item["source_id"], item["printed_page"]) or not url:
            raise ValueError(f"Missing or mismatched catalog citation for {key}")
        return dict(
            id=key,
            source=source,
            page=str(page),
            url=url,
            role=role,
            reading=clean(item["longitude_expression"]),
            degrees=item["longitude_degrees_exact"],
        )

    for r in read(FIGURES / "mars-oppositions-results.csv"):
        key, number = r["longitude_id"], r["opposition"]
        if number == "X" and key not in tenth:
            continue  # The four repeated rows are linked from the March observations.
        item = citation(raw[key])
        basis = r["time_basis"]
        delta = {model: r[f"{model}_minus_log_arcmin"] for model in (*KEYS, "de441")}
        item.update(
            date=r["julian_date"],
            basis=basis,
            timing="printed" if basis.startswith("printed") else "assumed",
            clock=clean(r["epoch_expression"]),
            calendar_label=raw[key]["calendar_label"],
        )
        if key in derived:
            item.update(timing="calculated", basis=f"Calculated opposition, {basis}")
        if number == "X":
            t = tenth[key]
            basis = t["epoch_basis"]
            item.update(
                date=t["julian_epoch_date"],
                basis=basis,
                timing={
                    "printed hour": "printed",
                    "derived opposition": "calculated",
                    "component clocks": "window",
                    "morning window": "window",
                    "preceding night window": "window",
                }[basis],
                printed_date=t["printed_date"],
                calendar_label=t["calendar"],
                meridian=t["meridian"],
                evidence=t["source_basis"],
                repeat_id=t["repeat_id"],
                jd_start=t["jd_start"],
                jd_mid=t["jd_mid"],
                jd_end=t["jd_end"],
                hour_start=t["start_hour"],
                hour_end=t["end_hour"],
                de441_start=t["de441_minus_log_start_arcmin"],
                de441_end=t["de441_minus_log_end_arcmin"],
            )
            delta = {model: t[f"{model}_minus_log_arcmin"] for model in KEYS}
            delta["de441"] = t["de441_minus_log_mid_arcmin"]
        item["delta"] = delta
        result[number]["reductions"].append(item)
    for r in read(FIGURES / "mars-oppositions-predictions.csv"):
        key, number = r["longitude_id"], r["opposition"]
        item = citation(printed[key])
        item.update(
            date=r["julian_date"],
            model=r["model"],
            sign=r["sign_basis"],
            delta=r["prediction_minus_log_arcmin"],
            reference="Mean of selected reductions on the date",
        )
        if number == "X":
            t = tables[key]
            item.update(
                date=t["julian_date"],
                printed_date=t["printed_date"],
                calendar_label="Gregorian",
                delta=t["prediction_minus_log_arcmin"],
                reference="Observed column on the printed row",
                reference_id=t["observation_id"],
            )
        result[number]["predictions"].append(item)
    reductions = {r["id"]: r for c in result.values() for r in c["reductions"]}
    for r in read(FIGURES / "mars-withheld-predictions.csv"):
        target = reductions[r["longitude_id"]]
        if target["date"] != r["julian_date"] or target["degrees"] != r["longitude_degrees_exact"]:
            raise ValueError(f"Withheld selection disagrees with {r['longitude_id']}")
        target["withheld"] = r
    for fold in read(FIGURES / "mars-withheld-folds.csv"):
        c = result[fold["opposition"]]
        if int(fold["withheld_rows"]) != sum("withheld" in r for r in c["reductions"]):
            raise ValueError("Withheld campaign count disagrees with scored reductions")
        c["fold"] = fold
    return result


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
    ephemeris = {r["key"]: r for r in read(HERE / "mars-ephemeris.csv")}
    for r in read(FIGURES / "mars-1595-measurement-trace.csv"):
        item = evidence(r["longitude_id"])
        track = tracks.pop(item["id"])
        cached = ephemeris[item["id"]]
        if cached["jd_ut"] != track["jd_ut"]:
            raise ValueError(f"Sky comparison epoch mismatch for {item['id']}")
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
                "latitude_id": track["latitude_id"],
                "latitude_arcsec": track["latitude_arcseconds_exact"],
                "de441_lat": cached["latitude_degrees"],
                "kepler_lon": track["modern_longitude_degrees"],
                "kepler_lat": track["modern_latitude_degrees"],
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
        "sky": sky_field(distances),
        "orbits": orbital_geometry(longitudes),
        "campaigns": campaigns(db, longitudes),
        "parallax": parallax_dataset(
            db,
            read(FIGURES / "mars-parallax-worksheets.csv"),
            [read(FIGURES / f"mars-parallax-log-{name}.csv") for name in LOG_ALONE],
        ),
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
