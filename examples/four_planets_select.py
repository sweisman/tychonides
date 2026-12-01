"""Select all dated longitude and latitude reductions for four planets in Tycho's logs."""

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

import mars_model as mm
from mars_select import date_claim
import predictions_select as ps
from later_comets import write

HERE = Path(__file__).resolve().parent
PLANETS = ("Mercury", "Venus", "Jupiter", "Saturn")


def reviewed_clock(db, row, day):
    records = db.execute(
        """SELECT c.value_json, t.source_id, t.printed_page, t.expression
           FROM quantity_contexts q JOIN contexts c USING(context_id,scope_id)
           LEFT JOIN quantities t ON t.id=json_extract(c.value_json,'$.source_clock_id')
           WHERE q.id=? AND c.kind='source_observation_context'
             AND json_extract(c.value_json,'$.study')='four-planet-clocks'""",
        (row["id"],),
    ).fetchall()
    if not records:
        return None
    if len(records) != 1:
        raise ValueError("Multiple reviewed clocks for " + row["id"])
    record, source, page, expression = records[0]
    review = json.loads(record)
    hour = Fraction(review["local_civil_hour_exact"])
    if (
        source != row["source_id"]
        or page != row["printed_page"]
        or str(day) != review["julian_calendar_date"]
        or not 0 <= hour < 24
    ):
        raise ValueError("Reviewed clock differs from its source row: " + row["id"])
    basis = review["time_basis"]
    label = "printed hour from noon" if basis == "from noon" else "printed hour: " + basis
    return review["source_clock_id"], expression, float(hour), label


def select(db):
    groups = defaultdict(list)
    left = []
    reviewed = 0
    for row in ps.entries(db, ["adopted_value", "reduction"]):
        if row["body"] not in PLANETS:
            continue
        day, daypart, calendar, reason = date_claim(db, row["id"])
        reason = reason or ("argument rather than a place" if row["not_a_place"] else row["gap"])
        if reason:
            left.append(
                dict(
                    id=row["id"],
                    planet=row["body"],
                    quantity=row["quantity"],
                    julian_date=day or "",
                    reason=reason,
                )
            )
            continue
        cid, cexpr, seconds = ps.epoch(db, row["event"])
        hour, basis = mm.clock(daypart, seconds)
        if clock := reviewed_clock(db, row, day):
            cid, cexpr, hour, basis = clock
            reviewed += 1
        groups[row["body"], row["quantity"], day].append(
            dict(
                id=row["id"],
                planet=row["body"],
                quantity=row["quantity"],
                source=row["source_id"],
                page=row["printed_page"],
                julian_date=day,
                calendar=calendar,
                daypart=daypart,
                clock_id=cid,
                clock_expression=cexpr,
                time_basis=basis,
                jd_ut=round(mm.jd_ut(day, hour), 7),
                role=row["role"],
                expression=row["expression"],
                degrees_exact=row["degrees_exact"],
            )
        )
    if not reviewed:
        raise ValueError("Use a catalog containing the reviewed four-planet clocks.")
    selected = []
    for key, rows in sorted(groups.items()):
        adopted = any(r["role"] == "adopted_value" for r in rows)
        kept = [r for r in rows if not adopted or r["role"] == "adopted_value"]
        selected.extend(dict(r, date_weight=str(Fraction(1, len(kept)))) for r in kept)
        left.extend(
            dict(
                id=r["id"],
                planet=key[0],
                quantity=key[1],
                julian_date=key[2],
                reason="adopted value on same date",
            )
            for r in rows
            if r not in kept
        )
    return selected, sorted(left, key=lambda r: r["id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    with sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True) as db:
        used, left = select(db)
    write(args.output / "four-planet-log.csv", used)
    write(args.output / "four-planet-excluded.csv", left)
    print(len(used), "retained;", len(left), "excluded")


if __name__ == "__main__":
    main()
