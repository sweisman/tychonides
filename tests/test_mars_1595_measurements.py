"""Check the lineage, observing clocks and calculation stages of the 1595 Mars study."""

import importlib.util
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(
    importlib.util.find_spec("scipy"), "the study reuses the Mars analysis modules"
)
class MarsMeasurementTests(unittest.TestCase):
    def test_release_outputs_and_qualifications(self):
        import mars_1595_measurements as m

        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            m.write_tables(output)
            for kind in ("trace", "comparisons", "reconstructions"):
                name = f"{m.PREFIX}-{kind}.csv"
                computed = m.read(output / name)
                public = m.read(ROOT / "docs/figures" / name)
                for actual, saved in zip(computed, public, strict=True):
                    self.assertEqual(actual.keys(), saved.keys())
                    for field, value in actual.items():
                        if value and field.endswith(("_arcsec", "_arcmin", "_degrees")):
                            self.assertAlmostEqual(float(value), float(saved[field]), delta=0.001)
                        else:
                            self.assertEqual(value, saved[field])
            traces = m.read(output / f"{m.PREFIX}-trace.csv")
            readings = m.read(output / f"{m.PREFIX}-comparisons.csv")
            steps = m.read(output / f"{m.PREFIX}-reconstructions.csv")
        self.assertEqual((len(traces), len({r["julian_date"] for r in traces})), (21, 16))
        self.assertEqual(len({r["longitude_id"] for r in steps}), 17)
        self.assertEqual(len(readings), len({r["id"] for r in readings}))
        related = [r for r in readings if r["longitude_series_ids"]]
        self.assertEqual(
            (len(readings), len(related), sum(not r["qualification"] for r in related)),
            (248, 144, 138),
        )
        by_id = {r["id"]: r for r in readings}
        for r in traces:
            if r["result_kind"] in ("Copenhagen alignment", "computed opposition"):
                self.assertEqual(r["distances_in_cited_series"], "0")
            if r["explicit_repeated_reading_id"]:
                direct = by_id[r["explicit_repeated_reading_id"]]
                self.assertIn(r["longitude_id"], direct["longitude_series_ids"].split())
        self.assertEqual(sum(bool(r["explicit_repeated_reading_id"]) for r in traces), 2)
        self.assertTrue(
            all(not r["measured_minus_computed_arcmin"] for r in readings if r["qualification"])
        )
        self.assertEqual(sum(r["qualification"] == "struck in the source" for r in related), 4)
        for r in related:
            if r["julian_date"] == "1595-10-30":
                self.assertNotEqual(r["star_code"], "Cap")
        # Use the corrected clock in the brace; the evening continuation advances a full dial.
        corrected = by_id["assertion-v12-804327a660b966af25c1"]
        self.assertEqual(Fraction(corrected["seconds_from_noon"]), 8 * 3600 + 28 * 60 + 20)
        rollover = next(
            r for r in related if r["julian_date"] == "1595-10-27" and r["clock_seconds"] == "3600"
        )
        self.assertEqual(rollover["seconds_from_noon"], str(13 * 3600))
        differences = {s["step"]: float(s["computed_minus_printed_arcsec"]) for s in steps}
        self.assertAlmostEqual(
            differences["Two distances in ecliptic coordinates"], -4.555, delta=0.001
        )
        self.assertEqual(differences["Apply printed parallax addition"], 0)
        self.assertAlmostEqual(differences["Old minus new sextant limited right ascensions"], 0)
        self.assertAlmostEqual(
            differences["Aldebaran right ascension minus resulting Mars right ascension"], 36000
        )

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released catalog")
    def test_input_provenance(self):
        import mars_1595_measurements as m

        path = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri()
        with (
            closing(sqlite3.connect(f"{path}?mode=ro", uri=True)) as db,
            tempfile.TemporaryDirectory() as temp,
        ):
            m.write_tables(Path(temp), db)


if __name__ == "__main__":
    unittest.main()
