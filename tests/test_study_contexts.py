"""Protect page splits and reviewed source bindings during a combined export."""

import hashlib
import json
import unittest

from src.study_contexts import apply_study_contexts
from tests.test_catalog_revisions import OLD, SOURCE, database, reading


class StudyContextTests(unittest.TestCase):
    def setUp(self):
        self.db = database()
        self.addCleanup(self.db.close)
        self.line = "A single passage can continue onto the next printed page."
        self.sha = hashlib.sha256(self.line.encode()).hexdigest()
        self.editions = {SOURCE: dict(sha256=self.sha, lines=[self.line])}
        self.keys = [reading(k) for k in ("clock", "march")]
        self.db.executemany(
            "UPDATE quantities SET printed_page=NULL WHERE id=?", [(key,) for key in self.keys]
        )
        self.db.execute("DELETE FROM locus_quantities WHERE locus_id='l1'")
        self.db.execute(
            "INSERT INTO source_loci VALUES ('split',?,NULL,'page_unestablished','{}')", (SOURCE,)
        )
        self.db.executemany(
            "INSERT INTO locus_quantities VALUES ('split',?)", [(key,) for key in self.keys]
        )

    def review(self, key, page):
        expression = self.db.execute(
            "SELECT expression FROM quantities WHERE id=?", (key,)
        ).fetchone()[0]
        return dict(
            id=key,
            source_id=SOURCE,
            study="precession",
            edition_sha256=self.sha,
            line=1,
            line_sha256=self.sha,
            expression=expression,
            previous_page=None,
            assign_page=page,
            context=dict(star="Spica"),
        )

    def test_single_page_and_cross_page_passages(self):
        reviews = [self.review(key, 253) for key in self.keys]
        self.db.commit()
        for second, expected_locus in [(254, None), (253, 253)]:
            reviews[1]["assign_page"] = second
            apply_study_contexts(self.db, reviews, self.editions)
            self.assertEqual(
                self.db.execute("SELECT printed_page FROM source_loci WHERE id='split'").fetchone()[
                    0
                ],
                expected_locus,
            )
            self.assertEqual(
                self.db.execute(
                    "SELECT printed_page FROM quantities WHERE id=?", (self.keys[1],)
                ).fetchone()[0],
                second,
            )
            value = self.db.execute(
                "SELECT value_json FROM contexts WHERE json_extract(value_json,'$.study')='precession' LIMIT 1"
            ).fetchone()[0]
            self.assertEqual(
                json.loads(value), dict(study="precession", review="study_context", star="Spica")
            )
            self.db.rollback()

    def test_rejects_changed_reading_or_edition(self):
        for change in [
            dict(expression="different reading"),
            dict(line_sha256="0" * 64),
            dict(edition_sha256="0" * 64),
            dict(line=0),
            dict(assign_page=0),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                apply_study_contexts(
                    self.db, [dict(self.review(self.keys[0], 253), **change)], self.editions
                )

    def test_context_and_observing_group_bindings(self):
        key = reading("march")
        base = self.review(key, 253)
        anchors = [
            (
                "source_event_id",
                "event-a",
                "event_sha256",
                "SELECT data_json FROM groups WHERE id=?",
            ),
            (
                "source_context_id",
                OLD,
                "source_context_sha256",
                "SELECT value_json FROM contexts WHERE context_id=?",
            ),
        ]
        self.db.commit()
        for id_field, source_id, digest_field, sql in anchors:
            with self.subTest(anchor=id_field):
                raw = self.db.execute(sql, (source_id,)).fetchone()[0]
                anchored = dict(
                    base,
                    **{id_field: source_id, digest_field: hashlib.sha256(raw.encode()).hexdigest()},
                )
                with self.assertRaises(ValueError):
                    apply_study_contexts(self.db, [dict(anchored, **{digest_field: self.sha})], {})
                with self.assertRaises(ValueError):
                    apply_study_contexts(self.db, [dict(anchored, **{id_field: "unrelated"})], {})
                apply_study_contexts(self.db, [anchored], {})
                self.db.rollback()
