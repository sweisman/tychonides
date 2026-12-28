"""Compare the printed distances without a modern reference."""

import unittest
from fractions import Fraction

from examples.planet_scales import compare, inputs


class PlanetScales(unittest.TestCase):
    def test_every_distance_in_its_column(self):
        rows = list(compare(*inputs()))
        self.assertEqual(len(rows), 72)
        self.assertEqual(len({r["distance_id"] for r in rows}), 72)
        self.assertEqual(len({r["solar_id"] for r in rows}), 4)
        for r in rows:
            if r["configuration"] != "mean":
                self.assertNotIn("shape_factor", r)
                continue
            self.assertEqual(r["solar_factor"] * r["shape_factor"], r["printed_factor"])
            self.assertEqual(r["trial_factor"], 20 * r["shape_factor"])
            if r["body"] == "Sun":
                self.assertEqual(r["shape_factor"], 1)
            if r["body"] == "Jupiter" and r["scale"] == "Riccioli solar scale":
                self.assertEqual(r["ratio"], Fraction(37266, 7300))
                self.assertEqual(r["printed_factor"], Fraction(37266, 3990))

    def test_no_inferred_missing_or_duplicate_cells(self):
        tycho, distances = inputs()
        for invalid in (distances[1:], [*distances, distances[0]]):
            with self.assertRaises(ValueError):
                list(compare(tycho, invalid))
