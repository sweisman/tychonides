"""Count printed dates and check the published arithmetic of the 1859 registers."""

# Preserve the observatories' Greek letters and French punctuation.
# ruff: noqa: RUF001

import argparse
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

MAIN = "main-aberration-1861"
GREENWICH = "airy-greenwich-1859"
PARIS = "le-verrier-paris-xv"
NAMES = {
    "Spica": "L’Épi",
    "Arcturus": "Arcturus",
    "Regulus": "Régulus",
    "Pollux": "Pollux",
    "Capella": "La Chèvre",
    "α Cygni": "α Cygne",
    "Aldebaran": "Aldébaran",
    "α Lyræ": "Véga",
    "α Orionis": "α Orion",
    "Sirius": "Sirius",
    "Rigel": "Rigel",
    "α Andromedæ": "α Andromède",
    "Procyon": "Procyon",
    "Antares": "Antarès",
    "Fomalhaut": "Fomalhaut",
    "γ Draconis": "γ Dragon",
}
FIELDS = {
    (GREENWICH, "transit"): "central_wire",
    (GREENWICH, "circle"): "apparent_zd_south",
    (PARIS, "transit"): "observed_transit",
    (PARIS, "circle"): "circle_reading",
}
HALF_PLACE = Fraction(1, 200)  # half a hundredth of an arcsecond


def overlap(days):
    for greenwich, paris in NAMES.items():
        columns = [
            days.get((site, name, register), set())
            for site, name in ((GREENWICH, greenwich), (PARIS, paris))
            for register in ("transit", "circle")
        ]
        months = set.intersection(*({d.month for d in column} for column in columns))
        yield greenwich, paris, list(map(len, columns)), sorted(months)


def compare(settings, readings, groups):
    """Use explicit witness links. Numerical agreement plays no part in matching."""
    used_settings = set()
    used_readings = set()
    differences = []
    means = []
    for number, (mean, members) in sorted(groups.items()):
        total = Fraction(0)
        for member in members:
            if member in used_readings:
                raise ValueError("Main reading used twice")
            used_readings.add(member)
            day, value, links = readings[member]
            if len(set(links)) != 2 or len(links) != 2 or used_settings.intersection(links):
                raise ValueError("Missing or reused setting")
            used_settings.update(links)
            pair = [settings[k] for k in links]
            if {s[0] for s in pair} != {day} or {s[2] for s in pair} != {"Left", "Right"}:
                raise ValueError("Inconsistent date or micrometer orientation")
            differences.append((day, value - sum(s[1] for s in pair) / 2))
            total += value
        means.append((number, mean, total / len(members)))
    if used_readings != readings.keys():
        raise ValueError("Ungrouped Table I reading")
    return (
        sorted(differences),
        means,
        sorted(settings[k][0] for k in settings.keys() - used_settings),
    )


def report(db):
    sources = {sid for (sid,) in db.execute("SELECT id FROM sources")}
    if missing := {GREENWICH, PARIS, MAIN} - sources:
        raise ValueError("This catalog lacks " + ", ".join(sorted(missing)))
    dates = {}
    for key, raw in db.execute(
        "SELECT id,data_json FROM dates WHERE json_extract(data_json,'$.source_id') IN (?,?,?)",
        (GREENWICH, PARIS, MAIN),
    ):
        claim = json.loads(raw)
        if claim.get("year") == 1859 and claim.get("day") and claim.get("month"):
            dates[key] = date(1859, claim["month"], claim["day"])

    days = defaultdict(set)
    settings, readings, groups = {}, {}, {}
    rows = db.execute(
        """SELECT c.id,c.source_id,c.subject,c.value_exact,c.unit,q.scientific_metadata_json
           FROM catalogue c JOIN quantities q ON q.id=c.id
           WHERE c.source_id IN (?,?,?) AND c.role <> 'printed_correction'
           AND json_extract(q.scientific_metadata_json,'$.field') IN
            ('central_wire','observed_transit','circle_reading','apparent_zd_south',
             'apparent_north_zd','group_mean')""",
        (GREENWICH, PARIS, MAIN),
    )
    for key, source, name, value, unit, raw in rows:
        meta = json.loads(raw)
        field = meta["field"]
        claims = meta.get("source_date_claim_ids", [])
        day = dates.get(claims[0]) if len(claims) == 1 else None
        register = meta.get("register")
        if FIELDS.get((source, register)) == field and day:
            days[source, name, register].add(day)
        if field not in ("apparent_north_zd", "group_mean") or not day:
            continue
        if unit != "arcsecond" or value is None:
            raise ValueError("Need printed zenith distances in arcseconds")
        if source == MAIN and field == "group_mean":
            number = meta["main_group"]
            if number in groups:
                raise ValueError("Duplicate group")
            groups[number] = Fraction(value), meta["input_ids"]
        elif source == MAIN:
            readings[key] = day, Fraction(value), meta["setting_ids"]
        elif source == GREENWICH:
            settings[key] = day, Fraction(value), meta["micrometer_A"]
    if set(groups) != set(range(89, 107)) or len(readings) != 78 or len(settings) != 162:
        raise ValueError("Incomplete 1859 series")
    for g, p, counts, months in overlap(days):
        print(g, p, *counts, "months", *months, sep="\t")
    differences, means, singles = compare(settings, readings, groups)
    print(len(settings), "settings,", len(differences), "pairs,", len(means), "groups")
    print("Unpaired dates", *(d.isoformat() for d in singles))
    for day, delta in differences:
        if abs(delta) > HALF_PLACE:
            print(day, "Main minus Greenwich", f"{float(delta):+.3f}″")
    for number, printed, computed in means:
        if abs(printed - computed) > HALF_PLACE:
            print(
                "Group",
                number,
                "Table II",
                f"{float(printed):.2f}″",
                "Table I mean",
                f"{float(computed):.2f}″",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        report(db)
