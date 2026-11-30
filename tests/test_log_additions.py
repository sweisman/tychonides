"""A reviewed addition brings in a value that a log edition prints and the catalogue did not hold."""

import hashlib
import json
import sqlite3
import unittest

from src.catalog_release import SCHEMA, encoded, source_value_hash
from src.event_phases import apply_event_phases
from src.log_additions import ADDITION, RECORD_TYPE, added_reading, apply_log_additions
from src.log_interpretations import apply_log_interpretations
from src.normalization import normalize_quantity
from src.numeric_integrity import explicit_time_components
from src.public_assertions import public_assertion

SOURCE = "tycho-oo-10"
SCOPE = "scope"
DATE = "context-v10-" + "1" * 20
HEADING = "ECLIPSIS ☽ ANNO 1577 DIE 2 APRILIS"
LATER = "OBSERUATIO ECLIPSIS LUNARIS INTER 7 ET 8 DIEM NOUEMBRIS 1584"
TIME = "8ᴴ 10ᴹ"
LINES = [
    "<!-- (printed p. 47) -->",
    "### *" + HEADING + ".*",
    "N. B. The beginning of this eclipse falls exactly at H. 7 M. 5.",
    "> Beginning of the whole obscuration — " + TIME,
    "> Beginning of the emergence — 9ᴴ 40ᴹ, and by another clock " + TIME,
    "<!-- (printed p. 48) -->",
    "> Last end of the eclipse — 10ᴴ 45ᴹ",
    "#### *" + LATER + ".*",
    "- *First beginning of the defect 11 15*",
    "- *Final end of the defect 15ᴴ 3ᴹ*",
]
TEXT = "\n".join(LINES)
SHA = hashlib.sha256(TEXT.encode()).hexdigest()
EDITIONS = {SOURCE: {"sha256": SHA, "lines": LINES}}
ANCHOR = "assertion-v10-anchor"
UNDATED = "assertion-v10-undated"
NOTE = "context-v10-" + "2" * 20
UNREAD = {
    "least_component_unit": None,
    "magnitude": None,
    "magnitude_degrees": None,
    "normalization_issue": "physical_quantity_or_units_unresolved",
    "signed_magnitude": None,
    "status": "unsupported",
    "unit": "source_numeric_expression",
}

# Why each addition of the refusal test is turned away.
REASONS = {
    "another_edition": "bound edition",
    "another_volume": "bound edition",
    "interval_off_the_expression": "stated place",
    "no_numeral": "stated place",
    "page_of_the_next_leaf": "printed page",
    "label_not_printed": "reviewed label",
    "own_line_not_cited": "reviewed label",
    "another_day": "stated date differs",
    "heading_not_cited": "heading and its date",
    "heading_without_the_day": "heading and its date",
    "missing_anchor": "not one log reading",
    "no_date_under_a_dated_reading": "stated date differs",
    "date_under_an_undated_reading": "stated date differs",
    "undated_heading_not_printed": "heading and its date",
    "another_claim": "stated date differs",
    "held_already": "already holds this expression",
    "held_within_a_longer_reading": "already holds this expression",
}


def database():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?)", (SOURCE, "", "", "", "", 10, "{}"))
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (
            DATE,
            SCOPE,
            "recorded_date",
            '{"day":2,"month_original":"APRILIS","year":1577}',
            SOURCE,
            "{}",
        ),
    )
    db.execute(
        "INSERT INTO dates VALUES (?,?)",
        (DATE, encoded(dict(id=DATE, volume=10, year=1577, month=4, day=2))),
    )
    normalized = dict(
        status="exact", unit="second_of_time", magnitude="25500", signed_magnitude=None
    )
    original = dict(
        id=ANCHOR,
        volume=10,
        printed_page=47,
        quantity="unclassified_time",
        subject="Moon",
        reference=None,
        role="unresolved",
        direction=None,
        flags=[],
        normalized=normalized,
        source_date_claim_ids=[DATE],
    )
    db.execute(
        "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            ANCHOR,
            10,
            47,
            "H. 7 M. 5",
            "unresolved",
            None,
            None,
            encoded(original),
            "{}",
            "null",
            SOURCE,
            None,
            ANCHOR,
            None,
            "{}",
            None,
        ),
    )
    db.execute(
        "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            ANCHOR,
            0,
            "unclassified_time",
            "Moon",
            None,
            "exact",
            "second_of_time",
            "25500",
            None,
            encoded(normalized),
            '{"hour":"7","minute":"5"}',
            "[]",
            None,
        ),
    )
    db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (ANCHOR, DATE, SCOPE))
    db.execute("INSERT INTO quantity_dates VALUES (?,?)", (ANCHOR, DATE))
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (NOTE, "scope-two", "source_observation_context", '{"scope_subject":"Moon"}', SOURCE, "{}"),
    )
    db.execute(
        "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            UNDATED,
            10,
            48,
            "11 15",
            "unresolved",
            None,
            None,
            "{}",
            "{}",
            "null",
            SOURCE,
            None,
            UNDATED,
            None,
            "{}",
            None,
        ),
    )
    db.execute(
        "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            UNDATED,
            0,
            "unclassified_numeric_expression",
            "Moon",
            None,
            "unsupported",
            None,
            None,
            None,
            "{}",
            "{}",
            "[]",
            None,
        ),
    )
    db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (UNDATED, NOTE, "scope-two"))
    db.commit()
    return db


# An edition that prints no page marks, as those of volumes XI to XIII do.
BARE_SOURCE = "tycho-oo-11"
BARE_HEADING = "OBSERUATIONES LUNÆ"
BARE_LINES = [
    "### " + BARE_HEADING + ".",
    "| 8^h^ 10^m^ [H.8 M.10] | the upper limb of the Moon | 21° 15′ |",
    "| 9^h^ 40^m^ [H.9 M.40] | the lower limb of the Moon | 20° 3′ |",
    "| 8^h^ 10^m^ [H.8 M.10] | the bright star of the Eagle | 31° 2′ |",
]
BARE_SHA = hashlib.sha256("\n".join(BARE_LINES).encode()).hexdigest()
BARE = {BARE_SOURCE: {"sha256": BARE_SHA, "lines": BARE_LINES}}
# Readings that the catalogue holds on the rows, each with the printed page that it gives the row.
ROWS = {
    "assertion-v11-upper": ("21° 15′", 120),
    "assertion-v11-lower": ("20° 3′", 121),
    "assertion-v11-eagle": ("31° 2′", 120),
}
UPPER, LOWER, EAGLE = ROWS
BARE_NOTE = "context-v11-" + "3" * 20

# Why each addition to an edition without page marks is turned away.
BARE_REASONS = {
    "no_reading_for_the_page": "printed page",
    "reading_of_another_page": "printed page",
    "reading_not_printed_on_the_line": "printed page",
    "reading_of_another_source": "printed page",
    "page_reading_in_an_edition_with_page_marks": "printed page",
    "held_already_on_the_page": "already holds this expression",
    "readings_about_the_line_of_two_pages": "printed page",
    "both_readings_above_the_line": "printed page",
    "reading_about_the_line_not_printed_where_stated": "printed page",
    "a_reading_of_the_line_and_readings_about_it": "printed page",
    "readings_about_a_line_in_an_edition_with_page_marks": "printed page",
}


def bare_database(held=None):
    """A catalogue that also holds three undated readings of the edition without page marks."""
    db = database()
    db.execute(
        "INSERT INTO sources VALUES (?,?,?,?,?,?,?)", (BARE_SOURCE, "", "", "", "", 11, "{}")
    )
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (
            BARE_NOTE,
            "scope-bare",
            "source_observation_context",
            '{"scope_subject":"Moon"}',
            BARE_SOURCE,
            "{}",
        ),
    )
    for identifier, (expression, page) in dict(ROWS, **(held or {})).items():
        db.execute(
            "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                11,
                page,
                expression,
                "unresolved",
                None,
                None,
                "{}",
                "{}",
                "null",
                BARE_SOURCE,
                None,
                identifier,
                None,
                "{}",
                None,
            ),
        )
        db.execute(
            "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                0,
                "unclassified_numeric_expression",
                "Moon",
                None,
                "unsupported",
                None,
                None,
                None,
                "{}",
                "{}",
                "[]",
                None,
            ),
        )
        db.execute(
            "INSERT INTO quantity_contexts VALUES (?,?,?)", (identifier, BARE_NOTE, "scope-bare")
        )
    db.commit()
    return db


def bare(
    line=2, expression="H.8 M.10", reading=UPPER, label="the upper limb of the Moon", **changes
):
    """An addition to the edition without page marks: a held reading of its line gives the page."""
    start = BARE_LINES[line - 1].index(expression)
    decision = dict(
        volume=11,
        source_id=BARE_SOURCE,
        edition_sha256=BARE_SHA,
        line=line,
        occurrence=[start, start + len(expression)],
        source_expression=expression,
        printed_page=ROWS[reading][1],
        page_reading=reading,
        heading=dict(quantity_id=reading, heading=BARE_HEADING),
        basis=dict(
            kind="printed_label",
            label=label,
            lines=[1, line],
            statement="The row gives a time that the catalogue did not hold.",
        ),
    )
    decision.update(changes)
    return decision


def between(above=(UPPER, 2), below=(EAGLE, 4), **changes):
    """An addition to a line without a held reading: held readings above and below it give the page."""
    decision = bare(line=3, expression="H.9 M.40", label="the lower limb of the Moon")
    del decision["page_reading"]
    decision["page_between"] = [
        dict(quantity_id=identifier, line=line) for identifier, line in (above, below)
    ]
    decision.update(changes)
    return decision


def dated(**changes):
    return dict(dict(claim_id=DATE, year=1577, month=4, day=2), **changes)


def under(**changes):
    """The heading over an added line, with a reading that the catalogue holds below it."""
    return dict(dict(quantity_id=ANCHOR, heading=HEADING, date=dated()), **changes)


def later(**changes):
    """An addition below a heading whose held reading the catalogue leaves undated."""
    decision = addition(
        line=10,
        expression="15ᴴ 3ᴹ",
        printed_page=48,
        heading=dict(quantity_id=UNDATED, heading=LATER),
        basis=dict(
            kind="printed_label",
            label="Final end of the defect",
            lines=[8, 10],
            statement="The row gives a time that the catalogue did not hold.",
        ),
    )
    decision.update(changes)
    return decision


def addition(line=4, expression=TIME, **changes):
    start = LINES[line - 1].index(expression)
    decision = dict(
        volume=10,
        source_id=SOURCE,
        edition_sha256=SHA,
        line=line,
        occurrence=[start, start + len(expression)],
        source_expression=expression,
        printed_page=47,
        heading=under(),
        basis=dict(
            kind="printed_label",
            label="Beginning of the whole obscuration"
            if line == 4
            else "Beginning of the emergence",
            lines=[2, 3, line],
            statement="The row gives a time that the catalogue did not hold.",
        ),
    )
    decision.update(changes)
    return decision


def typing(db, identifier, decision):
    """The review that types an added time, as the planner of a release writes it."""
    expression, original, components = db.execute(
        "SELECT expression, original_json, components_json FROM quantities WHERE id=?",
        (identifier,),
    ).fetchone()
    frozen = dict(
        json.loads(original), source_expression=expression, components=json.loads(components)
    )
    frozen["normalized"] = normalize_quantity(frozen)
    interpretation = dict(
        quantity="annotated_time",
        role="reduction",
        subject="Moon",
        reference=None,
        direction=None,
        components={"hour": "8", "minute": "10"},
        zodiac_sign=None,
        flags=["not_an_additional_raw_reading"],
    )
    updated = dict(frozen, **interpretation)
    updated["normalized"] = normalize_quantity(updated)
    return dict(
        normalized=public_assertion(updated)["normalized"],
        quantity_id=identifier,
        source_value_sha256=source_value_hash(frozen),
        volume=10,
        edition_sha256=SHA,
        line=decision["line"],
        column=None,
        printed_page=47,
        occurrence=decision["occurrence"],
        source_expression=expression,
        basis=dict(
            quantity="annotated_time",
            subject="Moon",
            role="reduction",
            direction=None,
            reference=None,
            designation=HEADING,
            designation_line=2,
            label="Beginning of the whole obscuration",
            label_line=4,
            column=None,
            source_class_text=expression,
        ),
        interpretation=interpretation,
    )


class LogAdditionTests(unittest.TestCase):
    def database(self):
        db = database()
        self.addCleanup(db.close)
        return db

    def current(self, db, identifier):
        keys = ("volume", "printed_page", "expression", "quantity", "subject", "status", "unit")
        row = db.execute(
            f"SELECT {','.join(keys)} FROM catalogue WHERE id=?", (identifier,)
        ).fetchone()
        return dict(zip(keys, row, strict=True))

    def test_an_addition_enters_as_a_value_that_intake_could_not_interpret(self):
        db = self.database()
        (identifier,) = apply_log_additions(db, [addition()], EDITIONS)
        self.assertRegex(identifier, r"^assertion-v10-[0-9a-f]{20}$")
        self.assertEqual(
            self.current(db, identifier),
            dict(
                volume=10,
                printed_page=47,
                expression=TIME,
                quantity="unclassified_numeric_expression",
                subject="unassigned narrative entry",
                status="unsupported",
                unit="source_numeric_expression",
            ),
        )
        source, entry, original, components, metadata = db.execute(
            "SELECT source_id, source_entry_id, original_json, components_json, "
            "scientific_metadata_json FROM quantities WHERE id=?",
            (identifier,),
        ).fetchone()
        self.assertEqual((source, entry, components), (SOURCE, identifier, "{}"))
        self.assertEqual(
            json.loads(original),
            dict(
                direction=None,
                event_id=None,
                flags=["source_notation_unresolved"],
                id=identifier,
                normalized=UNREAD,
                numeric_expression_original=TIME,
                ordinal=None,
                printed_page=47,
                quantity="unclassified_numeric_expression",
                record_status=None,
                reference=None,
                role="unresolved",
                series_id=None,
                source_date_claim_ids=[DATE],
                subject="unassigned narrative entry",
                variant_of_id=None,
                volume=10,
            ),
        )
        self.assertEqual(
            json.loads(metadata),
            dict(
                numeric_expression_original=TIME,
                ordinal=None,
                source_date_claim_ids=[DATE],
                variant_of_id=None,
            ),
        )

    def test_the_identity_follows_the_edition_the_line_and_the_place_on_the_line(self):
        first, second = addition(), addition(line=5)
        self.assertEqual(added_reading(first)["id"], added_reading(addition())["id"])
        self.assertNotEqual(added_reading(first)["id"], added_reading(second)["id"])
        db = self.database()
        self.assertEqual(
            apply_log_additions(db, [first, second], EDITIONS),
            [added_reading(first)["id"], added_reading(second)["id"]],
        )

    def test_the_addition_takes_the_date_that_its_heading_prints(self):
        db = self.database()
        (identifier,) = apply_log_additions(db, [addition()], EDITIONS)
        self.assertEqual(
            db.execute(
                "SELECT date_id FROM quantity_dates WHERE quantity_id=?", (identifier,)
            ).fetchall(),
            [(DATE,)],
        )
        self.assertIn(
            (DATE, SCOPE),
            db.execute(
                "SELECT context_id, scope_id FROM quantity_contexts WHERE id=?", (identifier,)
            ).fetchall(),
        )

    def test_the_addition_records_its_review_and_the_line_that_prints_it(self):
        db = self.database()
        (identifier,) = apply_log_additions(db, [addition()], EDITIONS)
        ((context, scope, kind, value, source, locator),) = db.execute(
            "SELECT c.context_id, c.scope_id, c.kind, c.value_json, c.source_id, c.locator_json "
            "FROM quantity_contexts q JOIN contexts c "
            "ON c.context_id=q.context_id AND c.scope_id=q.scope_id WHERE q.id=? AND c.context_id!=?",
            (identifier, DATE),
        ).fetchall()
        self.assertEqual((scope, kind, source), (SCOPE, "source_observation_context", SOURCE))
        self.assertEqual(
            json.loads(value),
            dict(
                record_type=RECORD_TYPE,
                review=ADDITION,
                heading=HEADING,
                basis=dict(
                    kind="printed_label",
                    source_label="Beginning of the whole obscuration",
                    statement="The row gives a time that the catalogue did not hold.",
                ),
            ),
        )
        ((locus, page, status, data),) = db.execute(
            "SELECT l.id, l.printed_page, l.status, l.data_json FROM locus_quantities q "
            "JOIN source_loci l ON l.id=q.locus_id WHERE q.quantity_id=?",
            (identifier,),
        ).fetchall()
        self.assertEqual((page, status), (47, "mapped_source_page"))
        self.assertEqual(
            json.loads(data),
            dict(
                id=locus,
                source_id=SOURCE,
                printed_page=47,
                page_basis="reviewed_quantity_citation",
                status="mapped_source_page",
                quantity_ids=[identifier],
                context_ids=[dict(context_id=context, scope_id=scope)],
            ),
        )
        self.assertEqual(
            json.loads(locator), dict(role="source_evidence_pages", source_locus_ids=[locus])
        )
        self.assertEqual(
            db.execute("SELECT * FROM locus_contexts WHERE locus_id=?", (locus,)).fetchall(),
            [(locus, context, scope)],
        )

    def test_an_addition_below_an_undated_reading_stays_undated(self):
        db = self.database()
        (identifier,) = apply_log_additions(db, [later()], EDITIONS)
        (original,) = db.execute(
            "SELECT original_json FROM quantities WHERE id=?", (identifier,)
        ).fetchone()
        self.assertEqual(json.loads(original)["source_date_claim_ids"], [])
        self.assertEqual(
            db.execute(
                "SELECT * FROM quantity_dates WHERE quantity_id=?", (identifier,)
            ).fetchall(),
            [],
        )
        ((scope, value),) = db.execute(
            "SELECT c.scope_id, c.value_json FROM quantity_contexts q JOIN contexts c "
            "ON c.context_id=q.context_id AND c.scope_id=q.scope_id WHERE q.id=?",
            (identifier,),
        ).fetchall()
        self.assertEqual(scope, "scope-two")
        self.assertEqual(json.loads(value)["heading"], LATER)

    def test_two_additions_on_one_line_share_its_locus(self):
        db = self.database()
        added = apply_log_additions(
            db, [addition(line=5), addition(line=5, expression="9ᴴ 40ᴹ")], EDITIONS
        )
        loci = db.execute(
            "SELECT locus_id FROM locus_quantities WHERE quantity_id IN (?,?)", added
        ).fetchall()
        self.assertEqual(len(set(loci)), 1)
        (data,) = db.execute("SELECT data_json FROM source_loci WHERE id=?", loci[0]).fetchone()
        self.assertEqual(json.loads(data)["quantity_ids"], sorted(added))
        self.assertEqual(len(json.loads(data)["context_ids"]), 2)

    def test_an_added_time_is_then_typed_and_takes_a_phase(self):
        db = self.database()
        decision = addition()
        (identifier,) = apply_log_additions(db, [decision], EDITIONS)
        apply_log_interpretations(db, [typing(db, identifier, decision)])
        row = db.execute(
            "SELECT quantity, subject, status, unit, value_exact, version FROM catalogue WHERE id=?",
            (identifier,),
        ).fetchone()
        self.assertEqual(row, ("annotated_time", "Moon", "exact", "second_of_time", "29400", 1))
        phase = dict(
            quantity_id=identifier,
            source_id=SOURCE,
            printed_page=47,
            source_expression=TIME,
            version=1,
            edition_sha256=SHA,
            phase="immersion",
            body="Moon",
            eclipse=dict(year=1577, month=4, day=2, heading=HEADING),
            basis=dict(
                kind="printed_label",
                label="Beginning of the whole obscuration",
                lines=[2, 4],
                statement="The row gives this time for the beginning of the total obscuration.",
            ),
        )
        self.assertEqual(apply_event_phases(db, [phase], EDITIONS), [identifier])

    def test_an_addition_is_refused_where_the_edition_does_not_bear_it_out(self):
        refused = dict(
            another_edition=addition(edition_sha256="0" * 64),
            another_volume=addition(volume=11),
            interval_off_the_expression=addition(occurrence=[0, len(TIME)]),
            no_numeral=addition(
                source_expression="— ",
                occurrence=[LINES[3].index("— "), LINES[3].index("— ") + 2],
            ),
            page_of_the_next_leaf=addition(printed_page=48),
            label_not_printed=addition(
                basis=dict(addition()["basis"], label="Middle of the whole obscuration")
            ),
            own_line_not_cited=addition(basis=dict(addition()["basis"], lines=[2, 3])),
            another_day=addition(heading=under(date=dated(day=3))),
            heading_not_cited=addition(basis=dict(addition()["basis"], lines=[3, 4])),
            heading_without_the_day=addition(
                heading=under(heading="The beginning of this eclipse")
            ),
            missing_anchor=addition(heading=under(quantity_id="assertion-v10-none")),
            another_claim=addition(heading=under(date=dated(claim_id="context-v10-other"))),
            no_date_under_a_dated_reading=addition(
                heading=dict(quantity_id=ANCHOR, heading=HEADING)
            ),
            date_under_an_undated_reading=later(heading=under(quantity_id=UNDATED)),
            undated_heading_not_printed=later(
                heading=dict(quantity_id=UNDATED, heading="ECLIPSIS SOLIS")
            ),
            held_already=addition(
                line=3,
                expression="H. 7 M. 5",
                basis=dict(addition()["basis"], label="falls exactly at", lines=[2, 3]),
            ),
            held_within_a_longer_reading=addition(
                line=3,
                expression="M. 5",
                basis=dict(addition()["basis"], label="falls exactly at", lines=[2, 3]),
            ),
        )
        self.assertEqual(set(refused), set(REASONS))
        for name, decision in refused.items():
            with self.subTest(name):
                db = self.database()
                with self.assertRaisesRegex(ValueError, REASONS[name]):
                    apply_log_additions(db, [decision], EDITIONS)
                self.assertEqual(db.execute("SELECT count(*) FROM quantities").fetchone()[0], 2)

    def test_the_word_hora_marks_the_hour_of_a_printed_time(self):
        read = {
            "hora 8 M. 10": {"hour": "8", "minute": "10"},
            "Hora 6¼": {"hour": "6 1/4"},
            "Hora 9": {"hour": "9"},
            "hor. 7 M. 56": {"hour": "7", "minute": "56"},
            "H. 7 M. 5": {"hour": "7", "minute": "5"},
        }
        for expression, parts in read.items():
            with self.subTest(expression):
                self.assertEqual(explicit_time_components(expression), parts)
        for expression in ("horam 6", "hora", "horizon 7", "hor 7", "thora 8 M. 10", "H.3.16"):
            with self.subTest(expression):
                self.assertIsNone(explicit_time_components(expression))

    def bare_database(self, held=None):
        db = bare_database(held)
        self.addCleanup(db.close)
        return db

    def test_an_edition_without_page_marks_takes_the_page_of_a_reading_on_the_line(self):
        db = self.bare_database()
        (identifier,) = apply_log_additions(db, [bare()], BARE)
        self.assertRegex(identifier, r"^assertion-v11-[0-9a-f]{20}$")
        current = self.current(db, identifier)
        self.assertEqual(
            (current["volume"], current["printed_page"], current["expression"]),
            (11, 120, "H.8 M.10"),
        )
        ((value,),) = db.execute(
            "SELECT c.value_json FROM quantity_contexts q JOIN contexts c "
            "ON c.context_id=q.context_id AND c.scope_id=q.scope_id WHERE q.id=? AND c.context_id!=?",
            (identifier, BARE_NOTE),
        ).fetchall()
        self.assertEqual(
            json.loads(value),
            dict(
                record_type=RECORD_TYPE,
                review=ADDITION,
                heading=BARE_HEADING,
                page_reading=UPPER,
                basis=dict(
                    kind="printed_label",
                    source_label="the upper limb of the Moon",
                    statement="The row gives a time that the catalogue did not hold.",
                ),
            ),
        )
        ((page, status),) = db.execute(
            "SELECT l.printed_page, l.status FROM locus_quantities q "
            "JOIN source_loci l ON l.id=q.locus_id WHERE q.quantity_id=?",
            (identifier,),
        ).fetchall()
        self.assertEqual((page, status), (120, "mapped_source_page"))

    def test_two_rows_of_a_page_without_marks_each_add_the_time_that_both_print(self):
        db = self.bare_database()
        added = apply_log_additions(
            db,
            [bare(), bare(line=4, reading=EAGLE, label="the bright star of the Eagle")],
            BARE,
        )
        self.assertEqual(len(set(added)), 2)
        self.assertEqual(
            [self.current(db, identifier)["printed_page"] for identifier in added], [120, 120]
        )

    def test_a_line_between_two_readings_of_one_page_takes_their_page(self):
        db = self.bare_database()
        (identifier,) = apply_log_additions(db, [between()], BARE)
        current = self.current(db, identifier)
        self.assertEqual((current["printed_page"], current["expression"]), (120, "H.9 M.40"))
        ((value,),) = db.execute(
            "SELECT c.value_json FROM quantity_contexts q JOIN contexts c "
            "ON c.context_id=q.context_id AND c.scope_id=q.scope_id WHERE q.id=? AND c.context_id!=?",
            (identifier, BARE_NOTE),
        ).fetchall()
        self.assertEqual(json.loads(value)["page_between"], [UPPER, EAGLE])
        self.assertNotIn("page_reading", json.loads(value))

    def test_a_page_without_marks_is_refused_where_no_reading_of_the_line_bears_it_out(self):
        without = bare()
        del without["page_reading"]
        refused = dict(
            no_reading_for_the_page=(without, None),
            reading_of_another_page=(bare(printed_page=121), None),
            reading_not_printed_on_the_line=(
                bare(line=3, expression="H.9 M.40", label="the lower limb of the Moon"),
                None,
            ),
            reading_of_another_source=(bare(page_reading=ANCHOR, printed_page=47), None),
            page_reading_in_an_edition_with_page_marks=(addition(page_reading=ANCHOR), None),
            held_already_on_the_page=(bare(), {"assertion-v11-held": ("H.8 M.10", 120)}),
            readings_about_the_line_of_two_pages=(
                between(below=("assertion-v11-next", 4)),
                {"assertion-v11-next": ("31° 2′", 121)},
            ),
            both_readings_above_the_line=(between(below=(UPPER, 2)), None),
            reading_about_the_line_not_printed_where_stated=(between(above=(EAGLE, 2)), None),
            a_reading_of_the_line_and_readings_about_it=(between(page_reading=UPPER), None),
            readings_about_a_line_in_an_edition_with_page_marks=(
                addition(page_between=between()["page_between"]),
                None,
            ),
        )
        self.assertEqual(set(refused), set(BARE_REASONS))
        for name, (decision, held) in refused.items():
            with self.subTest(name):
                db = self.bare_database(held)
                count = db.execute("SELECT count(*) FROM quantities").fetchone()[0]
                with self.assertRaisesRegex(ValueError, BARE_REASONS[name]):
                    apply_log_additions(db, [decision], dict(EDITIONS, **BARE))
                self.assertEqual(db.execute("SELECT count(*) FROM quantities").fetchone()[0], count)

    def test_an_addition_is_not_made_twice(self):
        db = self.database()
        apply_log_additions(db, [addition()], EDITIONS)
        with self.assertRaises(ValueError):
            apply_log_additions(db, [addition()], EDITIONS)
        with self.assertRaises(ValueError):
            apply_log_additions(self.database(), [addition(), addition()], EDITIONS)


if __name__ == "__main__":
    unittest.main()
