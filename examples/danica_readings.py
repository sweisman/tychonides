"""Apply the reviewed Danica readings to selections from either catalog."""

import csv
from functools import cache
from pathlib import Path


@cache
def revisions():
    with Path(__file__).with_name("danica-edition-readings.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError("Duplicate Danica revision")
    return by_id


def reading(key, expression, seconds, page, argument, role):
    row = revisions()[key]
    if (str(page), str(argument), role) != (row["page"], row["argument"], row["role"]):
        raise ValueError(f"Danica table location or role changed for {key}")
    source = (" ".join(expression.split()), "" if seconds is None else str(seconds))
    revised = row["reading"], row["arcsec"]
    if source not in ((row["previous"], row["previous_arcsec"]), revised):
        raise ValueError(f"Check the Danica edition reading for {key}")
    return revised
