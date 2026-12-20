import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.edition_tables import Column, Edition, interpret, marked_components, native_fraction


class RegisterTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        path = Path(scratch.name) / "test.md"
        path.write_text("| Test | −0. | 03. | 12,05 | | 09. | 10,00 |\n", encoding="utf-8")
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        self.source = dict(source_id="example", source_path=path, source_sha256=sha)
        self.pages = dict(edition=sha, pages={"1": ["Circle", 23]})
        self.book = Edition(self.source, self.pages, ",")
        self.group = self.book.group(1, "Test", "circle", (1859, 2, 12))
        self.field = Column(2, "observed", "dms", "zenith_distance", "recorded_reading")

    def test_negative_zero_and_missing_degree(self):
        second = Column(5, "reduced", "dms", "polar_distance", "reduction")
        x, y = self.book.row(1, 7, [self.field, second], self.group, {})
        self.assertEqual(x["normalized"]["signed_magnitude"], "-3841/20")
        self.assertEqual(y["normalized"]["status"], "unsupported")
        self.assertIsNone(y["normalized"]["magnitude"])
        self.assertEqual(y["source_expression"], " | 09. | 10,00")
        self.assertEqual(x["event_id"], y["event_id"])
        self.assertNotEqual(x["id"], y["id"])
        self.assertEqual(x["printed_page"], 23)
        self.assertIn("column 2", x["locator"])
        (claim,) = self.book.dates.values()
        self.assertEqual(claim["day"], 12)
        self.assertIsNone(claim["absolute_timestamp"])
        self.assertEqual(x["source_date_claim_ids"], [claim["id"]])

    def test_notation_and_sign(self):
        for text, mark in [("− ·012", "·"), ("− 0,012", ","), ("−0″·012", "·")]:
            self.assertEqual(interpret([text], "arcsecond", mark)[1]["signed_magnitude"], "-3/250")
        for value in ["1·23", "[2,0]", "3,1[?]", "⟦1/2⟧", "12 34", "−0,2†", "1.5"]:
            self.assertEqual(interpret([value], "second", ",")[1]["status"], "unsupported")
        for parts in [["2", "60", "0"], ["1", "−2", "3"], ["0,1", "9", "0"]]:
            self.assertIsNone(interpret(parts, "hms", ",")[1]["magnitude"])

    def test_bad_binding_and_duplicate(self):
        with self.assertRaises(ValueError):
            Edition(self.source, dict(self.pages, edition="changed"), ",")
        with self.assertRaises(ValueError):
            list(self.book.row(1, 8, [self.field], self.group, {}))
        with self.assertRaises(ValueError):
            list(self.book.row(1, 7, [self.field, self.field], self.group, {}))
        with self.assertRaises(ValueError):
            self.book.reading(1, self.field, ["0", "03.", "12,05"], self.group, {})
        with self.assertRaises(ValueError):
            self.book.reading(1, self.field, ["19"], self.group, {}, start=0)
        Path(self.source["source_path"]).write_text("changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            Edition(self.source, self.pages, ",")

    def test_invalid_column(self):
        with self.assertRaises(ValueError):
            Column(2, "clock", "hms", "invalid", "reduction")
        with self.assertRaises(ValueError):
            self.book.group(1, "Different star", "circle", (1859, 2, 12))

    def test_unit_marks_and_native_fractions(self):
        self.assertEqual(marked_components("−0° 4′ 20″", "dms"), ["−0", "4", "20"])
        self.assertEqual(marked_components("7^h^ 2^m^ 4^s^", "hms"), ["7", "2", "4"])
        for x in ["7° 2′", "7° 2′ 4″·2", "7° 2′ 4″ [?]", "7 2 4"]:
            self.assertIsNone(marked_components(x, "dms"))
        self.assertEqual(str(native_fraction("113⅓")), "340/3")
        self.assertEqual(str(native_fraction("1 1⁄7")), "8/7")
        for x in ["1 3/2", "2/0", "3 1/4 [?]", "½ 5"]:
            with self.assertRaises(ValueError):
                native_fraction(x)

    def test_date_evidence_cannot_be_replaced(self):
        with self.assertRaises(ValueError):
            list(self.book.row(1, 7, [self.field], self.group, {"source_date_claim_ids": []}))
        self.book.reading(1, self.field, ["−0.", "03.", "12,05"], self.group, {})
        with self.assertRaises(ValueError):
            list(self.book.row(1, 7, [self.field], self.group, {}))
