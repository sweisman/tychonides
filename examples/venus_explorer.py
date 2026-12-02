"""Build the March 1590 Venus explorer from the released catalog and study inputs."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import parallax_select
import planetary_parallax as study
from venus_1590_campaign import late_pair_terms

OUTPUT = study.HERE.parent / "docs/figures/venus-explorer.json"
QUADRANTS = {
    "mean": "portable mean",
    "steel": "steel",
    "revolving": "revolving",
    "mural": "mural meridian and portable evening",
}


def nightly_pairs(db):
    """Attach the reviewed daily-log fields to their cited printed pages."""
    days = {}
    variants = late_pair_terms()
    for row in study.read("venus-1590-late-crossings.csv"):
        day, phase, page = int(row.pop("day")), row.pop("phase"), int(row.pop("page"))
        if day not in days:
            days[day] = dict(
                date=f"1590-03-{day:02d}",
                source_kind="daily_log",
                nightly={},
                instruments={
                    key: {k: round(v, 6) for k, v in variants[day][label].items()}
                    for key, label in QUADRANTS.items()
                },
            )
        ((source_url,),) = db.execute(
            "SELECT DISTINCT source_page_url FROM catalogue WHERE source_id=? AND printed_page=?",
            ("tycho-oo-12", page),
        ).fetchall()
        days[day]["nightly"][phase] = dict(page=page, url=source_url, **row)
    return days


def dataset(db):
    readings, incomplete = parallax_select.venus_pairs(db)
    if [{**r, "day": str(r["day"])} for r in readings] != study.read("parallax-venus-pairs.csv"):
        raise ValueError("The catalog Venus pairs differ from the study selection")
    inputs, pairs, ephemeris = study.load_inputs(), study.load_pairs(), study.load_ephemeris()
    tables = study.load_refraction()
    terms = study.venus_pairs(
        inputs, pairs, ephemeris, tables["Tycho", "Sun", ""], tables["Tycho", "fixed stars", ""]
    )
    _, extras = study.march_4(inputs, pairs, terms, ephemeris)
    dates = {}
    for row in terms:
        day = row["day"]
        dates[day] = dict(
            source_kind="recap",
            terms={k: round(v, 6) for k, v in row.items() if k != "day"},
            readings={},
        )
    for r in readings:
        pair = dates[r["day"]]
        pair.update(date=r["catalog_date"], event=r["event_id"])
        pair["readings"][r["measure"]] = dict(
            id=r["quantity_id"], expression=r["expression"], exact=r["value_exact"], unit=r["unit"]
        )
    (url,) = db.execute(
        "SELECT source_page_url FROM catalogue WHERE id=?", (readings[0]["quantity_id"],)
    ).fetchone()
    dates[4]["local_motion"] = round(extras["March 4 motion by log interpolation (arcseconds)"], 6)
    dates[4]["tangent_distance"] = round(
        extras["Tangent-triangle distance of Venus (Earth radii)"], 6
    )
    dates[4]["tangent_parallax"] = round(
        extras["March 4 parallax shift at that distance (arcseconds)"], 6
    )
    dates.update(nightly_pairs(db))
    release = db.execute("SELECT value_json FROM metadata WHERE key='release_id'").fetchone()[0]
    return dict(
        release=json.loads(release),
        source_url=url,
        incomplete=incomplete,
        pairs=list(dates.values()),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        data = dataset(db)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
