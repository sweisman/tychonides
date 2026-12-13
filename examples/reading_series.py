"""Trace the printed comparisons to the released SQLite catalog."""

import argparse
import csv
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs/figures"
SOURCES = {
    "K": "snellius-observationes-hassiacae",
    "R": "riccioli-astronomia-reformata",
    "O": "origanus-ephemerides-brandenburgicae",
    "L": "longomontanus-astronomia-danica",
    **{i: f"tycho-oo-{i}" for i in range(10, 14)},
}


def records(db, work, pages, where="1"):
    """One current quantity with its own contexts and explicitly linked passage."""
    lo, hi = pages if isinstance(pages, tuple) else (pages, pages)
    query = f"""SELECT a.id,a.event_id,a.printed_page,a.subject,a.reference_object,a.quantity,
            a.role,a.expression,a.unit,a.value_exact,a.signed_value_exact,q.scientific_metadata_json,
            (SELECT locus_id FROM locus_quantities WHERE quantity_id=a.id),
            (SELECT json_group_array(json(c.value_json)) FROM quantity_contexts qc
             JOIN contexts c USING(context_id,scope_id) WHERE qc.id=a.id)
           FROM catalogue a JOIN quantities q USING(id)
           WHERE a.source_id=? AND a.printed_page BETWEEN ? AND ? AND ({where})
           ORDER BY a.printed_page,a.id"""
    for (
        uid,
        event,
        page,
        subject,
        ref,
        kind,
        role,
        x,
        unit,
        value,
        signed,
        meta,
        locus,
        ctx,
    ) in db.execute(query, (SOURCES[work], lo, hi)):
        info = json.loads(meta)
        for c in json.loads(ctx):
            if not isinstance(c, dict):
                continue
            if "cases" in c:
                for case in c["cases"]:
                    if isinstance(case, dict) and case.get("source_locus_id") == locus:
                        info.update(case)
            info.update(c)
        yield dict(
            id=uid,
            event=event,
            page=page,
            subject=subject,
            ref=ref,
            kind=kind,
            role=role,
            x=x,
            unit=unit,
            value=Fraction(value) if value is not None else None,
            signed=Fraction(signed) if signed is not None else None,
            locus=locus,
            c=info,
        )


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def by(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def run(study, plot):
    parser = argparse.ArgumentParser(description=study.__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        tables = study(db)
    for name, rows in tables.items():
        write(args.output / (name + ".csv"), rows)
    if args.plot:
        plot(tables, args.output)
