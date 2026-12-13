import csv
import unittest
from fractions import Fraction

from examples import bologna_noons as study


class BolognaNoons(unittest.TestCase):
    def test_fold_and_wrap(self):
        # Table 38, circular, sign IV, arguments 12 and 13.
        def lookup(form, sign, degree):
            self.assertEqual((form, sign), ("circular", 4))
            return {12: 5932, 13: 5244}[degree]

        arc = Fraction(132 * 3600 + 1800)
        self.assertEqual(study.equation(arc, "circular", lookup), -5588)
        self.assertEqual(study.equation(study.TURN - arc, "circular", lookup), 5588)
        self.assertEqual(study.difference(5, study.TURN - 2), 7)

    def test_time_interpolation(self):
        grid = {(y, 0, n): v + n * 10 for y, v in [(1504, 10), (1736, 30)] for n in (0, 1)}
        self.assertEqual(study.equal_time(Fraction(1800), 1620, grid), 25)

    def test_published_comparisons(self):
        with (study.FIGURES / "bologna-noons.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 102)
        controls = study.original.inputs()
        for form, spring_autumn, selected in [("circular", 5, 10), ("elliptical", 4, 9)]:
            subset = [r for r in rows if r["form"] == form]
            self.assertEqual(len({r["date"] for r in subset}), 51)
            self.assertEqual({r["date"] for r in subset if not r["longitude_id"]}, study.MISSING)
            extra = [r for r in subset if r["group"] == "additional"]
            self.assertEqual(len(extra), 38)
            near = [r for r in extra if r["month_group"] == "March/September"]
            self.assertEqual(len(near), 8)
            for key in ("prediction_minus_ch8_arcsec", "table12_minus_ch8_arcsec"):
                self.assertEqual(sum(abs(float(r[key])) < 60 for r in extra), 11)
                self.assertEqual(sum(abs(float(r[key])) < 60 for r in near), spring_autumn)
            control = [r for r in subset if r["group"] == "control"]
            self.assertEqual({r["date"] for r in control}, set(controls))
            self.assertEqual(
                sum(abs(float(r["prediction_minus_ch8_arcsec"])) < 60 for r in control), selected
            )
            for row in control:
                day = row["date"]
                printed = study.original.reduce_day(day, controls[day])[
                    "prediction_minus_ch8_arcsec"
                ]
                self.assertAlmostEqual(
                    float(row["prediction_minus_ch8_arcsec"])
                    - float(row["prediction_minus_printed_prediction_arcsec"]),
                    float(printed),
                    places=3,
                )
