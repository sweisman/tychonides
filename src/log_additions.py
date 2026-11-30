"""Add a value that an edition of Tycho's logs prints and the catalogue does not hold.

Intake passed over some printed values, among them times set in list rows and quoted blocks. A
reviewed addition brings one in as intake leaves a value of the narrative that it could not
interpret: the printed expression alone, with no type and no number. It is dated as a reading
that the catalogue already holds under the same printed heading is dated, or left undated with
it, and it carries a record of the review that added it. A reviewed interpretation may give it
a type afterwards.

Each decision names lines of the bound edition. The text is read at apply time and only the
reviewed label, the heading and the statement are stored with the catalogue.

The printed page comes from the page marks of the edition. An edition that prints none takes
the page of a reading that the catalogue holds and the addition's own line prints, or of two
such readings with one page, printed above the line and below it. Those readings are stored
with the addition, and the line alone is then set against what the page holds.
"""

from collections import Counter
from collections.abc import Iterable, Mapping
import hashlib
import json
import re

from .catalog import identity
from .catalog_release import encoded
from .catalog_revisions import flat, reviewed_basis
from .event_phases import printed_eclipse
from .normalization import normalize_quantity
from .public_context_projection import value_hash

ADDITION = "reviewed_log_addition"
RECORD_TYPE = "Reviewed addition of a printed log value"
PAGE = re.compile(r"\(printed p\. (\d+)\)")
NUMERAL = re.compile(r"\d|[¼½¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]")


def added_reading(decision):
    """The reading as intake leaves a value of the narrative that it could not interpret."""
    expression = decision["source_expression"]
    start, end = decision["occurrence"]
    identifier = identity(
        "assertion",
        decision["volume"],
        decision["edition_sha256"],
        decision["line"],
        f"reviewed-addition|{start}|{end}",
    )
    row = dict(
        id=identifier,
        volume=decision["volume"],
        printed_page=decision["printed_page"],
        quantity="unclassified_numeric_expression",
        subject="unassigned narrative entry",
        reference=None,
        role="unresolved",
        direction=None,
        event_id=None,
        series_id=None,
        record_status=None,
        ordinal=None,
        variant_of_id=None,
        flags=["source_notation_unresolved"],
        numeric_expression_original=expression,
        source_date_claim_ids=[decision["heading"]["date"]["claim_id"]]
        if "date" in decision["heading"]
        else [],
    )
    row["normalized"] = normalize_quantity(dict(row, source_expression=expression, components={}))
    return row


def page_of(lines, line):
    """The printed page whose marker stands last at or above the line, and the lines of that page."""
    first = next((number for number in range(line, 0, -1) if PAGE.search(lines[number - 1])), None)
    if first is None:
        return None, []
    last = next(
        (number for number in range(first + 1, len(lines) + 1) if PAGE.search(lines[number - 1])),
        len(lines) + 1,
    )
    return int(PAGE.search(lines[first - 1])[1]), lines[first - 1 : last - 1]


def page_witnesses(decision, line):
    """The held readings that give the page of a line without page marks, each with its line.

    Either one reading that the line itself prints (page_reading), or one printed above the line
    and one below it (page_between): lines between two readings of one page are on that page.
    """
    own, about = decision.get("page_reading"), decision.get("page_between")
    if (own is None) == (about is None):
        return []
    if about is None:
        return [(own, line)]
    if (
        type(about) is not list
        or len(about) != 2
        or any(
            type(item) is not dict
            or set(item) != {"quantity_id", "line"}
            or type(item["line"]) is not int
            for item in about
        )
        or not about[0]["line"] < line < about[1]["line"]
    ):
        return []
    return [(item["quantity_id"], item["line"]) for item in about]


def witnessed_page(db, source, lines, identifier, number):
    """The printed page of a reading that the catalogue holds and the stated line prints."""
    held = db.execute(
        "SELECT expression, printed_page FROM quantities WHERE id=? AND source_id=?",
        (identifier if type(identifier) is str else None, source),
    ).fetchone()
    if (
        held is None
        or not 1 <= number <= len(lines)
        or not flat(held[0])
        or flat(held[0]) not in flat(lines[number - 1])
    ):
        return None
    return held[1]


def checked(db, decision, editions):
    """Check one addition against its edition and the catalogue, and return what it will write."""
    volume, source, line = decision["volume"], decision["source_id"], decision["line"]
    expression, page = decision["source_expression"], decision["printed_page"]
    edition = editions.get(source)
    if (
        type(volume) is not int
        or not 10 <= volume <= 13
        or source != f"tycho-oo-{volume}"
        or db.execute("SELECT 1 FROM sources WHERE id=? AND volume=?", (source, volume)).fetchone()
        is None
        or edition is None
        or edition["sha256"] != decision["edition_sha256"]
        or type(line) is not int
        or not 1 <= line <= len(edition["lines"])
    ):
        raise ValueError("Addition names no line of its bound edition")
    lines = edition["lines"]
    text = lines[line - 1]
    start, end = decision["occurrence"]
    if (
        type(start) is not int
        or type(end) is not int
        or not 0 <= start < end <= len(text)
        or text[start:end] != expression
        or expression != expression.strip()
        or not NUMERAL.search(expression)
    ):
        raise ValueError("The line does not print the added expression at the stated place")
    printed, leaf = page_of(lines, line)
    witnesses = page_witnesses(decision, line)
    if "page_reading" in decision or "page_between" in decision:
        # An edition that prints no page marks takes the page of readings that the catalogue
        # holds, and the line alone then stands for the page.
        marked = printed is not None or any(PAGE.search(other) for other in lines)
        pages = {witnessed_page(db, source, lines, *witness) for witness in witnesses}
        printed = None
        if not marked and len(pages) == 1 and None not in pages:
            (printed,), leaf = pages, [text]
    if type(page) is not int or printed != page:
        raise ValueError("The added reading is not on the stated printed page")
    wanted = flat(expression)
    held = sum(
        wanted in flat(other)
        for (other,) in db.execute(
            "SELECT expression FROM quantities WHERE source_id=? AND printed_page=?",
            (source, page),
        )
    )
    under = decision["heading"]
    reading = under["quantity_id"]
    anchor = db.execute("SELECT source_id FROM quantities WHERE id=?", (reading,)).fetchone()
    claims = db.execute(
        "SELECT d.id, d.data_json FROM quantity_dates q JOIN dates d ON d.id=q.date_id "
        "WHERE q.quantity_id=?",
        (reading,),
    ).fetchall()
    if (
        anchor != (source,)
        or len(claims) > 1
        or set(under) - {"quantity_id", "heading", "year_heading", "date"}
    ):
        raise ValueError(
            "The reading under the heading is not one log reading with one date at most"
        )
    # The addition is dated as the reading under its heading is, or left undated with it.
    stated = under.get("date")
    held_date = json.loads(claims[0][1]) if claims else None
    if (stated is None) != (held_date is None) or (
        stated is not None
        and (
            set(stated) != {"claim_id", "year", "month", "day"}
            or stated["claim_id"] != claims[0][0]
            or any(held_date.get(part) != stated[part] for part in ("year", "month", "day"))
        )
    ):
        raise ValueError("The stated date differs from the date of the reading under the heading")
    basis = reviewed_basis(decision, editions, [expression])
    if line not in decision["basis"]["lines"]:
        raise ValueError("An addition cites the line that prints it")
    cited = [flat(lines[number - 1]) for number in decision["basis"]["lines"]]
    heading, above = flat(under.get("heading") or ""), flat(under.get("year_heading") or "")
    if stated is not None:
        names = {key: under[key] for key in ("heading", "year_heading") if key in under}
        printed_date = printed_eclipse(
            dict(names, year=stated["year"], month=stated["month"], day=stated["day"]), cited
        )
    else:
        printed_date = (
            heading
            and ("year_heading" in under) == bool(above)
            and any(heading in text for text in cited)
            and (not above or any(above in text for text in cited))
        )
    if not printed_date:
        raise ValueError("Cited lines do not print the heading and its date")
    claim = claims[0][0] if claims else None
    scopes = sorted(
        scope
        for (scope,) in db.execute(
            "SELECT DISTINCT scope_id FROM quantity_contexts WHERE id=?", (reading,)
        )
    )
    dated = [
        scope
        for (scope,) in db.execute(
            "SELECT scope_id FROM quantity_contexts WHERE id=? AND context_id=? ORDER BY scope_id",
            (reading, claim),
        )
    ]
    if not scopes:
        raise ValueError("The reading under the heading has no scope for a reviewed context")
    row = added_reading(decision)
    if db.execute("SELECT 1 FROM quantities WHERE id=?", (row["id"],)).fetchone():
        raise ValueError("The catalogue already holds this addition: " + row["id"])
    value = dict(record_type=RECORD_TYPE, review=ADDITION, heading=heading, basis=basis)
    if above:
        value["year_heading"] = above
    if "page_reading" in decision:
        value["page_reading"] = witnesses[0][0]
    elif witnesses:
        value["page_between"] = [identifier for identifier, _ in witnesses]
    return dict(
        row=row,
        expression=expression,
        source=source,
        page=page,
        # Where a line stands for its page, each line is counted by itself.
        key=(source, page, wanted, line) if witnesses else (source, page, wanted),
        held=held,
        on_page=sum(flat(other).count(wanted) for other in leaf),
        scope=dated[0] if dated else scopes[0],
        date_context=claim if dated else None,
        value=value,
        locus="locus-" + value_hash([source, decision["edition_sha256"], line])[:24],
    )


def apply_log_additions(db, decisions: Iterable[dict], editions: Mapping):
    """Add reviewed values of the log editions that the catalogue does not hold."""
    plans = [checked(db, decision, editions) for decision in decisions]
    identifiers = [plan["row"]["id"] for plan in plans]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("An addition is made twice")
    adding = Counter(plan["key"] for plan in plans)
    for plan in plans:
        # The page must print the expression more often than the catalogue holds it.
        if plan["on_page"] < plan["held"] + adding[plan["key"]]:
            raise ValueError("The catalogue already holds this expression on its page")
    for plan in plans:
        row, source, scope, page = plan["row"], plan["source"], plan["scope"], plan["page"]
        identifier, claims = row["id"], row["source_date_claim_ids"]
        scientific = dict(
            numeric_expression_original=plan["expression"],
            ordinal=None,
            source_date_claim_ids=claims,
            variant_of_id=None,
        )
        db.execute(
            "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                row["volume"],
                page,
                plan["expression"],
                row["role"],
                None,
                None,
                encoded(row),
                encoded({}),
                encoded(None),
                source,
                None,
                identifier,
                None,
                encoded(scientific),
                None,
            ),
        )
        normalized = row["normalized"]
        db.execute(
            "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                0,
                row["quantity"],
                row["subject"],
                None,
                normalized["status"],
                normalized.get("unit"),
                normalized.get("magnitude"),
                normalized.get("signed_magnitude"),
                encoded(normalized),
                encoded({}),
                encoded(row["flags"]),
                None,
            ),
        )
        for claim in claims:
            db.execute("INSERT INTO quantity_dates VALUES (?,?)", (identifier, claim))
        if plan["date_context"]:
            db.execute(
                "INSERT INTO quantity_contexts VALUES (?,?,?)",
                (identifier, plan["date_context"], scope),
            )
        value, locus = plan["value"], plan["locus"]
        digest = hashlib.sha256(encoded([ADDITION, identifier, value]).encode()).hexdigest()
        stem = identifier.rsplit("-", 1)[0]
        context = "context-" + stem.removeprefix("assertion-") + "-" + digest[:20]
        db.execute(
            "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
            (
                context,
                scope,
                "source_observation_context",
                encoded(value),
                source,
                encoded(dict(role="source_evidence_pages", source_locus_ids=[locus])),
            ),
        )
        db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (identifier, context, scope))
        existing = db.execute("SELECT data_json FROM source_loci WHERE id=?", (locus,)).fetchone()
        record = (
            json.loads(existing[0])
            if existing
            else dict(id=locus, source_id=source, quantity_ids=[], context_ids=[])
        )
        if record.get("printed_page") not in (None, page) or record["source_id"] != source:
            raise ValueError("The line of the addition has another printed page: " + identifier)
        record.update(
            printed_page=page,
            page_basis="reviewed_quantity_citation",
            status="mapped_source_page",
            quantity_ids=sorted([*record.get("quantity_ids", []), identifier]),
            context_ids=sorted(
                [*record.get("context_ids", []), dict(context_id=context, scope_id=scope)],
                key=lambda link: (link["context_id"], link["scope_id"]),
            ),
        )
        db.execute(
            "INSERT OR REPLACE INTO source_loci VALUES (?,?,?,?,?)",
            (locus, source, page, record["status"], encoded(record)),
        )
        db.execute("INSERT INTO locus_quantities VALUES (?,?)", (locus, identifier))
        db.execute("INSERT INTO locus_contexts VALUES (?,?,?)", (locus, context, scope))
    return identifiers
