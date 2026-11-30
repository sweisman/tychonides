"""A reviewed phase adds the printed label of an eclipse time and leaves the reading as it was."""

import hashlib
import json
import sqlite3
import unittest

from src.catalog_release import SCHEMA, encoded
from src.event_phases import EVENT_PHASE, PHASES, RECORD_TYPE, apply_event_phases

SOURCE = "tycho-oo-10"
SCOPE = "scope"
NOTE = "context-v10-" + "0" * 20
HEADING = "OBSERUATIO ECLIPSIS LUNARIS QUÆ APPARUIT INTER 7 ET 8 DIEM NOUEMBRIS 1584"
LINES = [
    "#### *" + HEADING + "¹.*",
    "- *First beginning of the defect [Initium primum deliquij] 11 15*",
    "- *Middle of the defect 13" + chr(0xA0) + "11*",  # a no-break space, as in the editions
    "### OBSERUATIONES ANNI 1573.",
    "### DIE 8 DECEMBRIS, ECLIPSIS LUNÆ⁵.",
    "whose apparent Middle I observed exactly at H. 8 M. 18, the place of the Sun being set",
    "| Altitude of the Moon at the end | 21° 40′ |",
    "N. B. The beginning of this eclipse falls exactly at H. 7 M. 5.",
    "*Marsias Mœnius wrote to me from Regiomontum what he saw there.*",
]
TEXT = "\n".join(LINES)
EDITIONS = {SOURCE: {"sha256": hashlib.sha256(TEXT.encode()).hexdigest(), "lines": LINES}}
READINGS = (
    # name, expression, quantity, role, unit, value, page
    ("beginning", "11 15", "annotated_time", "reduction", "second_of_time", "40500", 311),
    ("middle", "13 11", "annotated_time", "reduction", "second_of_time", "47460", 311),
    ("knudstrup", "H. 8 M. 18", "annotated_time", "reduction", "second_of_time", "29880", 39),
    ("altitude", "21° 40′", "altitude", "recorded_reading", "arcsecond", "78000", 311),
    (
        "unread",
        "13 11",
        "unclassified_numeric_expression",
        "unresolved",
        "source_numeric_expression",
        None,
        311,
    ),
    ("marked", "H. 7 M. 5", "unclassified_time", "unresolved", "second_of_time", "25500", 311),
)


def reading(name):
    return "assertion-v10-" + name


def database():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?)", (SOURCE, "", "", "", "", 10, "{}"))
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (NOTE, SCOPE, "source_observation_context", '{"scope_subject":"Moon"}', SOURCE, "{}"),
    )
    for name, expression, quantity, role, unit, value, page in READINGS:
        identifier = reading(name)
        normalized = dict(
            status="exact" if value else "unsupported",
            unit=unit,
            magnitude=value,
            signed_magnitude=None,
        )
        original = dict(
            id=identifier,
            volume=10,
            printed_page=page,
            quantity=quantity,
            subject="Moon",
            reference=None,
            role=role,
            direction=None,
            flags=[],
            normalized=normalized,
        )
        db.execute(
            "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                10,
                page,
                expression,
                role,
                None,
                None,
                encoded(original),
                "{}",
                "{}",
                SOURCE,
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
                quantity,
                "Moon",
                None,
                normalized["status"],
                unit,
                value,
                None,
                encoded(normalized),
                "{}",
                "[]",
                None,
            ),
        )
        db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (identifier, NOTE, SCOPE))
        locus = "locus-" + name
        db.execute(
            "INSERT INTO source_loci VALUES (?,?,?,?,?)",
            (locus, SOURCE, page, "mapped_source_page", encoded(dict(id=locus))),
        )
        db.execute("INSERT INTO locus_quantities VALUES (?,?)", (locus, identifier))
    db.commit()
    return db


def phasing(**changes):
    decision = dict(
        quantity_id=reading("beginning"),
        source_id=SOURCE,
        printed_page=311,
        source_expression="11 15",
        version=0,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        phase="beginning",
        body="Moon",
        eclipse=dict(year=1584, month=11, day=7, heading=HEADING),
        basis=dict(
            kind="printed_label",
            label="First beginning of the defect",
            lines=[1, 2],
            statement="The row names the first beginning of the eclipse and gives its time.",
        ),
    )
    decision.update(changes)
    return decision


def knudstrup(**changes):
    decision = phasing(
        quantity_id=reading("knudstrup"),
        printed_page=39,
        source_expression="H. 8 M. 18",
        phase="middle",
        eclipse=dict(
            year=1573,
            month=12,
            day=8,
            heading="DIE 8 DECEMBRIS, ECLIPSIS LUNÆ",
            year_heading="OBSERUATIONES ANNI 1573",
        ),
        basis=dict(
            kind="printed_label",
            label="whose apparent Middle I observed exactly at",
            lines=[4, 5, 6],
            statement="The sentence gives the observed middle of the eclipse.",
        ),
    )
    decision.update(changes)
    return decision


def phases_of(db, name):
    return [
        (context, kind, json.loads(value), json.loads(locator))
        for context, kind, value, locator in db.execute(
            "SELECT c.context_id, c.kind, c.value_json, c.locator_json FROM quantity_contexts q "
            "JOIN contexts c ON c.context_id = q.context_id AND c.scope_id = q.scope_id "
            "WHERE q.id = ? AND c.context_id != ? ORDER BY c.context_id",
            (reading(name), NOTE),
        )
    ]


class EventPhaseTests(unittest.TestCase):
    def database(self):
        db = database()
        self.addCleanup(db.close)
        return db

    def test_a_time_takes_the_phase_that_its_label_names(self):
        db = self.database()
        with db:
            self.assertEqual(apply_event_phases(db, [phasing()], EDITIONS), [reading("beginning")])
        ((context, kind, value, locator),) = phases_of(db, "beginning")
        self.assertTrue(context.startswith("context-v10-"))
        self.assertEqual(kind, "source_observation_context")
        self.assertEqual(
            value,
            dict(
                record_type=RECORD_TYPE,
                phase="beginning",
                eclipsed_body="Moon",
                eclipse_heading=HEADING,
                eclipse_date=dict(year=1584, month=11, day=7),
                review=EVENT_PHASE,
                basis=dict(
                    kind="printed_label",
                    source_label="First beginning of the defect",
                    statement="The row names the first beginning of the eclipse and gives its time.",
                ),
            ),
        )
        self.assertEqual(
            locator, dict(role="source_evidence_pages", source_locus_ids=["locus-beginning"])
        )
        self.assertEqual(
            db.execute(
                "SELECT source_id, scope_id FROM contexts WHERE context_id = ?", (context,)
            ).fetchall(),
            [(SOURCE, SCOPE)],
        )
        self.assertEqual(
            db.execute(
                "SELECT locus_id, scope_id FROM locus_contexts WHERE context_id = ?", (context,)
            ).fetchall(),
            [("locus-beginning", SCOPE)],
        )

    def test_the_reading_keeps_its_interpretation(self):
        db = self.database()
        before = db.execute(
            "SELECT * FROM interpretations ORDER BY quantity_id, version"
        ).fetchall()
        with db:
            apply_event_phases(db, [phasing(), knudstrup()], EDITIONS)
        after = db.execute("SELECT * FROM interpretations ORDER BY quantity_id, version").fetchall()
        self.assertEqual(before, after)

    def test_a_year_printed_above_the_heading_is_cited_with_it(self):
        db = self.database()
        with db:
            apply_event_phases(db, [knudstrup()], EDITIONS)
        ((_, _, value, _),) = phases_of(db, "knudstrup")
        self.assertEqual(value["phase"], "middle")
        self.assertEqual(value["eclipse_date"], dict(year=1573, month=12, day=8))
        self.assertEqual(value["eclipse_year_heading"], "OBSERUATIONES ANNI 1573")

    def test_the_same_phase_twice_is_one_record_for_each_reading(self):
        db = self.database()
        middle = phasing(
            quantity_id=reading("middle"),
            source_expression="13 11",
            phase="middle",
            basis=dict(
                kind="printed_label",
                label="Middle of the defect",
                lines=[1, 3],
                statement="The row gives the middle of the eclipse.",
            ),
        )
        with db:
            apply_event_phases(db, [phasing(), middle], EDITIONS)
        self.assertEqual(len(phases_of(db, "beginning")), 1)
        self.assertEqual(len(phases_of(db, "middle")), 1)
        self.assertNotEqual(phases_of(db, "beginning")[0][0], phases_of(db, "middle")[0][0])

    def test_a_marked_time_of_unresolved_use_takes_the_phase_its_sentence_names(self):
        db = self.database()
        marked = phasing(
            quantity_id=reading("marked"),
            source_expression="H. 7 M. 5",
            basis=dict(
                kind="printed_label",
                label="The beginning of this eclipse falls exactly at",
                lines=[1, 8],
                statement="The sentence gives the beginning of the eclipse.",
            ),
        )
        with db:
            self.assertEqual(apply_event_phases(db, [marked], EDITIONS), [reading("marked")])

    def test_a_time_given_for_another_place_says_so_in_the_words_of_the_page(self):
        db = self.database()
        label = phasing()["basis"]
        elsewhere = dict(phasing()["eclipse"], place="from Regiomontum")
        with db:
            apply_event_phases(
                db, [phasing(eclipse=elsewhere, basis=dict(label, lines=[1, 2, 9]))], EDITIONS
            )
        ((_, _, value, _),) = phases_of(db, "beginning")
        self.assertEqual(value["stated_place"], "from Regiomontum")
        for name, changes in dict(
            not_cited=dict(eclipse=elsewhere),
            not_printed=dict(
                eclipse=dict(elsewhere, place="from Rostock"), basis=dict(label, lines=[1, 2, 9])
            ),
            empty=dict(eclipse=dict(elsewhere, place=" "), basis=dict(label, lines=[1, 2, 9])),
        ).items():
            with self.subTest(name), self.assertRaises(ValueError):
                db = self.database()
                with db:
                    apply_event_phases(db, [phasing(**changes)], EDITIONS)

    def test_a_reading_takes_one_phase(self):
        db = self.database()
        with self.assertRaises(ValueError), db:
            apply_event_phases(db, [phasing(), phasing(phase="end")], EDITIONS)
        with db:
            apply_event_phases(db, [phasing()], EDITIONS)
        with self.assertRaises(ValueError), db:
            apply_event_phases(db, [phasing()], EDITIONS)

    def test_phases_that_the_page_does_not_support_are_rejected(self):
        heading = dict(year=1584, month=11, day=7, heading=HEADING)
        label = phasing()["basis"]
        cases = dict(
            unknown_phase=dict(phase="totality"),
            unknown_body=dict(body="Mars"),
            another_page=dict(printed_page=310),
            another_expression=dict(source_expression="11 16"),
            another_version=dict(version=1),
            another_source=dict(source_id="tycho-oo-11"),
            another_edition=dict(edition_sha256="0" * 64),
            label_not_printed=dict(basis=dict(label, label="Last end of the defect")),
            value_not_on_the_lines=dict(basis=dict(label, lines=[1])),
            heading_not_on_the_lines=dict(basis=dict(label, lines=[2])),
            heading_not_printed=dict(eclipse=dict(heading, heading="ECLIPSIS LUNARIS ANNI 1584")),
            day_not_in_the_heading=dict(eclipse=dict(heading, day=9)),
            month_not_in_the_heading=dict(eclipse=dict(heading, month=10)),
            year_not_in_the_heading=dict(eclipse=dict(heading, year=1585)),
            no_statement=dict(basis=dict(label, statement=" ")),
            not_a_time=dict(
                quantity_id=reading("altitude"),
                source_expression="21° 40′",
                phase="end",
                basis=dict(label, label="Altitude of the Moon at the end", lines=[1, 7]),
            ),
            not_interpreted=dict(
                quantity_id=reading("unread"),
                source_expression="13 11",
                phase="middle",
                basis=dict(label, label="Middle of the defect", lines=[1, 3]),
            ),
        )
        for name, changes in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                db = self.database()
                with db:
                    apply_event_phases(db, [phasing(**changes)], EDITIONS)

    def test_a_year_heading_must_be_printed_and_must_print_the_year(self):
        for name, eclipse in dict(
            not_printed=dict(knudstrup()["eclipse"], year_heading="OBSERUATIONES ANNI 1572"),
            another_year=dict(knudstrup()["eclipse"], year=1574),
            missing=dict(year=1573, month=12, day=8, heading="DIE 8 DECEMBRIS, ECLIPSIS LUNÆ"),
        ).items():
            with self.subTest(name), self.assertRaises(ValueError):
                db = self.database()
                with db:
                    apply_event_phases(db, [knudstrup(eclipse=eclipse)], EDITIONS)

    def test_the_phases_are_the_contacts_and_the_middle(self):
        self.assertEqual(PHASES, ("beginning", "immersion", "emersion", "end", "middle"))


if __name__ == "__main__":
    unittest.main()
