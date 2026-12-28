import unittest

from src.edition_tables import marked_reading, postfix_fraction, sign_relative_reading


class MarkedReadings(unittest.TestCase):
    def test_named_origin_and_printed_angle_remain_separate(self):
        for text in ("♓ 5° 16′ 58″", "♓ [Pisces] 5° 16′ 58″", "Pisces [♓] 5° 16′ 58″"):
            parts, norm = sign_relative_reading(text)
            self.assertEqual(parts, {"degree": "5", "arcminute": "16", "arcsecond": "58"})
            self.assertEqual(norm["magnitude"], "19018")
            self.assertEqual(norm["zodiac_sign"], "Pisces")
            self.assertEqual(norm["zodiac_longitude_degrees"], "603509/1800")
        for text in ("♓ [Aries] 5°", "♈ 30° 1′", "♉ 16′", "♐ 5[?]°", "3°"):
            self.assertIsNone(sign_relative_reading(text))

    def test_fraction_after_last_written_place(self):
        self.assertEqual(postfix_fraction("21°½", "arc")[1]["magnitude"], "77400")
        self.assertEqual(postfix_fraction("9° 43′ 1/2", "arc")[1]["magnitude"], "35010")
        self.assertEqual(postfix_fraction("10^h^ 1/2", "clock")[1]["magnitude"], "37800")
        for text in ("14° 3/2", "14° 1/[?]", "14° ½ 3′", "14° 1/0", "14°·½"):
            self.assertIsNone(postfix_fraction(text, "arc"))

    def test_danica_difference_columns_follow_the_printed_boundaries(self):
        import csv
        from collections import Counter, defaultdict
        from pathlib import Path

        path = Path(__file__).resolve().parents[1] / "examples/danica-differences.csv"
        with path.open(encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual(
            Counter(r["action"] for r in rows),
            dict(revised=98, unchanged=232, retired=7, added=1),
        )
        groups = defaultdict(list)
        for row in rows:
            if row["action"] == "retired":
                self.assertEqual(
                    (row["left_degree"], row["reading"], row["arcsec"]), ("30", "", "")
                )
                continue
            groups[row["page"], row["column"]].append(int(row["left_degree"]))
            self.assertEqual(marked_reading(row["reading"], "arc")[1]["magnitude"], row["arcsec"])
            self.assertEqual(row["previous_arcsec"] == row["arcsec"], row["action"] == "unchanged")
        self.assertEqual(len(groups), 11)
        for key, degrees in groups.items():
            self.assertEqual(degrees, list(range(31 if key == ("371", "9") else 30)))

    def test_flamsteed_witness_units_and_study_snapshot(self):
        import csv
        from pathlib import Path

        examples = Path(__file__).resolve().parents[1] / "examples"
        with (examples / "flamsteed-witnesses.csv").open(encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
        with (examples / "flamsteed-inputs.csv").open(encoding="utf-8") as source:
            inputs = {r["id"]: r for r in csv.DictReader(source)}
        self.assertEqual(len(rows), 245)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual(sum(r["id"] in inputs for r in rows), 12)
        for row in rows:
            with self.subTest(identifier=row["id"]):
                if row["unit"] == "source_scalar":
                    value = str(int(row["reading"]))
                else:
                    scale = {"second_of_time": "clock", "arcsecond": "arc"}[row["unit"]]
                    value = marked_reading(row["reading"], scale)[1]["magnitude"]
                self.assertEqual(value, row["value"])
                if row["id"] in inputs:
                    item = inputs[row["id"]]
                    self.assertEqual((item["line"], item["value"]), (row["line"], value))

    def test_clock_fragment_is_not_a_full_epoch(self):
        parts, norm = marked_reading("48⅙^m^", "clock")
        self.assertEqual(parts, {"minute": "289/6"})
        self.assertEqual(norm["magnitude"], "2890")
        self.assertIsNone(norm["signed_magnitude"])

    def test_arc_and_clock(self):
        self.assertEqual(marked_reading("12° 01′ 30″", "arc")[1]["magnitude"], "43290")
        self.assertEqual(marked_reading("−7^m^ 10^s^", "clock")[1]["signed_magnitude"], "-430")
        self.assertEqual(marked_reading("16^h^ 37½^m^", "clock")[1]["magnitude"], "59850")
        self.assertEqual(marked_reading("32⅙′", "arc")[1]["magnitude"], "1930")

    def test_danica_revisions_match_their_printed_units(self):
        import csv
        from pathlib import Path

        path = Path(__file__).resolve().parents[1] / "examples/danica-edition-readings.csv"
        with path.open(encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 155)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        for r in rows:
            with self.subTest(identifier=r["id"]):
                scale = "counted_arc" if r["page"] in {"358", "359"} else "arc"
                self.assertEqual(marked_reading(r["reading"], scale)[1]["magnitude"], r["arcsec"])

    def test_sign_counts_require_a_declared_scale(self):
        self.assertIsNone(marked_reading("2^s^ 3° 04′", "arc"))
        self.assertIsNone(marked_reading("2^s^ 30° 04′", "counted_arc"))
        self.assertEqual(marked_reading("2^s^ 3° 04′ 00″", "counted_arc")[1]["magnitude"], "227040")

    def test_whole_field_only(self):
        for arc in ("9° 60′", "9° 01[?]′", "9° 01′ · 10″", "9° 20′ cor.", "8½° 12′"):
            self.assertIsNone(marked_reading(arc, "arc"))
        self.assertIsNone(marked_reading("5^s^ 3° 57′", "clock"))
        self.assertIsNone(marked_reading("32′", "clock"))
        self.assertIsNone(marked_reading("12^m^", "arc"))
