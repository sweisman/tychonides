"""Independent arithmetic checks and repeatable comparisons on a local release."""

import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

from examples import observing_checks as observing
from examples import origanus_checks as origanus
from examples import planetary_checks as planets
from examples.reading_series import FIGURES, write

ROOT = FIGURES.parents[1]
CATALOG = ROOT / "downloads/tychonides.sqlite"


class Calculations(unittest.TestCase):
    def test_time_conversion(self):
        self.assertEqual(origanus.nearest(origanus.interpolate(9490, 9727, 42)), 9656)
        self.assertEqual(origanus.nearest(Fraction(5, 2)), 3)
        self.assertAlmostEqual(origanus.semi(54, 0, origanus.PRIOR), 21600)
        self.assertAlmostEqual(
            origanus.semi(90 - origanus.PRIOR, 90, origanus.PRIOR), 43200, places=2
        )
        self.assertIsNone(origanus.semi(90 - origanus.PRIOR, 90, origanus.POSTERIOR))

    def test_horizon_sign_and_wrap(self):
        e = origanus.POSTERIOR
        self.assertAlmostEqual(origanus.sphere(0, 90, e)["rising_amplitude"], e)
        self.assertAlmostEqual(origanus.sphere(0, 270, e)["rising_amplitude"], -e)
        self.assertAlmostEqual(origanus.sphere(0, 270, e)["oblique_ascension"], 270)
        self.assertAlmostEqual(origanus.wrap(359.5), -0.5)
        self.assertAlmostEqual(origanus.wrap(-359.5), 0.5)

    def test_calendar_pairs(self):
        years = {r["year"]: r for r in origanus.calendar()}
        self.assertEqual(years[1700]["cycle"], 1)
        self.assertEqual(years[1700]["gregorian_table"], "DC")
        self.assertEqual(years[1700]["gregorian_check"], "C")
        self.assertEqual(years[1700]["julian_check"], "GF")
        self.assertEqual(years[1600]["gregorian_check"], "BA")
        self.assertTrue(all(r["julian_table"] == r["julian_check"] for r in years.values()))
        self.assertEqual(
            sum(r["gregorian_table"] != r["gregorian_check"] for r in years.values()), 9
        )

    def test_keep_first_reading(self):
        r = dict(value=9 * 3600 + 38 * 60, x="6^h^ 38^m^ [recte: 9^h^ 38^m^]")
        self.assertEqual(origanus.literal(r), 23880)
        self.assertEqual(origanus.verify([r], [23880], "row"), {23880: 34680})
        with self.assertRaises(ValueError):
            origanus.verify([r], [34680], "row")
        with self.assertRaises(ValueError):
            origanus.verify([r], [23880, 23880], "row")

    def test_opposition_signs(self):
        a, b = planets.timing()
        self.assertAlmostEqual(a["interpolated_arcsec_in_sign"], 16435.4, places=1)
        self.assertAlmostEqual(b["interpolated_arcsec_in_sign"], 21281.3, places=1)
        first, second = planets.jupiter_angles()
        self.assertEqual(
            first["ra_from_stated_offset_arcsec"] - second["ra_from_stated_offset_arcsec"], 132
        )
        self.assertAlmostEqual(planets.ra_offset(90 * 3600, 0, 0), 90 * 3600)


@unittest.skipUnless(CATALOG.exists(), "Local SQLite download required")
class ReleaseChecks(unittest.TestCase):
    def test_exports(self):
        with closing(sqlite3.connect(CATALOG.as_uri() + "?mode=ro", uri=True)) as db:
            with patch.object(sys, "path", [str(ROOT / "examples"), *sys.path]):
                tables = {**observing.study(db), **planets.study(db), **origanus.study(db)}
        self.assertEqual(len(tables["origanus-daylight"]), 1302)
        self.assertEqual(
            sum(r["minute_returns"] == 60 for r in tables["origanus-houses"] if r["rising_step"]),
            2149,
        )
        self.assertEqual(sum(r["selected"] for r in tables["jupiter-orb"]), 39)
        self.assertEqual(sum(r["range_arcsec"] is not None for r in tables["burgi-saturn"]), 59)
        self.assertEqual(tables["kassel-solstices"][1]["tilt_arcsec"], 84696)
        scale = tables["augsburg-scale"]
        self.assertEqual(
            [r["degrees"] for r in scale if r["printed_minus_proportional_arcsec"] <= -10],
            list(range(51, 61)),
        )
        with tempfile.TemporaryDirectory() as root:
            for name, series in tables.items():
                with self.subTest(table=name):
                    path = Path(root) / (name + ".csv")
                    write(path, series)
                    self.assertEqual(path.read_bytes(), (FIGURES / path.name).read_bytes())
