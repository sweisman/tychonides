"""Source-position, date and public reference guards for clock associations."""

import hashlib
import json
import unittest

from src.catalog_release import encoded
from src.catalog_revisions import apply_date_revisions
from src.public_context_projection import value_hash
from src.timed_readings import apply_timed_readings, validate_timed_readings
from tests.test_catalog_revisions import OLD, SCOPE, SOURCE, database, reading, redating


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.db = database()
        self.addCleanup(self.db.close)
        lines = [
            "4 March 1590",
            "| Clock | Distance |",
            "| 2^h^ 46½^m^ | 51° 59′ 35″ |",
            "| 2^h^ 46½^m^ | 51° 59′ 35″ |",
            "2° 45½′",
        ]
        self.sha = hashlib.sha256("\n".join(lines).encode()).hexdigest()
        self.editions = {SOURCE: {"sha256": self.sha, "lines": lines}}
        self.db.execute(
            "UPDATE interpretations SET status='exact',value_exact='9990' WHERE quantity_id=?",
            (reading("clock"),),
        )
        self.db.execute("DELETE FROM locus_quantities WHERE locus_id='l1'")
        locus = "locus-" + value_hash([SOURCE, self.sha, 3])[:24]
        self.db.execute(
            "INSERT INTO source_loci VALUES (?,?,?,?,?)",
            (locus, SOURCE, 12, "mapped_source_page", encoded(dict(id=locus, context_ids=[]))),
        )
        self.db.executemany(
            "INSERT INTO locus_quantities VALUES (?,?)",
            [(locus, reading(name)) for name in ("clock", "march")],
        )
        self.review = dict(
            source_id=SOURCE,
            edition_sha256=self.sha,
            quantity_id=reading("march"),
            clock_id=reading("clock"),
            clock_use="observing_clock",
            line=3,
            clock_line=3,
            column=2,
            clock_column=1,
            printed_page=12,
            clock_printed_page=12,
            basis=dict(
                kind="printed_table_column", label="Clock", statement="Same row.", lines=[2, 3, 4]
            ),
        )

    def test_clock_is_bound_to_its_source_row(self):
        for change in (dict(clock_line=4), dict(column=1), dict(clock_printed_page=13)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                apply_timed_readings(self.db, [dict(self.review, **change)], self.editions)
        self.assertEqual(
            apply_timed_readings(self.db, [self.review], self.editions), [reading("march")]
        )
        validate_timed_readings(self.db)
        self.db.execute(
            "UPDATE contexts SET value_json=json_set(value_json,'$.clock_quantity_id','missing') "
            "WHERE json_extract(value_json,'$.review')='reviewed_timed_reading'"
        )
        with self.assertRaisesRegex(ValueError, "public time association"):
            validate_timed_readings(self.db)

    def test_previously_undated_reading_gets_only_the_printed_day(self):
        target = reading("december")
        self.db.execute("DELETE FROM quantity_dates WHERE quantity_id=?", (target,))
        self.db.execute("DELETE FROM quantity_contexts WHERE id=?", (target,))
        self.db.execute(
            "INSERT INTO contexts VALUES ('note',?,'source_observation_context','{}',?,'{}')",
            (SCOPE, SOURCE),
        )
        self.db.execute("INSERT INTO quantity_contexts VALUES (?,'note',?)", (target, SCOPE))
        review = redating(
            edition_sha256=self.sha,
            previous_date_claim_id=None,
            quantity_ids=[target],
            group_ids=[],
            date=dict(year=1590, month=3, day=4, daypart_original=None),
            date_heading=dict(heading="4 March 1590"),
            basis=dict(
                kind="printed_heading",
                label="4 March 1590",
                lines=[1, 5],
                statement="Session heading.",
            ),
        )
        with self.assertRaises(ValueError):
            apply_date_revisions(
                self.db, [dict(review, date=dict(review["date"], day=5))], self.editions
            )
        self.assertEqual(apply_date_revisions(self.db, [review], self.editions), [target])
        row = self.db.execute(
            "SELECT d.data_json FROM quantity_dates q JOIN dates d ON d.id=q.date_id WHERE q.quantity_id=?",
            (target,),
        ).fetchone()
        self.assertEqual(
            tuple(json.loads(row[0])[k] for k in ("year", "month", "day")), (1590, 3, 4)
        )
        self.assertEqual(self.db.execute("SELECT date_id FROM group_dates").fetchone()[0], OLD)
