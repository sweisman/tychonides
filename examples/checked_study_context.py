"""Compare a public study input with the source review stored in the SQLite release."""

import json
import sys


def has_study_contexts(db):
    row = db.execute("SELECT value_json FROM metadata WHERE key='release_id'").fetchone()
    if not row:
        raise ValueError("The catalog has no release ID")
    release = json.loads(row[0])
    version = tuple(map(int, release.removeprefix("tychonides-").split(".")))
    if version < (1, 4, 8):
        print(
            f"{release} predates the study contexts. Checking source quantities against the frozen selection.",
            file=sys.stderr,
        )
        return False
    return True


def check_context(db, identifier, study, expected, optional=False):
    rows = db.execute(
        "SELECT c.value_json FROM quantity_contexts q JOIN contexts c USING(context_id,scope_id) "
        "WHERE q.id=? AND json_extract(c.value_json,'$.review')='study_context' "
        "AND json_extract(c.value_json,'$.study')=?",
        (identifier, study),
    ).fetchall()
    if optional and not rows:
        return False
    if len(rows) != 1:
        raise ValueError(f"Expected one {study} context for {identifier}, found {len(rows)}")
    context = json.loads(rows[0][0])
    for field, value in expected.items():
        if context.get(field, "") != value:
            raise ValueError(f"{study} context differs at {identifier}, field {field}")
    return True
