"""The phases of eclipses timed in Tycho's logs are selected from the catalog as committed."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
NAME = "eclipse-phases-inputs.csv"
sys.path.insert(0, str(EXAMPLES))


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def time(eclipse, phase, expression, label, identifier="a"):
    return {
        "eclipse": eclipse,
        "phase": phase,
        "expression": expression,
        "label": label,
        "id": identifier,
        "account": "",
    }


class EclipsePhasesSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import eclipse_phases_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = eclipse_phases_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            eclipse_phases_select.write(Path(scratch) / NAME, eclipse_phases_select.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / NAME), table(EXAMPLES / NAME))

    def test_an_account_takes_the_time_with_its_printed_words(self):
        import eclipse_phases_select

        rows = [
            time("1581-01-19", "end", "11 57", "End of the whole", "a"),
            time("1581-01-19", "end", "11 57", "Final release from the shadow", "b"),
        ]
        declared = [("1581-01-19", "list", {"end": ("11 57", "Final release")})]
        eclipse_phases_select.assign(rows, declared)
        self.assertEqual([row["account"] for row in rows], ["", "list"])

    def test_an_account_that_names_no_single_time_stops_the_selection(self):
        import eclipse_phases_select

        rows = [
            time("1584-11-07", "middle", "13 11", "Middle of the defect", "a"),
            time("1584-11-07", "middle", "13 11", "Middle of the defect", "b"),
        ]
        declared = [("1584-11-07", "list", {"middle": ("13 11", "Middle")})]
        with self.assertRaises(ValueError):
            eclipse_phases_select.assign(rows, declared)
        with self.assertRaises(ValueError):
            eclipse_phases_select.assign(rows, [("1584-11-07", "list", {"end": ("15 3", "End")})])

    def test_no_time_belongs_to_two_accounts(self):
        import eclipse_phases_select

        rows = [time("1580-01-31", "end", "Hora 9", "The end")]
        declared = [
            ("1580-01-31", "report", {"end": ("Hora 9", "The end")}),
            ("1580-01-31", "again", {"end": ("Hora 9", "The end")}),
        ]
        with self.assertRaises(ValueError):
            eclipse_phases_select.assign(rows, declared)

    def test_each_committed_account_gives_one_time_for_a_phase_at_one_place(self):
        header, *rows = table(EXAMPLES / NAME)
        rows = [dict(zip(header, row, strict=True)) for row in rows]
        accounts = {}
        for row in rows:
            if row["account"]:
                accounts.setdefault((row["eclipse"], row["account"]), []).append(row)
        self.assertGreaterEqual(len(accounts), 11)
        for key, times in accounts.items():
            phases = [row["phase"] for row in times]
            self.assertEqual(len(phases), len(set(phases)), key)
            self.assertEqual(len({row["place"] for row in times}), 1, key)
            self.assertEqual({row["body"] for row in times}, {"Moon"}, key)
            self.assertTrue(all(row["value_exact"] for row in times), key)


if __name__ == "__main__":
    unittest.main()
