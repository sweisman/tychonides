"""Select Tycho's printed sizes of the Sun, the Moon, and the Earth's shadow from the catalog.

Three groups of printed values come from the Progymnasmata.

1. The table of semidiameters on printed page 135. Each cell is taken by the
   meaning the catalog records for it: the Sun, the full Moon, the shadow, or
   the variation of the shadow. Its row is named by the right-hand argument of
   the printed row, which is whole in every row.
2. The distances of the Moon at conjunction and opposition on printed page
   119, in Tycho's own column and in the one he gives to Copernicus.
3. Two statements of the appendix on printed page 822 about the diameter of
   the Sun, each named by its catalog quantity.

    ./scripts/download-catalog downloads
    python examples/semidiameters_select.py downloads/tychonides.sqlite

The script rewrites semidiameters-inputs.csv beside it. No expected value is
consulted.
"""

import argparse
import json
import sqlite3
from pathlib import Path

from mars_select import clean, write

HERE = Path(__file__).parent
SOURCE = "brahe-progymnasmata-erara"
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


def record(group, row, panel, found):
    identifier, page, quantity, expression, status, exact, unit = found
    return {
        "group": group,
        "row": row,
        "panel": panel,
        "id": identifier,
        "source_id": SOURCE,
        "printed_page": page,
        "quantity": quantity,
        "expression": clean(expression),
        "value_exact": exact if status == "exact" else "",
        "unit": unit or "",
    }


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
