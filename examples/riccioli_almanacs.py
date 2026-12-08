"""Reconstruct both of Riccioli's Table 13 almanacs from the two parts of Table 12."""

import argparse
import csv
import re
import sqlite3
from contextlib import closing
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "docs/figures/riccioli-almanacs.csv"
SOURCE = "riccioli-astronomia-reformata"
APOGEE = {1504: 96, 1736: 100}  # Cancer 6 and Cancer 10, Precept 16.
# Zodiac columns and their initial directions for converting apparent to equal time.
COLUMNS = (
    ("Aries", "A"),
    ("Taurus", "S"),
    ("Gemini", "S"),
    ("Cancer", "A"),
    ("Leo", "A"),
    ("Virgo", "A"),
    ("Libra", "S"),
    ("Scorpio", "S"),
    ("Sagittarius", "S"),
    ("Capricorn", "S"),
    ("Aquarius", "A"),
    ("Pisces", "A"),
)
SIGNS, HEADINGS = zip(*COLUMNS, strict=True)


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def components(db):
    tables = {"Riccioli obliquity": {}, "Riccioli anomaly": {}}
    for row in read("equation-time-comparison-cells.csv"):
        if row["table"] not in tables:
            continue
        value = Fraction(row["value"])
        record = db.execute(
            "SELECT expression,unit,value_exact FROM catalogue WHERE source_id=? AND printed_page=8 AND id=?",
            (SOURCE, row["id"]),
        ).fetchone()
        if record != (row["expression"], "second_of_time", str(value)):
            raise ValueError(f"Component differs from catalog: {row['id']}")
        table = tables[row["table"]]
        arg = int(row["argument_degrees"])
        # Adjacent signs repeat their boundary. Both cells must give the same number.
        if arg in table and table[arg] != value:
            raise ValueError(f"Disagreeing component cells at {arg} degrees")
        table[arg] = value
    if any(set(table) != set(range(91)) for table in tables.values()):
        raise ValueError("Incomplete first-quadrant table")
    return tables["Riccioli obliquity"], tables["Riccioli anomaly"]


def equation(longitude, anomaly, tables):
    """Return the two signed additions to apparent time, in seconds of time."""
    upper, lower = tables
    place = longitude % 180
    tilt = -upper[place] if place <= 90 else upper[180 - place]
    angle = anomaly % 360
    half = angle % 180
    value = lower[min(half, 180 - half)]
    return tilt, (-value if angle < 180 else value)


def time_cell(expression, catalog_value):
    match = re.fullmatch(r"(\d+)\s*([AS])?\.?\s*\|\s*(\d+)(?:\s*\[recte:\s*(\d+)\])?", expression)
    if not match:
        raise ValueError(f"Unrecognized equation of time: {expression}")
    minutes, operation, seconds, corrected = match.groups()
    printed = int(minutes) * 60 + int(seconds)
    adopted = int(minutes) * 60 + int(corrected or seconds)
    if catalog_value is not None and Fraction(catalog_value) != adopted:
        raise ValueError(f"Mismatch between edition reading and catalog: {expression}")
    return printed, adopted, operation


def study(db):
    tables = components(db)
    selections = read("riccioli-almanac-rows.csv")
    if [(int(r["year"]), int(r["degree"])) for r in selections] != [
        (year, degree) for year in APOGEE for degree in range(31)
    ]:
        raise ValueError("Expected 31 ordered rows per almanac")
    result = []
    for row in selections:
        year, degree = int(row["year"]), int(row["degree"])
        if degree == 0:
            operations = list(HEADINGS)
        records = db.execute(
            """SELECT json_extract(q.scientific_metadata_json,'$.source_columns[0]'),
                      c.id,c.expression,c.value_exact,c.unit
               FROM locus_quantities l JOIN quantities q ON q.id=l.quantity_id
               JOIN catalogue c ON c.id=q.id
               WHERE l.locus_id=? AND c.source_id=? AND c.printed_page=8 ORDER BY 1""",
            (row["locus_id"], SOURCE),
        ).fetchall()
        if [record[0] for record in records] != [None, *range(2, 26, 2)] or records[0][2:] != (
            str(degree),
            str(3600 * degree),
            "arcsecond",
        ):
            raise ValueError(f"Wrong catalog row for {year}, degree {degree}")
        for index, (_, identifier, expression, value, unit) in enumerate(records[1:]):
            if unit != "second_of_time":
                raise ValueError(f"Unexpected unit at {identifier}")
            printed, adopted, marker = time_cell(expression, value)
            if marker:
                operations[index] = marker
            operation = operations[index]
            sign = 1 if operation == "A" else -1
            longitude = 30 * index + degree
            anomaly = (longitude - APOGEE[year]) % 360
            tilt, eccentric = equation(longitude, anomaly, tables)
            combined = tilt + eccentric
            result.append(
                dict(
                    year=year,
                    zodiac_sign=SIGNS[index],
                    degree=degree,
                    quantity_id=identifier,
                    expression=expression,
                    operation=operation,
                    inline_marker=marker or "",
                    printed_signed_seconds=sign * printed,
                    adopted_signed_seconds=sign * adopted,
                    anomaly_degrees=anomaly,
                    obliquity_seconds=tilt,
                    anomaly_seconds=eccentric,
                    reconstructed_seconds=combined,
                    adopted_minus_reconstructed_seconds=sign * adopted - combined,
                )
            )
    return result


def interpolate(first, last, year):
    return first + Fraction(year - 1504, 1736 - 1504) * (last - first)


def plot(rows, path):
    import matplotlib.pyplot as plt

    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(8, 5.4), layout="constrained")
    for year, color in ((1504, "#925025"), (1736, "#186787")):
        subset = sorted(
            (r for r in rows if r["year"] == year),
            key=lambda r: (SIGNS.index(r["zodiac_sign"]), r["degree"]),
        )
        x = [30 * SIGNS.index(r["zodiac_sign"]) + r["degree"] for r in subset]
        top.plot(
            x,
            [r["adopted_signed_seconds"] / 60 for r in subset],
            color=color,
            label=str(year),
            linestyle="-" if year == 1504 else "--",
            linewidth=1.5,
        )
        bottom.scatter(
            x,
            [float(r["adopted_minus_reconstructed_seconds"]) for r in subset],
            s=7,
            alpha=0.7,
            color=color,
        )
    top.set_ylabel("Minutes added to apparent time")
    top.set_title("Clock correction by solar longitude", loc="left")
    top.legend(frameon=False, ncol=2)
    bottom.set_ylabel("Seconds of time")
    bottom.set_title("Almanac minus the sum of the two component tables", loc="left")
    bottom.annotate(
        "Scorpio 13°, 1504",
        (223, 179.37),
        xytext=(-8, -2),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=9,
    )
    bottom.set_xlabel("Solar longitude from the beginning of Aries (degrees)")
    bottom.set_xticks(range(0, 361, 30))
    for ax in (top, bottom):
        ax.axhline(0, color="#667078", lw=0.6, zorder=0)
        ax.set_xlim(-2, 362)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--plot", type=Path, help="Save a chart of the two almanacs")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = study(db)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if args.plot:
        plot(rows, args.plot)
    taurus = [
        r["adopted_signed_seconds"]
        for r in rows
        if r["degree"] == 16 and r["zodiac_sign"] == "Taurus"
    ]
    print(
        f"Taurus 16°, equal minus apparent in 1650: {float(interpolate(*taurus, 1650)):.3f} seconds"
    )


if __name__ == "__main__":
    main()
