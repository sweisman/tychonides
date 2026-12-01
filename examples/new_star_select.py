"""Select what the catalog holds on the place and distances of the new star of 1572.

    python examples/new_star_select.py tychonides.sqlite

The catalog is the unpacked SQLite database of release 1.4.6. Six input files
are written beside this script, each by a rule that uses no modern value:

- new-star-distances.csv: the nine distances of the new star from stars of
  Cassiopeia in the table of p. 344 of the Progymnasmata, in the order of the
  table, and the pole-star distance in the passage that follows on p. 344.
  Each carries the count of later rows that quote the same figure for
  the same star, which are repetitions and not further observations.
- new-star-series.csv: every other set of distances from the same stars. Tycho's
  own are the three of his booklet of 1573 as the book quotes them (p. 585) and
  those of his log (Opera Omnia X, p. 38), where each distance of May 10, 1573
  is printed twice and a note says the instrument's parallax was subtracted.
  The other observers' are the rows of the pages where the book sets their
  distances beside Tycho's: the rows the catalog attributes to Hagecius (pp. 507
  to 509), the readings it records for Gemma (pp. 554 and 558) and for Muñoz
  (pp. 566 and 570), and Digges's column on p. 654. Its degrees and minutes
  occupy one physical cell. Tycho's adjacent degree and minute cells are
  joined by a vertical bar in the preserved expressions.
- new-star-stars.csv: Tycho's places of the nine stars for the close of 1572
  (p. 369).
- new-star-places.csv: his six determinations of the new star's longitude and
  latitude (pp. 371 to 380), the place he adopts (p. 388), and the right
  ascension, declination, and lowest altitude that his table of parallaxes
  starts from (pp. 429 and 331).
- new-star-altitudes.csv: the nine dated meridian altitudes of the new star
  taken at Augsburg with Hainzel's quadrant (p. 360), the two the book adopts,
  and the altitude of the pole it derives there (p. 364). An altitude greater
  than the pole's is of the upper culmination.
- new-star-table.csv: the distances the new star would show at the distance of
  the Moon and of the Sun, below and above the pole (pp. 430 and 436). The
  catalog holds every figure but not its column, so the columns follow the
  printed table and each figure must be a catalog row of that star and page.
  For the pole star the page prints a declination and a complement of it that
  differ by 11″; both are kept.
"""

import json
import sqlite3
import sys
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from mars_select import clean, date_claim, write
from star_distances_select import BOOK
from zero_point_select import SIGNS, notes, sign_of

HERE = Path(__file__).resolve().parent
LOG = "tycho-oo-10"
NOVA = "New Star of 1572"
DISTANCES = 344  # The table of the nine distances.
POLE_STAR = 416  # The earliest available repetition in releases through 1.4.7.
PLACES = 369  # The places of the nine stars for the close of 1572.
DETERMINATIONS = (371, 380)
ADOPTED = 388
INPUTS = (429, 331)  # The place and the lowest altitude the table of parallaxes starts from.
ALTITUDES = 360
POLE = 364
SIDES = 430  # The new star's distances from the pole under each parallax.
TABLE = 436
BOOKLET = 585
LOG_PAGE = 38
STARS = {  # Tycho's number or name for each star, its Hipparcos number, and its designation.
    "1": ("2920", "zet Cas"),
    "2": ("3179", "alf Cas"),
    "3": ("3821", "eta Cas"),
    "4": ("4427", "gam Cas"),
    "5": ("6686", "del Cas"),
    "6": ("8886", "eps Cas"),
    "7": ("11569", "iot Cas"),
    "11": ("2599", "kap Cas"),
    "12": ("746", "bet Cas"),
    "pole star": ("11767", "alf UMi"),
    "Capella": ("24608", "alf Aur"),
    "bright star of Perseus": ("15863", "alf Per"),
}
NAMES = {  # The catalog's other names for the same stars.
    "head of Cassiopeia": "1",
    "Schedir": "2",
    "breast of Cassiopeia": "2",
    "bright star in back or breast of Cassiopeia": "2",
    "third star of Cassiopeia (Gemma)": "3",
    "bend of Cassiopeia": "4",
    "bright star in loins of Cassiopeia, no. 4": "4",
    "knee of Cassiopeia": "5",
    "star at knees of Cassiopeia": "5",
    "leg of Cassiopeia (Digges)": "6",
    "eleventh star of Cassiopeia (Gemma)": "11",
    "eleventh star of Cassiopeia (Camerarius)": "11",
    "eleventh star of Cassiopeia (Raimondo discussion)": "11",
    "foot of seat of Cassiopeia (Digges)": "11",
    "throne of Cassiopeia": "12",
    "bright star in seat of Cassiopeia": "12",
    "middle ascent of Cassiopeia (Digges)": "12",
    "topmost star of the Chair": "12",
    "topmost star of Chair (Brahe early booklet)": "12",
    "Pole Star": "pole star",
    "pole star": "pole star",
    "Capella": "Capella",
    "bright star of Perseus (later Gemma table)": "bright star of Perseus",
}
ORDER = list(STARS)
COMPARISONS = (  # Each observer's distances: the pages, and what marks a row as theirs.
    ("Hagecius, first version", (508,), "attributed"),
    ("Hagecius, revised", (507, 509), "attributed"),
    ("Gemma, first paper", (554,), "reading"),
    ("Gemma, later account", (558,), "reading"),
    ("Muñoz", (566, 570), "reading"),
    ("Digges", (654,), "Digges column"),
)
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
COLUMNS = ("moon_below", "moon_above", "sun_below", "sun_above")
POLAR = ((29, 11, 46), (28, 6, 32), (28, 15, 49), (28, 12, 57))  # P. 430, in the same columns.
LAYOUT = (  # The table of p. 436 as printed.
    ("pole star", ((26, 12, 10), (25, 6, 56), (25, 16, 13), (25, 13, 21))),
    ("11", ((0, 57, 36), (1, 36, 33), (1, 29, 9), (1, 31, 22))),
    ("4", ((4, 29, 17), (5, 6, 20), (5, 0, 28), (5, 2, 15))),
    ("12", ((4, 26, 2), (5, 25, 22), (5, 16, 46), (5, 19, 26))),
    ("3", ((6, 1, 38), (6, 58, 43), (6, 50, 28), (6, 53, 0))),
    ("2", ((6, 54, 47), (7, 57, 3), (7, 48, 8), (7, 50, 53))),
    ("1", ((9, 24, 32), (10, 28, 35), (10, 19, 28), (10, 22, 17))),
)
ANGLES = ("longitude", "latitude", "right_ascension", "declination")
QUANTITIES = dict(
    zip(
        ANGLES,
        ("ecliptic_longitude", "ecliptic_latitude", "right_ascension", "declination"),
        strict=True,
    )
)


def angle_fields(*names):
    return [f"{name}{part}" for name in names for part in ("_id", "", "_arcseconds_exact")]


FIELDS = {
    "distances": [
        "star",
        "hip",
        "designation",
        "name",
        "id",
        "printed_page",
        "expression",
        "distance_arcseconds_exact",
        "repeats",
        "repeat_pages",
    ],
    "series": [
        "series",
        "star",
        "hip",
        "designation",
        "name",
        "id",
        "printed_page",
        "date",
        "expression",
        "distance_arcseconds_exact",
    ],
    "stars": [
        "star",
        "hip",
        "designation",
        "name",
        "printed_page",
        "sign",
        "right_ascension_status",
        *angle_fields(*ANGLES),
    ],
    "places": [
        "kind",
        "number",
        "printed_page",
        "sign",
        *angle_fields(*ANGLES, "lowest_altitude"),
    ],
    "altitudes": [
        "kind",
        "id",
        "printed_page",
        "date",
        "daypart",
        "clock",
        "clock_seconds_exact",
        "expression",
        "altitude_arcseconds_exact",
    ],
    "table": [
        "star",
        "hip",
        "designation",
        "printed_page",
        *[f"{column}{part}" for column in COLUMNS for part in ("_id", "_arcseconds_exact")],
        "right_ascension_id",
        "right_ascension_arcseconds_exact",
        "declination_id",
        "declination_arcseconds_exact",
        "polar_distance_id",
        "polar_distance_arcseconds_exact",
    ],
}


def key_of(name):
    """Tycho's number or name for the star the catalog names, or nothing for another point."""
    found = (name or "").removeprefix("Cassiopeia plate star ")
    return found if found in STARS else NAMES.get(name)


def rows_of(db, source, where, *values):
    found = db.execute(
        f"""SELECT id, printed_page, quantity, role, subject, reference_object, expression,
                   status, value_exact, event_id
            FROM catalogue WHERE source_id = ? AND {where}
            ORDER BY CAST(printed_page AS INTEGER), id""",
        (source, *values),
    ).fetchall()
    fields = (
        "id",
        "page",
        "quantity",
        "role",
        "subject",
        "reference",
        "expression",
        "status",
        "value",
        "event",
    )
    return [dict(zip(fields, row, strict=True)) for row in found]


def intervals(db, source, low, high):
    """Each distance of the new star from a star this study knows, on a range of pages."""
    found = rows_of(
        db,
        source,
        """quantity = 'angular_separation' AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?
           AND (subject = ? OR reference_object = ?)""",
        low,
        high,
        NOVA,
        NOVA,
    )
    for row in found:
        other = row["reference"] if row["subject"] == NOVA else row["subject"]
        row["name"], row["star"] = other, key_of(other)
    return [row for row in found if row["star"] and row["value"] is not None]


def shown(row, **more):
    hip, designation = STARS[row["star"]]
    return {
        "star": row["star"],
        "hip": hip,
        "designation": designation,
        "name": row["name"],
        "id": row["id"],
        "printed_page": row["page"],
        "expression": clean(row["expression"]),
        "distance_arcseconds_exact": row["value"],
        **more,
    }


def stated(db, row):
    """The name the table of p. 344 gives the star of a row."""
    for note in notes(db, row["id"]):
        if "reference_name_as_stated" in note:
            return note["reference_name_as_stated"]
    raise ValueError(f"no name for {row['name']}")


def distances(db):
    table = {row["star"]: row for row in intervals(db, BOOK, DISTANCES, DISTANCES)}
    if "pole star" not in table:
        table["pole star"] = next(
            row for row in intervals(db, BOOK, POLE_STAR, POLE_STAR) if row["star"] == "pole star"
        )
    later = intervals(db, BOOK, DISTANCES + 1, 9999)
    lines = []
    for star in ORDER:
        if star not in table:
            continue
        row = table[star]
        again = [
            other
            for other in later
            if other["star"] == star
            and other["id"] != row["id"]
            and other["role"]
            != "reduction"  # A computed figure that happens to agree is no quotation.
            and Fraction(other["value"]) == Fraction(row["value"])
        ]
        name = "the pole star" if star == "pole star" else stated(db, row)
        pages = sorted({int(other["page"]) for other in again})
        lines.append(
            shown(row, name=name, repeats=len(again), repeat_pages=" ".join(map(str, pages)))
        )
    return lines


def attributed(db, row, start):
    return any(
        str(note.get("source_attribution", "")).startswith(start) for note in notes(db, row["id"])
    )


def one_each(rows):
    """One row for each star; two figures for one star are a defect of the rule."""
    found = {}
    for row in rows:
        kept = found.setdefault(row["star"], row)
        if Fraction(kept["value"]) != Fraction(row["value"]):
            raise ValueError(f"two figures for star {row['star']} on p. {row['page']}")
    return sorted(found.values(), key=lambda row: ORDER.index(row["star"]))


def log_series(db):
    """The log's distances by day; two figures for one star are the larger and the smaller."""
    days = {}
    for row in intervals(db, LOG, LOG_PAGE, LOG_PAGE):
        day = date_claim(db, row["id"])[0]
        days.setdefault(day, {}).setdefault(row["star"], []).append(row)
    lines = []
    for day in sorted(days):
        name = f"Tycho, log of {MONTHS[day.month - 1]} {day.day}, {day.year}"
        ranked = {
            star: sorted(found, key=lambda row: Fraction(row["value"]), reverse=True)
            for star, found in days[day].items()
        }
        for place, label in enumerate((", larger figure", ", smaller figure")):
            for star in ORDER:
                found = ranked.get(star, [])
                if len(found) == 2:
                    lines.append(shown(found[place], series=name + label, date=day.isoformat()))
                elif len(found) == 1 and place == 0:
                    lines.append(shown(found[0], series=name, date=day.isoformat()))
                elif len(found) > 2:
                    raise ValueError(f"{len(found)} figures for star {star} on {day}")
    return lines


def series(db):
    booklet = [
        row for row in intervals(db, BOOK, BOOKLET, BOOKLET) if row["role"] == "adopted_value"
    ]
    lines = [shown(row, series="Tycho, booklet of 1573", date="") for row in one_each(booklet)]
    lines += log_series(db)
    for name, pages, mark in COMPARISONS:
        found = [row for page in pages for row in intervals(db, BOOK, page, page)]
        if mark == "attributed":
            found = [row for row in found if attributed(db, row, name.split(",")[0])]
        elif mark == "reading":
            found = [row for row in found if row["role"] == "recorded_reading"]
        elif mark == "Digges column":
            found = [
                row for row in found if "°" in row["expression"] and "|" not in row["expression"]
            ]
        lines += [shown(row, series=name, date="") for row in one_each(found)]
    return lines


def angle(row, name):
    return {
        f"{name}_id": row["id"],
        name: clean(row["expression"]),
        f"{name}_arcseconds_exact": row["value"] if row["status"] == "exact" else "",
    }


def stars(db, names):
    found = rows_of(
        db,
        BOOK,
        """CAST(printed_page AS INTEGER) = ? AND reference_object IS NULL
           AND subject LIKE 'Cassiopeia plate star %'""",
        PLACES,
    )
    lines = []
    for star in ORDER:
        mine = {row["quantity"]: row for row in found if key_of(row["subject"]) == star}
        if not mine:
            continue
        hip, designation = STARS[star]
        line = {
            "star": star,
            "hip": hip,
            "designation": designation,
            "name": names[star],
            "printed_page": PLACES,
            "sign": sign_of(mine["ecliptic_longitude"]["expression"]),
            "right_ascension_status": mine["right_ascension"]["status"],
        }
        for name, quantity in QUANTITIES.items():
            line.update(angle(mine[quantity], name))
        lines.append(line)
    return lines


def frame_sign(db, identifier):
    """The sign the catalog records for a longitude that is printed without one."""
    found = db.execute(
        """SELECT x.value_json FROM quantity_contexts q JOIN contexts x
           ON x.context_id = q.context_id AND x.scope_id = q.scope_id
           WHERE q.id = ? AND x.kind = 'source_coordinate_frame'""",
        (identifier,),
    ).fetchall()
    signs = {json.loads(value).get("zodiac_sign") for (value,) in found} - {None}
    if len(signs) != 1:
        raise ValueError(f"no single sign for {identifier}")
    return [name for name, _symbol in SIGNS].index(signs.pop())


def places(db):
    own = (
        "subject = ? AND reference_object IS NULL AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?"
    )
    found = rows_of(db, BOOK, own + " AND role = 'reduction'", NOVA, *DETERMINATIONS)
    events = {}
    for row in found:
        if row["quantity"] in ("ecliptic_longitude", "ecliptic_latitude"):
            events.setdefault((int(row["page"]), row["event"]), {})[row["quantity"]] = row
    lines = []
    for number, (key, pair) in enumerate(sorted(events.items()), start=1):
        line = {
            "kind": "determination",
            "number": number,
            "printed_page": key[0],
            "sign": frame_sign(db, pair["ecliptic_longitude"]["id"]),
        }
        line.update(angle(pair["ecliptic_longitude"], "longitude"))
        line.update(angle(pair["ecliptic_latitude"], "latitude"))
        lines.append(line)
    signs = {line["sign"] for line in lines}
    found = rows_of(db, BOOK, own + " AND role = 'adopted_value'", NOVA, ADOPTED, ADOPTED)
    line = {"kind": "adopted", "number": "", "printed_page": ADOPTED, "sign": signs.pop()}
    for name, quantity in QUANTITIES.items():
        mine = [row for row in found if row["quantity"] == quantity]
        if (
            name == "longitude"
        ):  # The other longitude there is the degree that culminates with the star.
            mine = [row for row in mine if sign_of(row["expression"]) == line["sign"]]
        (row,) = mine
        line.update(angle(row, name))
    lines.append(line)
    found = rows_of(db, BOOK, own + " AND role = 'historical_input'", NOVA, INPUTS[0], INPUTS[0])
    line = {"kind": "table input", "number": "", "printed_page": INPUTS[0], "sign": ""}
    for name in ("right_ascension", "declination"):
        (row,) = [row for row in found if row["quantity"] == name]
        line.update(angle(row, name))
    (row,) = rows_of(
        db,
        BOOK,
        own + " AND role = 'adopted_value' AND quantity = 'altitude'",
        NOVA,
        INPUTS[1],
        INPUTS[1],
    )
    line.update(angle(row, "lowest_altitude"))
    lines.append(line)
    return lines


def altitudes(db):
    found = rows_of(db, BOOK, "CAST(printed_page AS INTEGER) = ?", ALTITUDES)
    clocks = {row["event"]: row for row in found if row["quantity"] == "recorded_clock"}
    (pole,) = rows_of(
        db,
        BOOK,
        """CAST(printed_page AS INTEGER) = ? AND quantity = 'altitude' AND role = 'adopted_value'
           AND subject = 'site pole elevation'""",
        POLE,
    )
    lines = []
    for row in found:
        if row["quantity"] != "altitude" or row["subject"] != NOVA:
            continue
        upper = Fraction(row["value"]) > Fraction(pole["value"])
        line = {
            "id": row["id"],
            "printed_page": row["page"],
            "expression": clean(row["expression"]),
            "altitude_arcseconds_exact": row["value"],
        }
        if row["role"] == "recorded_reading":
            day, daypart, _calendar, _problem = date_claim(db, row["id"])
            clock = clocks[row["event"]]
            line.update(
                kind="upper" if upper else "lower",
                date=day.isoformat(),
                daypart=daypart,
                clock=clean(clock["expression"]),
                clock_seconds_exact=clock["value"],
            )
        else:
            line.update(kind="adopted upper" if upper else "adopted lower", date="")
        lines.append(line)
    lines.sort(key=lambda line: (line["date"] == "", line["date"], line["kind"]))
    lines.append(
        {
            "kind": "pole",
            "id": pole["id"],
            "printed_page": pole["page"],
            "date": "",
            "expression": clean(pole["expression"]),
            "altitude_arcseconds_exact": pole["value"],
        }
    )
    return lines


def printed(rows, figure, what):
    """The one catalog row that holds a figure of the printed table."""
    degrees, minutes, seconds = figure
    value = degrees * 3600 + minutes * 60 + seconds
    found = [row for row in rows if Fraction(row["value"]) == value]
    if len(found) != 1:
        raise ValueError(f"{len(found)} catalog rows for {figure} of {what}")
    return found[0]


def table(db, places_of):
    sides = [
        row
        for row in rows_of(
            db,
            BOOK,
            """CAST(printed_page AS INTEGER) = ? AND quantity = 'angular_separation'
               AND subject = ? AND reference_object = 'celestial pole'""",
            SIDES,
            NOVA,
        )
    ]
    line = {"star": "celestial pole", "hip": "", "designation": "", "printed_page": SIDES}
    for column, figure in zip(COLUMNS, POLAR, strict=True):
        row = printed(sides, figure, "the pole")
        line.update({f"{column}_id": row["id"], f"{column}_arcseconds_exact": row["value"]})
    lines = [line]
    found = intervals(db, BOOK, TABLE, TABLE)
    pole_star = {
        row["quantity"]: row
        for row in rows_of(
            db,
            BOOK,
            "CAST(printed_page AS INTEGER) = ? AND subject = 'Pole Star' AND reference_object IS NULL",
            SIDES,
        )
    }
    (complement,) = rows_of(
        db,
        BOOK,
        """CAST(printed_page AS INTEGER) = ? AND quantity = 'angular_separation'
           AND subject = 'Pole Star' AND reference_object = 'celestial pole'""",
        SIDES,
    )
    for star, figures in LAYOUT:
        hip, designation = STARS[star]
        line = {"star": star, "hip": hip, "designation": designation, "printed_page": TABLE}
        mine = [row for row in found if row["star"] == star]
        for column, figure in zip(COLUMNS, figures, strict=True):
            row = printed(mine, figure, star)
            line.update({f"{column}_id": row["id"], f"{column}_arcseconds_exact": row["value"]})
        for name in ("right_ascension", "declination"):
            if star == "pole star":
                line[f"{name}_id"] = pole_star[name]["id"]
                line[f"{name}_arcseconds_exact"] = pole_star[name]["value"]
                line["polar_distance_id"] = complement["id"]
                line["polar_distance_arcseconds_exact"] = complement["value"]
            else:
                line[f"{name}_id"] = places_of[star][f"{name}_id"]
                line[f"{name}_arcseconds_exact"] = places_of[star][f"{name}_arcseconds_exact"]
        lines.append(line)
    return lines


def select(db):
    own = distances(db)
    reference = stars(db, {line["star"]: line["name"] for line in own})
    return {
        "distances": own,
        "series": series(db),
        "stars": reference,
        "places": places(db),
        "altitudes": altitudes(db),
        "table": table(db, {line["star"]: line for line in reference}),
    }


def main():
    with closing(sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)) as db:
        found = select(db)
    for name, rows in found.items():
        write(HERE / f"new-star-{name}.csv", FIELDS[name], rows)
    print(", ".join(f"{len(rows)} {name}" for name, rows in found.items()))


if __name__ == "__main__":
    main()
