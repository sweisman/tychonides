"""Bind a printed observing or calculation time to a particular historical reading."""

import json
import re

from .catalog_revisions import current_reading, flat, reviewed_basis
from .event_phases import TIMES, attach_reviewed_context
from .public_context_projection import value_hash

REVIEW = "reviewed_timed_reading"


def printed_field(lines, line, column, expression):
    if type(line) is not int or not 1 <= line <= len(lines):
        return False
    text = lines[line - 1].strip()
    if column is not None:
        fields = text.strip("|").split("|")
        if not text.startswith("|") or type(column) is not int or not 1 <= column <= len(fields):
            return False
        text = fields[column - 1]
    return bool(re.search(r"(?<!\d)" + re.escape(flat(expression)) + r"(?!\d)", flat(text)))


def apply_timed_readings(db, decisions, editions):
    done = []
    for decision in decisions:
        identifier, clock_id = decision["quantity_id"], decision["clock_id"]
        reading, clock = (current_reading(db, key) for key in (identifier, clock_id))
        source, use = decision["source_id"], decision["clock_use"]
        if (
            identifier == clock_id
            or source != reading["source_id"]
            or source != clock["source_id"]
            or reading["printed_page"] != decision["printed_page"]
            or clock["printed_page"] != decision["clock_printed_page"]
            or use not in {"observing_clock", "calculation_epoch"}
            or clock["quantity"] not in TIMES
            or clock["unit"] != "second_of_time"
            or clock["status"] != "exact"
        ):
            raise ValueError("Timing review names incompatible readings")
        basis = reviewed_basis(decision, editions, [reading["expression"], clock["expression"]])
        lines = editions[source]["lines"]
        line, clock_line = decision["line"], decision["clock_line"]
        dates = []
        for n, column, row, key in (
            (line, decision["column"], reading, identifier),
            (clock_line, decision["clock_column"], clock, clock_id),
        ):
            if n not in decision["basis"]["lines"] or not printed_field(
                lines, n, column, row["expression"]
            ):
                raise ValueError("Timed reading differs from its cited field")
            loci = db.execute(
                "SELECT locus_id FROM locus_quantities WHERE quantity_id=?", (key,)
            ).fetchall()
            if loci:
                candidates = set()
                for sha in (decision["edition_sha256"], decision.get("locus_edition_sha256")):
                    token = [source, sha, n]
                    for suffix in ([], ["reviewed_page", row["printed_page"]]):
                        candidates.add("locus-" + value_hash(token + suffix)[:24])
                if not any(locus in candidates for (locus,) in loci):
                    raise ValueError("Reading is anchored to another source line")
            claims = [
                json.loads(data)
                for (data,) in db.execute(
                    "SELECT d.data_json FROM quantity_dates q JOIN dates d ON d.id=q.date_id "
                    "WHERE q.quantity_id=?",
                    (key,),
                )
            ]
            dates.append(
                {
                    tuple(d.get(k) for k in ("year", "month", "day"))
                    for d in claims
                    if all(d.get(k) is not None for k in ("year", "month", "day"))
                }
            )
        if all(dates) and dates[0].isdisjoint(dates[1]):
            raise ValueError("Clock and reading have different dates")
        exists = db.execute(
            "SELECT 1 FROM quantity_contexts q JOIN contexts c USING(context_id,scope_id) "
            "WHERE q.id=? AND json_extract(c.value_json,'$.review')=? "
            "AND json_extract(c.value_json,'$.clock_use')=?",
            (identifier, REVIEW, use),
        ).fetchone()
        if exists:
            raise ValueError("Reading already has a reviewed clock for this use")
        value = dict(
            record_type="Printed time associated with a reading",
            review=REVIEW,
            clock_quantity_id=clock_id,
            clock_use=use,
            basis=basis,
        )
        attach_reviewed_context(db, identifier, source, value)
        done.append(identifier)
    return done


def validate_timed_readings(db):
    """A public time association must point to a same-source time in seconds."""
    for source, key, use in db.execute(
        "SELECT c.source_id,json_extract(c.value_json,'$.clock_quantity_id'),"
        "json_extract(c.value_json,'$.clock_use') FROM contexts c "
        "WHERE json_extract(c.value_json,'$.review')=?",
        (REVIEW,),
    ):
        row = db.execute(
            "SELECT source_id,quantity,status,unit FROM catalogue WHERE id=?", (key,)
        ).fetchone()
        if (
            not row
            or row[0] != source
            or row[1] not in TIMES
            or row[2] != "exact"
            or row[3] != "second_of_time"
            or use not in {"observing_clock", "calculation_epoch"}
        ):
            raise ValueError("Invalid public time association")
