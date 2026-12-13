import json
import re
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from examples.research_coverage import (
    affected_questions,
    changes,
    inventory,
    questions,
    study_changes,
    study_inventory,
)


class ResearchCoverage(unittest.TestCase):
    def test_guide_and_interactive_views_are_discoverable(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        gallery = (docs / "visualizations.md").read_text(encoding="utf-8")
        guide = (docs / "atlas-guide.md").read_text(encoding="utf-8")
        for slug in re.findall(r"\]\((atlas\.html#[\w-]+)\)", guide):
            self.assertIn(f"]({slug})", gallery)
        report = study_inventory(docs)
        for name, entry in report.items():
            for link in entry["links"]:
                if link.startswith("figures/") and link.endswith(".html"):
                    with self.subTest(study=name, link=link):
                        self.assertIn(f"]({link})", gallery)

    def test_agenda_has_stable_numbers_results_and_sources(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        agenda = questions(docs)
        self.assertEqual(list(agenda), [str(i) for i in range(1, len(agenda) + 1)])
        self.assertIn(f"{len(agenda)} questions", (docs / "research-opportunities.md").read_text())
        self.assertTrue(set(map(str, range(1, 44))) <= agenda.keys())
        entries = study_inventory(docs)
        for n, q in agenda.items():
            with self.subTest(number=n):
                self.assertIn(q["result"], ["Comparison", "Trial", "Limit"])
                self.assertTrue(q["finding"] and q["remaining"])
                self.assertIn(q["targets"][0].split("#")[0], entries.keys() | {"atlas.html"})
        self.assertIn("figures/later-comets.csv", entries["atlas-guide.md"]["links"])

    def test_changed_figure_and_new_limit(self):
        a = {"targets": ["a.md#section"], "result": "Comparison"}
        b = {"targets": ["b.md"], "result": "Trial"}
        old = {
            "studies": {"a.md": {"digest": "a", "links": {"x.csv": "first"}}},
            "questions": {"1": a, "2": b},
        }
        new = {
            "studies": {"a.md": {"digest": "a", "links": {"x.csv": "next"}}},
            "questions": {"1": a, "2": dict(b, result="Limit")},
        }
        self.assertEqual(list(affected_questions(old, new)), [("1", "a.md"), ("2", "edited")])
        self.assertEqual(list(affected_questions(new, new)), [])

    def test_changed_export_without_an_edit(self):
        before = {"a.md": {"digest": "same", "links": {"p.csv": "a"}}}
        after = {"a.md": {"digest": "same", "links": {"p.csv": "b"}}}
        self.assertEqual(list(study_changes(before, after)), [("a.md", "p.csv")])
        self.assertEqual(list(study_changes(after, after)), [])

    def test_study_figures_are_discoverable(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        directory = (docs / "visualizations.md").read_text(encoding="utf-8")
        studies = (docs / "studies.md").read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([\w-]+\.md)(?:#[^)]*)?\)", studies):
            if link in {
                "plain-language.md",
                "status.md",
                "visualizations.md",
                "research-opportunities.md",
            }:
                continue
            page = (docs / link).read_text(encoding="utf-8")
            for figure in re.findall(r"!\[[^\]]*\]\((figures/[^)]+)\)", page):
                with self.subTest(study=link, figure=figure):
                    self.assertIn(f"]({figure})", directory)
                    self.assertIn(f"]({link})", directory)

    def test_family_changes_and_supporting_evidence(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE metadata (name, value);
                INSERT INTO metadata VALUES ('release_id', '"survey"');
                CREATE TABLE quantities (id, source_id, original_json);
                CREATE TABLE interpretations (quantity_id, version, quantity);
                INSERT INTO quantities VALUES ('r', 'log', '{"site":"A"}');
                INSERT INTO interpretations VALUES ('r', 1, 'recorded_epoch');
                INSERT INTO interpretations VALUES ('r', 2, 'altitude');
                CREATE TABLE catalogue (
                    source_id, quantity, role, subject, reference_object, unit, status,
                    id, version, expression, value_exact, signed_value_exact, printed_page,
                    event_id, model_name, derived_signed_value_exact, derived_time_scale,
                    derived_timestamp, source_line_number, locator
                );
                INSERT INTO catalogue (source_id, quantity, role, subject, id, expression)
                    VALUES ('log', 'altitude', 'recorded_reading', 'Sun', 'r', '1'),
                           ('log', 'altitude', 'reduction', 'Sun', 's', '2');
                CREATE TABLE sources (id);
                CREATE TABLE images (source_id, frame_id, version_id);
                CREATE TABLE artifacts (source_id, sha256);
                CREATE TABLE contexts (context_id, scope_id, kind, value_json, source_id);
                INSERT INTO contexts VALUES ('c', 's', 'observing', '{"instrument":"ring"}', 'log');
                INSERT INTO images VALUES ('archive', 'a', 'v1');
            """)
            first = json.loads(json.dumps(inventory(db)))
            self.assertEqual(first["release"], "survey")
            labels = next(r for r in first["families"] if r.get("table") == "labels")
            self.assertEqual(labels["fields"], {"instrument": {"ring": 1}})
            self.assertEqual(list(changes(first, inventory(db))), [])
            db.executescript("""
                UPDATE catalogue SET expression='3' WHERE id='r';
                UPDATE catalogue SET role='prediction' WHERE id='s';
                UPDATE images SET version_id='v2';
                UPDATE contexts SET value_json='{"instrument":"quadrant"}';
            """)
            self.assertCountEqual(
                changes(first, inventory(db)),
                [
                    (("archive", "images", None), 1, 1),
                    (("log", "contexts", None), 1, 1),
                    (("log", "labels", None), 1, 1),
                    (("log", "altitude", "recorded_reading"), 1, 1),
                    (("log", "altitude", "reduction"), 1, 0),
                    (("log", "altitude", "prediction"), 0, 1),
                ],
            )
