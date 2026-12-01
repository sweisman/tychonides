"""Reproduce the two horizon constraints from SQLite and the cached DE441 elevations."""

import argparse
import csv
import json
from pathlib import Path
import sqlite3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute(
            """SELECT c.subject, c.printed_page, c.expression, c.value_exact, i.flags_json
               FROM catalogue c JOIN interpretations i ON i.quantity_id=c.id AND i.version=c.version
               WHERE c.id IN (?, ?) AND c.source_id='tycho-oo-13' AND c.quantity='altitude'
               AND c.unit='arcsecond' ORDER BY c.printed_page""",
            ("assertion-v13-824e2298e3f5fa759bb0", "assertion-v13-d0768c0972f33cbebc1b"),
        ).fetchall()
        contexts = db.execute(
            """SELECT q.id, c.value_json FROM quantity_contexts q
               JOIN contexts c USING (context_id, scope_id)
               WHERE q.id IN (?, ?)""",
            ("assertion-v13-824e2298e3f5fa759bb0", "assertion-v13-d0768c0972f33cbebc1b"),
        ).fetchall()
    if [(r[0], r[1]) for r in rows] != [("Moon", 246), ("Sun", 247)] or (
        "source_upper_bound" not in json.loads(rows[0][4])
    ):
        raise ValueError("Both reviewed altitudes and the lunar qualifier are required")
    for identifier, contact in (
        ("assertion-v13-824e2298e3f5fa759bb0", "Sun’s center emerging above the eastern horizon"),  # noqa: RUF001 (catalog wording)
        (
            "assertion-v13-d0768c0972f33cbebc1b",
            "Moon’s center descending below the western horizon",  # noqa: RUF001 (catalog wording)
        ),
    ):
        evidence = [json.loads(value) for key, value in contexts if key == identifier]
        if not any(item.get("contact") == contact for item in evidence) or not any(
            item.get("site") == "Tübingen" and item.get("horizon_elevations") == "unstated"
            for item in evidence
        ):
            raise ValueError("The calculation requires the stated contact and horizon context")
    with Path(__file__).with_name("maestlin-eclipse-ephemeris.csv").open() as stream:
        grid = [
            float(row["sun_airless_deg"]) + float(row["moon_airless_deg"])
            for row in csv.DictReader(stream)
            if row["ut_gregorian"] >= "1590-Jul-17 03:20"
        ]
    for body, page, expression, seconds, _ in rows:
        degrees = int(seconds) / 3600
        print(f"{body}, p. {page}, {expression}")
        label = "upper endpoint" if body == "Moon" else "reported value"
        print(
            f"  {label} less sum of airless center elevations on the grid: "
            f"{degrees - max(grid):.2f} to {degrees - min(grid):.2f} degrees"
        )


if __name__ == "__main__":
    main()
