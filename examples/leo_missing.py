"""Check the remaining paired Greenwich settings against Part II's date columns."""

import argparse
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path

# Manually inspected date columns. Only these pages carried March 9, in any
# year. No January 14 occurred. Restrict the decisions to the reviewed rows.
OTHER = {
    4189: (28, "February 10, 1678 below March 9, 1688"),
    5647: (59, "November 28/29, 1681 above Bootes"),
    6603: (79, "March 1, 1681 above March 9"),
    6627: (79, "February 18, 1678 below Lepus"),
}
PAGES = {2, 10, 13, 15, 24, 25, 28, 59, 61, *range(63, 85), 90, 91, 92, 96}
# Page 59, lower table, March 9 or morning of March 10. The first hour
# continues through the column. Distinguish both members of the pair near nu.
BOOTES = {
    5687: ("17:32", "gamma"),
    5688: ("17:37", "beta"),
    5689: ("17:40", "following of two near nu"),
    5690: ("17:42", "preceding of two near nu"),
    5691: ("17:44:30", "phi"),
    5692: ("17:47", "mu"),
    5693: ("17:49", "delta"),
    5694: ("17:52", "bright star following mu"),
}


def review(table, page, lines):
    if table == 5685 and page == 59 and set(lines) == BOOTES.keys():
        return "March 9, 1681 or morning of March 10"
    if table in OTHER and OTHER[table][0] == page:
        return OTHER[table][1]
    if page not in PAGES or page in (28, 59, 79):
        raise ValueError(f"Unreviewed block {table} on p. {page}")
    return "Neither target date in date column"


def screen(pairs, records):
    selected = {int(r["line"]): r for r in pairs if r["body"] == "Fixed stars" and not r["day"]}
    pages = defaultdict(set)
    fields = defaultdict(dict)
    for uid, body, line, _, _, page, meta in records:
        if body != "Fixed stars" or line not in selected:
            continue
        if meta.get("source_date_claim_ids"):
            raise ValueError(f"Check new date evidence at line {line}")
        if page:
            pages[int(selected[line]["table"])].add(page)
        fields[line][meta["field"]] = uid

    tables = defaultdict(list)
    for line, row in sorted(selected.items()):
        for name in ("diagonal", "screw_arc"):
            if fields[line].get(name) != row[name + "_id"]:
                raise ValueError(f"Check paired reading at line {line}")
        tables[int(row["table"])].append(line)

    for table, lines in tables.items():
        (page,) = pages[table]
        yield dict(
            table=table,
            first_line=lines[0],
            last_line=lines[-1],
            settings=len(lines),
            apparent_fields=sum("apparent" in fields[n] for n in lines),
            page=page,
            decision=review(table, page, lines),
            source=f"https://www.digitale-sammlungen.de/en/view/bsb10485039?page={page + 64}",
        )


def main():
    from archive_angles import FLAM, catalog

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with Path(__file__).with_name("greenwich-pairs.csv").open(encoding="utf-8") as f:
        pairs = list(csv.DictReader(f))
    db = sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        blocks = list(screen(pairs, catalog(db, FLAM, "i.subject='Fixed stars'")))
    finally:
        db.close()
    if (
        {r["page"] for r in blocks} != PAGES
        or sum(r["settings"] for r in blocks) != 667
        or len(blocks) != 48
        or not any(r["table"] == 5685 for r in blocks)
    ):
        raise ValueError("Check the scope of the incomplete-date review")
    extra = [
        dict(
            line=int(r["line"]),
            page=59,
            observing_date_os="1681-03-09",
            apparent_from_noon=BOOTES[int(r["line"])][0],
            origin="Yed Ophiuchi",
            bootes_target=BOOTES[int(r["line"])][1],
            diagonal_id=r["diagonal_id"],
            screw_arc_id=r["screw_arc_id"],
        )
        for r in pairs
        if int(r["line"]) in BOOTES and r["table"] == "5685"
    ]
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("pages", blocks), ("bootes", extra)):
        with (args.output / f"leo-missing-{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
