"""Select printed sizes of the Sun, the Moon, and the Earth's shadow from the catalog.

Three groups of printed values come from Tycho's Progymnasmata.

1. The table of semidiameters on printed page 135. Each cell is taken by the
   meaning the catalog records for it: the Sun, the full Moon, the shadow, or
   the variation of the shadow. Its row is named by the right-hand argument of
   the printed row, which is whole in every row.
2. The distances of the Moon at conjunction and opposition on printed page
   119, in Tycho's own column and in the one he gives to Copernicus.
3. Two statements of the appendix on printed page 822 about the diameter of
   the Sun, each named by its catalog quantity.

Three come from Longomontanus's Astronomia Danica and one from Riccioli's
Astronomia Reformata.

4. Longomontanus's table of semidiameters in eclipses on printed pages 298
   and 299: the Sun, the Moon, and the shadow. The catalog does not record
   the row of a cell of this table. Every column of the table increases from
   apogee to perigee, so the cells of a column take their rows in increasing
   order of value.
5. The semidiameter of the shadow that Longomontanus computes from the cone
   on printed page 297, for the Moon most remote, at the mean, and nearest,
   and the diameter of the shadow that he reports as observed in Denmark on
   printed page 294.
6. The semidiameter of the shadow at the mean distances that the same page
   gives for five authorities, each named by its printed row.
7. Riccioli's table of distances, parallaxes, and semidiameters on printed
   page 47: the semidiameters of the Sun, the Moon, and the shadow, the
   variation of the shadow, and the horizontal parallaxes of the Sun and the
   Moon. Each cell is named by the anomaly the catalog records for its row.

    ./scripts/download-catalog downloads
    python examples/semidiameters_select.py downloads/tychonides.sqlite

The script rewrites semidiameters-inputs.csv beside it. No expected value is
consulted.
"""

import argparse
import json
import sqlite3
from fractions import Fraction
from pathlib import Path

from mars_select import clean, write

HERE = Path(__file__).parent
SOURCE = "brahe-progymnasmata-erara"
LONGOMONTANUS = "longomontanus-astronomia-danica"
RICCIOLI = "riccioli-astronomia-reformata"
COLUMNS = {"Sun": "Sun", "Moon": "Moon", "Earth shadow": "shadow"}  # Catalog subject and panel.
CONE = {  # Printed expression of Longomontanus's computed shadow, and the Moon's disposition.
    "46 min. 49 sec.": "most remote",
    "48 3/5 min.": "mean",
    "50 min. 24 sec.": "nearest",
}
OBSERVED = "1° 29 1/2′"  # Diameter of the shadow that Longomontanus reports as observed.
AUTHORITIES = {  # Printed row of Longomontanus's list, and the name the study gives it.
    "[Ptolemy]": "Ptolemy",
    "the Alphonsines": "the Alphonsines",
    "[Copernicus]": "Copernicus",
    "[Reinhold]": "Reinhold",
    "[Tycho Brahe]": "Tycho",
}
RICCIOLI_PANELS = {  # Catalog subject and quantity of a column of Riccioli's table.
    ("Sun", "angular_semidiameter"): "Sun",
    ("Moon", "angular_semidiameter"): "Moon",
    ("Earth shadow", "angular_semidiameter"): "shadow",
    ("Earth shadow", "calculation_angle"): "shadow variation",
    ("Sun", "parallax_angle"): "Sun's parallax",
    ("Moon", "parallax_angle"): "Moon's parallax",
}
PREFIX = "assertion-sbrahe-progymnasmata-erara-"
PANELS = {  # Meaning the catalog records for a cell of the table, and the panel it names.
    "Native solar radius table entry.": "Sun",
    "Native full moon radius table entry.": "full Moon",
    "Native shadow radius table entry.": "shadow",
    "Shadow variation in seconds.": "shadow variation",
}
DISPOSITIONS = {  # Start of a printed row label, and the name the study gives the row.
    "Moon most remote in conjunction & opposition": "most remote",
    "Mean distance": "mean",
    "Moon in conjunction & opposition nearest": "nearest",
}
MODELS = {"author": "Tycho", "Copernicus": "Copernicus"}
STATEMENTS = {  # Item name and the catalog quantity that prints it.
    "diameter of the Sun at perigee": "1700747d1ab847dfc6e1",
    "variation of the diameter of the Sun": "4840bc7ff4d76d899ef3",
}
FIELDS = [
    "group",
    "row",
    "panel",
    "id",
    "source_id",
    "printed_page",
    "quantity",
    "expression",
    "value_exact",
    "unit",
]
QUERY = """SELECT id, printed_page, quantity, expression, status, value_exact, unit
    FROM catalogue WHERE source_id = ? AND """
WITH_SUBJECT = """SELECT id, printed_page, quantity, expression, status, value_exact, unit, subject
    FROM catalogue WHERE source_id = ? AND status = 'exact' AND """
CONTEXTS = """SELECT c.value_json FROM quantity_contexts q
    JOIN contexts c ON c.context_id = q.context_id
    WHERE q.id = ? AND c.kind = 'source_observation_context' ORDER BY c.context_id"""


def anomaly(row):
    """Degrees of anomaly of a printed row, counted back from its right-hand argument."""
    cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
    return 360 - (30 * int(cells[-2]) + int(cells[-1]))


def contexts(db, identifier):
    return [json.loads(value) for (value,) in db.execute(CONTEXTS, (identifier,))]


def one(found, what, identifier):
    if len(found) != 1:
        raise ValueError(f"No single {what} for {identifier}")
    return found[0]


def ranked(cells, step):
    """Rows for cells whose row the catalog does not record, in increasing order of value."""
    ordered = sorted(cells, key=lambda cell: (Fraction(cell[1]), cell[0]))
    return [(step * index, identifier) for index, (identifier, _) in enumerate(ordered)]


def record(group, row, panel, found, source=SOURCE):
    identifier, page, quantity, expression, status, exact, unit = found
    return {
        "group": group,
        "row": row,
        "panel": panel,
        "id": identifier,
        "source_id": source,
        "printed_page": page,
        "quantity": quantity,
        "expression": clean(expression),
        "value_exact": exact if status == "exact" else "",
        "unit": unit or "",
    }


def longomontanus(db):
    """His table of semidiameters, his shadow by the cone, and the shadow by five authorities."""
    rows = []
    cells = db.execute(
        WITH_SUBJECT + "printed_page IN (298, 299) AND quantity = 'angular_semidiameter'",
        (LONGOMONTANUS,),
    ).fetchall()
    for subject, panel in COLUMNS.items():
        column = {found[0]: found[:7] for found in cells if found[7] == subject}
        if len(column) != 31:
            raise ValueError(f"Longomontanus's table should give 31 values of the {panel}")
        for degrees, identifier in ranked([(key, found[5]) for key, found in column.items()], 6):
            group = "Longomontanus, table of semidiameters"
            rows.append(record(group, degrees, panel, column[identifier], LONGOMONTANUS))
    stated = db.execute(
        WITH_SUBJECT + "printed_page = 297 AND quantity = 'calculation_angle' ORDER BY id",
        (LONGOMONTANUS,),
    ).fetchall()
    for expression, name in CONE.items():
        found = one([item for item in stated if clean(item[3]) == expression], "value", expression)
        rows.append(
            record("Longomontanus, shadow by the cone", name, "shadow", found[:7], LONGOMONTANUS)
        )
    seen = db.execute(
        WITH_SUBJECT + "printed_page = 294 AND quantity = 'calculation_angle' ORDER BY id",
        (LONGOMONTANUS,),
    ).fetchall()
    found = one([item for item in seen if clean(item[3]) == OBSERVED], "value", OBSERVED)
    group = "Longomontanus, shadow observed in Denmark"
    rows.append(record(group, "diameter", "shadow", found[:7], LONGOMONTANUS))
    listed = 0
    for found in stated:
        named = [
            item["native_field_2"]
            for item in contexts(db, found[0])
            if item.get("record_type") == "source_table_row"
            and item.get("native_field_2") in AUTHORITIES
            and item.get("native_field_3") == found[3]
        ]
        if named:
            name = AUTHORITIES[one(named, "authority", found[0])]
            rows.append(
                record("shadow at the mean distances", name, "shadow", found[:7], LONGOMONTANUS)
            )
            listed += 1
    if listed != len(AUTHORITIES):
        raise ValueError("Longomontanus's list should give the shadow for five authorities")
    return rows


def riccioli(db):
    """The columns of his table that bear on the Sun's size and the shadow, by anomaly."""
    rows, seen = [], set()
    for found in db.execute(WITH_SUBJECT + "printed_page = 47 ORDER BY id", (RICCIOLI,)).fetchall():
        panel = RICCIOLI_PANELS.get((found[7], found[2]))
        arguments = [
            item["descending_anomaly_as_printed"]
            for item in contexts(db, found[0])
            if item.get("record_type") == "source_table_row"
            and "descending_anomaly_as_printed" in item
        ]
        if panel is None or not arguments:
            continue
        degrees = int(one(arguments, "printed row", found[0]))
        if (degrees, panel) in seen:
            raise ValueError(f"Riccioli's table gives two values of the {panel} at {degrees}")
        seen.add((degrees, panel))
        rows.append(record("Riccioli, table of semidiameters", degrees, panel, found[:7], RICCIOLI))
    if len(rows) != len(RICCIOLI_PANELS) * 37:
        raise ValueError("Riccioli's table should give 37 rows in six columns")
    return rows


def select(db):
    rows = []
    for found in db.execute(QUERY + "printed_page = '135' ORDER BY id", (SOURCE,)).fetchall():
        about = contexts(db, found[0])
        panels = [PANELS[item["meaning"]] for item in about if item.get("meaning") in PANELS]
        if not panels:
            continue
        printed = [
            item["source_expression"]
            for item in about
            if item.get("record_type") == "source_continuation"
        ]
        degrees = anomaly(one(printed, "printed row", found[0]))
        rows.append(
            record("table of semidiameters", degrees, one(panels, "panel", found[0]), found)
        )
    if len(rows) != 4 * 31:
        raise ValueError("The table of semidiameters should give 31 rows in four panels")
    for found in db.execute(
        QUERY + "printed_page = '119' AND quantity = 'distance_in_semidiameters' ORDER BY id",
        (SOURCE,),
    ).fetchall():
        about = contexts(db, found[0])
        models = [item.get("model_attribution") for item in about if "model_attribution" in item]
        labels = [item["source_row_label"] for item in about if item.get("source_row_label")]
        if len(models) != 1 or models[0] not in MODELS or len(labels) != 1:
            continue
        names = [name for start, name in DISPOSITIONS.items() if labels[0].startswith(start)]
        if names and found[4] == "exact":
            rows.append(record("distance of the Moon", names[0], MODELS[models[0]], found))
    if sum(row["group"] == "distance of the Moon" for row in rows) != 6:
        raise ValueError("Two columns should give the Moon's distance in three dispositions")
    for item, suffix in STATEMENTS.items():
        found = db.execute(QUERY + "id = ?", (SOURCE, PREFIX + suffix)).fetchall()
        rows.append(record("appendix", item, "Sun", one(found, "catalog quantity", item)))
    rows += longomontanus(db) + riccioli(db)
    rows.sort(
        key=lambda row: (
            row["group"] != "table of semidiameters",
            row["group"],
            row["row"] if isinstance(row["row"], int) else 0,
            str(row["row"]),
            row["panel"],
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
    write(args.output / "semidiameters-inputs.csv", FIELDS, rows)
    print(f"{len(rows)} printed values")


if __name__ == "__main__":
    main()
