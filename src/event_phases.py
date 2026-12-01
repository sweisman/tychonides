"""Record the phase of an eclipse that the printed page names beside a time.

A phase review changes no reading. It adds one context to a time that the catalogue already
holds: the contact or the middle that the page names for it, the printed words that name it,
and the eclipse as its heading prints it. The tables of eclipses in the supplementary books
record their contacts in the same form.

Each decision names lines of the bound edition. The text is read at apply time and only the
reviewed label, the heading and the statement are stored with the catalogue.
"""

from collections.abc import Iterable, Mapping
import hashlib
import json
import re

from .catalog_release import encoded
from .catalog_revisions import current_reading, flat, reviewed_basis
from .date_claims import MONTHS

EVENT_PHASE = "reviewed_event_phase"
RECORD_TYPE = "Printed eclipse contact phase"
PHASES = ("beginning", "immersion", "emersion", "end", "middle")
BODIES = ("Moon", "Sun")
# A time whose use intake left unresolved may take a phase: the phase is what the page says of it.
TIMES = (
    "annotated_time",
    "calculation_epoch",
    "inferred_time",
    "recorded_clock",
    "unclassified_time",
)
WORD = re.compile(r"[^\W\d_]{3,}")
HELD = (
    "SELECT 1 FROM quantity_contexts q JOIN contexts c "
    "ON c.context_id=q.context_id AND c.scope_id=q.scope_id "
    "WHERE q.id=? AND json_extract(c.value_json,'$.review')=?"
)


def prints_number(text, value):
    """Whether the text prints the number by itself, not as digits of a longer one."""
    return re.search(rf"(?<!\d){value}(?!\d)", text) is not None


def names_month(text, month):
    """Whether a word of the text names the month, in full or cut short."""
    names = [alias for alias, index in MONTHS.items() if index == month]
    return any(
        word == name or name.startswith(word) or (len(name) >= 5 and word.startswith(name))
        for word in WORD.findall(text.upper())
        for name in names
    )


def printed_eclipse(eclipse, cited):
    """Return the heading, the heading of the year, the place and the date, as the lines print them."""
    keys = set(eclipse)
    if keys - {"year_heading", "place"} != {"year", "month", "day", "heading"}:
        return None
    year, month, day = (eclipse[key] for key in ("year", "month", "day"))
    heading = flat(eclipse["heading"] or "")
    above = flat(eclipse.get("year_heading") or "")
    place = flat(eclipse.get("place") or "")
    if (
        any(type(part) is not int for part in (year, month, day))
        or not 1 <= year <= 9999
        or not heading
        or ("year_heading" in keys) != bool(above)
        or ("place" in keys) != bool(place)
        or not any(heading in line for line in cited)
        or (above and not any(above in line for line in cited))
        or (place and not any(place in line for line in cited))
        or not prints_number(heading, day)
        or not names_month(heading, month)
    ):
        return None
    # A heading gives the year in full or by its last two figures ("ANNO 78").
    where = above or heading
    if not (prints_number(where, year) or prints_number(where, f"{year % 100:02d}")):
        return None
    return heading, above, place, dict(year=year, month=month, day=day)


def apply_event_phases(db, decisions: Iterable[dict], editions: Mapping):
    """Add the phase of an eclipse that the page names to times the catalogue holds."""
    done = []
    for decision in decisions:
        identifier = decision["quantity_id"]
        current = current_reading(db, identifier)
        if (
            identifier in done
            or db.execute(HELD, (identifier, EVENT_PHASE)).fetchone()
            or decision["phase"] not in PHASES
            or decision["body"] not in BODIES
            or current["source_id"] != decision["source_id"]
            or current["printed_page"] != decision["printed_page"]
            or flat(current["expression"]) != flat(decision["source_expression"])
            or current["version"] != decision["version"]
            or current["quantity"] not in TIMES
            or current["status"] != "exact"
            or current["unit"] != "second_of_time"
        ):
            raise ValueError("Phase review differs from its frozen reading: " + identifier)
        basis = reviewed_basis(decision, editions, [current["expression"]])
        lines = editions[decision["source_id"]]["lines"]
        cited = [flat(lines[number - 1]) for number in decision["basis"]["lines"]]
        printed = printed_eclipse(decision["eclipse"], cited)
        if printed is None:
            raise ValueError("Cited lines do not print the eclipse and its date: " + identifier)
        heading, above, place, date = printed
        value = dict(
            record_type=RECORD_TYPE,
            phase=decision["phase"],
            eclipsed_body=decision["body"],
            eclipse_heading=heading,
            eclipse_date=date,
            review=EVENT_PHASE,
            basis=basis,
        )
        if above:
            value["eclipse_year_heading"] = above
        if place:
            # The page's own words for the place whose time this is, where it is not the log's own.
            value["stated_place"] = place
        attach_reviewed_context(db, identifier, decision["source_id"], value)
        done.append(identifier)
    return done


def attach_reviewed_context(db, identifier, source_id, value, *, loci=None):
    """Attach a source review to the reading and its existing public loci."""
    scopes = sorted(
        scope
        for (scope,) in db.execute(
            "SELECT DISTINCT scope_id FROM quantity_contexts WHERE id=?", (identifier,)
        )
    )
    if not scopes:
        raise ValueError("Reading has no scope for a reviewed context: " + identifier)
    scope = scopes[0]
    if loci is None:
        loci = (
            locus
            for (locus,) in db.execute(
                "SELECT locus_id FROM locus_quantities WHERE quantity_id=?", (identifier,)
            )
        )
    loci = sorted(loci)
    digest = hashlib.sha256(encoded([value["review"], identifier, value]).encode()).hexdigest()
    stem = identifier.rsplit("-", 1)[0]
    context = "context-" + stem.removeprefix("assertion-") + "-" + digest[:20]
    locator = dict(role="source_evidence_pages", source_locus_ids=loci)
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (
            context,
            scope,
            "source_observation_context",
            encoded(value),
            source_id,
            encoded(locator),
        ),
    )
    db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (identifier, context, scope))
    for locus in loci:
        db.execute("INSERT INTO locus_contexts VALUES (?,?,?)", (locus, context, scope))
        record = json.loads(
            db.execute("SELECT data_json FROM source_loci WHERE id=?", (locus,)).fetchone()[0]
        )
        if "context_ids" in record:
            record["context_ids"] = sorted(
                [*record["context_ids"], dict(context_id=context, scope_id=scope)],
                key=lambda link: (link["context_id"], link["scope_id"]),
            )
            db.execute("UPDATE source_loci SET data_json=? WHERE id=?", (encoded(record), locus))
