"""Checks for the Venus observing-log, triangle, and sextant studies."""

import csv
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


def rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


@unittest.skipUnless(
    importlib.util.find_spec("scipy"), "study comparisons need analysis dependencies"
)
class VenusFollowupTests(unittest.TestCase):
    def assert_export(self, filename, generated):
        saved = rows(ROOT / "docs/figures" / filename)
        self.assertEqual(len(saved), len(generated))
        for stored, new in zip(saved, generated, strict=True):
            self.assertEqual(stored.keys(), new.keys())
            for field, value in new.items():
                if isinstance(value, float):
                    self.assertAlmostEqual(float(stored[field]), value, delta=1e-6, msg=field)
                else:
                    self.assertEqual(stored[field], str(value), field)

    def test_crossings_and_method_ranges(self):
        import venus_reductions as study

        audit = study.nightly()
        self.assertEqual(len(audit), 14)
        self.assertEqual({r["implied_colatitude_arcsec"] for r in audit}, {122715})
        self.assertEqual(len({r["recap_event_id"] for r in audit}), 7)
        crossings = {(int(r["day"]), r["phase"]): r for r in audit}
        self.assertEqual(crossings[18, "evening"]["recap_minus_corrected_seconds"], 55)
        self.assertEqual(crossings[21, "evening"]["ring_declinations"], "")
        self.assertEqual(crossings[26, "evening"]["recap_ring_minus_high_arcsec"], 40)
        for r in audit:
            self.assertEqual(
                len(r["altitudes"].split("|")), len(r["altitude_instruments"].split("|"))
            )
        gaps = study.method_changes(audit)
        self.assertEqual(
            [r["recap_difference_of_changes_arcsec"] for r in gaps],
            [65, 165, 95, -140, -85, -135, -65],
        )
        self.assertEqual(gaps[5]["nightly_difference_min_arcsec"], "")
        self.assertEqual(gaps[1]["nightly_difference_min_arcsec"], 95.6)
        self.assertLess(gaps[2]["nightly_difference_min_arcsec"], 0)
        self.assertGreater(gaps[2]["nightly_difference_max_arcsec"], 0)
        self.assert_export("venus-1590-recap-audit.csv", audit)
        self.assert_export("venus-1590-method-changes.csv", gaps)

    def test_printed_triangles(self):
        import venus_reductions as study

        result = study.triangles()
        self.assertAlmostEqual(result[0]["calculated"], 334.47477, places=4)
        self.assertEqual(result[2]["printed"], 560)
        self.assertAlmostEqual(result[2]["calculated"], 588.56924, places=4)
        self.assertAlmostEqual(result[4]["calculated"], 588.214865, places=5)
        self.assertEqual(round(result[7]["calculated"]), 592)
        self.assert_export("venus-1595-triangles.csv", result)

    def test_copenhagen_epochs_separations_and_refraction(self):
        from later_comets import separation, unit
        import venus_copenhagen as study

        result = study.study()
        self.assertEqual(len(result), 52)
        nominal = [r for r in result if r["time_case"] == "nominal" and r["rule"] == "airless"]
        cache = rows(study.HERE / "venus-1610-ephemeris.csv")
        observations = rows(study.HERE / "venus-1610-distances.csv")
        for observed, cached, computed in zip(observations, cache, nominal, strict=True):
            self.assertEqual(observed["id"], computed["reading_id"])
            self.assertAlmostEqual(
                float(cached["jd_ut"]),
                study.jd(1610, observed["julian_date"], observed["local_hour"]),
                places=7,
            )
            independently = separation(
                unit(float(cached["sun_longitude"]), float(cached["sun_latitude"])),
                unit(float(cached["venus_longitude"]), float(cached["venus_latitude"])),
            )
            self.assertAlmostEqual(
                computed["airless_separation_arcmin"], independently, delta=0.0001
            )
        mean = [r for r in result if "Longomontanus" in r["rule"]]
        nominal_mean = [r for r in mean if r["time_case"] == "nominal"]
        self.assertEqual(
            [round(r["calculated_minus_recorded_arcmin"], 2) for r in nominal_mean],
            [5.07, 3.08, -2.49, -3.09],
        )
        (same,) = [r for r in mean if r["time_case"].startswith("same modeled")]
        self.assertEqual(same["solar_airless_alt_deg"], nominal_mean[0]["solar_airless_alt_deg"])
        self.assertAlmostEqual(same["minutes_from_1420"], 2.159, places=3)
        self.assert_export("venus-1610-refraction.csv", result)
