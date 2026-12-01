"""Attach reviewed historical table arguments and identifications to existing quantities."""

import hashlib
import json
import re
from collections import defaultdict

from .catalog_release import encoded
from .event_phases import attach_reviewed_context


def _source_matches(db, item, editions):
    if "source_event_id" in item:
        event = db.execute(
            "SELECT g.data_json FROM quantities q JOIN groups g ON g.id=q.event_id "
            "WHERE q.id=? AND q.source_id=? AND g.id=?",
            (item["id"], item["source_id"], item["source_event_id"]),
        ).fetchone()
        return bool(event and hashlib.sha256(event[0].encode()).hexdigest() == item["event_sha256"])
    if "source_context_id" in item:
        anchors = db.execute(
            "SELECT c.value_json FROM quantity_contexts q JOIN contexts c USING(context_id,scope_id) "
            "WHERE q.id=? AND q.context_id=? AND c.source_id=?",
            (item["id"], item["source_context_id"], item["source_id"]),
        ).fetchall()
        return (
            len(anchors) == 1
            and hashlib.sha256(anchors[0][0].encode()).hexdigest() == item["source_context_sha256"]
        )
    edition = editions[item["source_id"]]
    line = item["line"]
    return (
        edition["sha256"] == item["edition_sha256"]
        and type(line) is int
        and 1 <= line <= len(edition["lines"])
        and hashlib.sha256(edition["lines"][line - 1].encode()).hexdigest() == item["line_sha256"]
    )


def apply_study_contexts(db, reviews, editions):
    """Bind decisions to historical readings and reviewed lines or existing source contexts."""
    reviews = tuple(reviews)
    if not reviews:
        return
    # The working schema indexes this relationship by locus. Read it once
    # for the reviewed quantities, including when several studies reuse one.
    wanted = {item["id"] for item in reviews}
    source_loci = defaultdict(list)
    for locus, key in db.execute("SELECT locus_id,quantity_id FROM locus_quantities"):
        if key in wanted:
            source_loci[key].append(locus)
    seen = set()
    new_pages = {}
    for item in reviews:
        key, study, source = item["id"], item["study"], item["source_id"]
        reading = db.execute(
            "SELECT source_id,expression,printed_page FROM catalogue WHERE id=?", (key,)
        ).fetchone()
        if (
            (key, study) in seen
            or not re.fullmatch(r"[a-z][a-z0-9-]*", study)
            or not _source_matches(db, item, editions)
            or reading != (source, item["expression"], item["previous_page"])
        ):
            raise ValueError("Study review differs from its bound edition or quantity: " + key)
        seen.add((key, study))
        if "assign_page" in item:
            page = item["assign_page"]
            if reading[2] is not None or type(page) is not int or page < 1:
                raise ValueError("Page assignment requires an unpaged quantity: " + key)
            if new_pages.setdefault(key, page) != page:
                raise ValueError("Conflicting page assignments: " + key)
        # Only the editorially approved public object is copied. The source
        # line, digest, and protected evidence stay in the working ledger.
        public = item["context"]
        if not public or public.keys() & {"review", "study"}:
            raise ValueError("Invalid study context: " + key)
        attach_reviewed_context(
            db,
            key,
            source,
            dict(public, study=study, review="study_context"),
            loci=source_loci[key],
        )

    # A line can cross a printed page break. Set a single page for its locus
    # only when every attached quantity was independently placed on that page.
    touched = {locus for key in new_pages for locus in source_loci[key]}
    for locus in sorted(touched):
        pages = {
            new_pages.get(other)
            for (other,) in db.execute(
                "SELECT quantity_id FROM locus_quantities WHERE locus_id=?", (locus,)
            )
        }
        if len(pages) != 1 or None in pages:
            continue
        page = pages.pop()
        previous, status, data = db.execute(
            "SELECT printed_page,status,data_json FROM source_loci WHERE id=?", (locus,)
        ).fetchone()
        if previous is not None:
            if previous != page:
                raise ValueError("Reviewed page conflicts with source locus: " + locus)
            continue
        if status != "page_unestablished":
            raise ValueError("Unexpected source locus page status: " + locus)
        record = json.loads(data)
        record.update(
            printed_page=page, status="mapped_source_page", page_basis="reviewed_quantity_citation"
        )
        db.execute(
            "UPDATE source_loci SET printed_page=?,status=?,data_json=? WHERE id=?",
            (page, record["status"], encoded(record), locus),
        )
    db.executemany(
        "UPDATE quantities SET printed_page=? WHERE id=?",
        ((page, key) for key, page in sorted(new_pages.items())),
    )
