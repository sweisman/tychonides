"""Select the phases of eclipses that Tycho's logs time from the catalog.

    ./scripts/download-catalog downloads
    python examples/eclipse_phases_select.py downloads/tychonides.sqlite

For a time that a page of the logs gives for a phase of an eclipse, the
catalog holds a reviewed record of the phase: the beginning, the immersion,
the middle, the emersion, or the end. The script takes every such time, with
the day of the eclipse as the page's headings print it, the eclipsed body,
and the place that the page states for the time.

A page often gives one phase more than once: as the clock showed it, as
corrected, in a table, and again in a summary. ACCOUNTS names, by the printed
time and the first printed words beside it, the times that one account of one
eclipse gives together. A length of a phase is taken only between two times
of one account. A time that no account names is written with no account.

The script rewrites eclipse-phases-inputs.csv beside it. No expected value is
consulted.
"""

import argparse
import json
import sqlite3
from datetime import date
from pathlib import Path

from mars_select import clean, write

HERE = Path(__file__).parent
ORDER = ("beginning", "immersion", "middle", "emersion", "end")
FIELDS = [
    "eclipse",
    "body",
    "phase",
    "account",
    "place",
    "id",
    "source_id",
    "printed_page",
    "quantity",
    "role",
    "expression",
    "value_exact",
    "unit",
    "label",
]
PHASES = """SELECT q.id, q.source_id, q.printed_page, q.quantity, q.role, q.expression, q.status,
    q.value_exact, q.unit, c.value_json
    FROM contexts c
    JOIN quantity_contexts k ON k.context_id = c.context_id AND k.scope_id = c.scope_id
    JOIN catalogue q ON q.id = k.id
    WHERE c.kind = 'source_observation_context' AND c.value_json LIKE '%reviewed_event_phase%'
    ORDER BY q.id"""
# Day of the eclipse, the study's name for the account, and for each phase the printed time
# and the first printed words beside it.
ACCOUNTS = (
    (
        "1577-04-02",
        "summary of the observations",
        {
            "beginning": ("H. 7 M. 5", "The beginning of this eclipse"),
            "immersion": ("hora 8 M. 10", "Beginning of the whole obscuration"),
            "emersion": ("hora 9 M. 40", "Beginning of the emergence"),
            "end": ("10 45", "Last end of the eclipse"),
        },
    ),
    (
        "1577-04-02",
        "times from the altitudes",
        {
            "immersion": ("H. 8 M. 10 S. 40", "When the whole of"),
            "emersion": ("H. 9 M. 37", "so that the true emergence was at"),
        },
    ),
    (
        "1578-09-15",
        "table, by observation",
        {
            "beginning": ("12 25", "Initium"),
            "middle": ("13 17", "Medium"),
            "end": ("14 10", "Finis"),
        },
    ),
    (
        "1578-09-15",
        "time rectified by the star, struck out",
        {
            "beginning": ("12 28", "Initium"),
            "middle": ("1 22", "Medium"),
            "end": ("2 16", "Finis"),
        },
    ),
    (
        "1578-09-15",
        "note on the eclipse",
        {
            "beginning": ("M. 26 P. M. N.", "the time of first ingress"),
            "end": ("H. 2 M. 10", "The last end of the eclipse came when"),
        },
    ),
    (
        "1580-01-31",
        "report from Iceland",
        {"beginning": ("Hora 6¼", "The beginning"), "end": ("Hora 9", "The end")},
    ),
    (
        "1581-01-19",
        "table of the phases",
        {
            "beginning": ("8^H^ 0^M^", "The beginning is"),
            "immersion": ("9 17", "Beginning of the obscuration"),
            "emersion": ("10 43", "Beginning of the emergence"),
            "end": ("11 57", "End of the whole"),
        },
    ),
    (
        "1581-01-19",
        "examination of the eclipse",
        {
            "beginning": ("H. 8 M. 0", "The first ingress"),
            "immersion": ("9 18", "First total darkening"),
            "emersion": ("10 40", "First emergence from the shadow"),
            "end": ("11 57", "Final release from the shadow"),
        },
    ),
    (
        "1584-11-07",
        "first beginning and final end",
        {
            "beginning": ("11 15", "First beginning of the defect"),
            "end": ("15ᴴ 3ᴹ", "Final end of the defect"),
        },
    ),
    (
        "1588-03-02",
        "clock",
        {
            "immersion": ("2^h^ 20⅚^m^", "The whole ☾ seemed immersed"),
            "emersion": ("3^h^ 43^m^", "☾ began to come out of the shadow"),
        },
    ),
    (
        "1588-03-02",
        "corrected time",
        {
            "immersion": ("2^h^ 21^m^ 25^s^", "The whole ☾ seemed immersed"),
            "emersion": ("3^h^ 43^m^ 45^s^", "☾ began to come out of the shadow"),
        },
    ),
)


def assign(rows, accounts=ACCOUNTS):
    """Give each time that an account names the account's name."""
    for eclipse, name, phases in accounts:
        for phase, (expression, words) in phases.items():
            found = [
                row
                for row in rows
                if row["eclipse"] == eclipse
                and row["phase"] == phase
                and row["expression"] == expression
                and row["label"].startswith(words)
            ]
            if len(found) != 1:
                raise ValueError(f"No single {phase} {expression!r} for {eclipse}, {name}")
            if found[0]["account"]:
                raise ValueError(f"{eclipse}: {expression!r} stands in two accounts")
            found[0]["account"] = name


def select(db):
    rows = []
    for found in db.execute(PHASES).fetchall():
        about = json.loads(found[9])
        if about.get("review") != "reviewed_event_phase":
            continue
        day = about["eclipse_date"]
        rows.append(
            {
                "eclipse": date(int(day["year"]), int(day["month"]), int(day["day"])).isoformat(),
                "body": about["eclipsed_body"],
                "phase": about["phase"],
                "account": "",
                "place": about.get("stated_place") or "",
                "id": found[0],
                "source_id": found[1],
                "printed_page": found[2],
                "quantity": found[3],
                "role": found[4],
                "expression": clean(found[5]),
                "value_exact": found[7] if found[6] == "exact" else "",
                "unit": found[8] or "",
                "label": about["basis"]["source_label"],
            }
        )
    assign(rows)
    rows.sort(
        key=lambda row: (
            row["eclipse"],
            ORDER.index(row["phase"]),
            row["account"],
            str(row["printed_page"]),
            row["id"],
        )
    )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "eclipse-phases-inputs.csv", FIELDS, rows)
    eclipses = {(row["eclipse"], row["body"]) for row in rows}
    named = sum(bool(row["account"]) for row in rows)
    print(f"{len(rows)} times in {len(eclipses)} eclipses; {named} stand in an account")


if __name__ == "__main__":
    main()
