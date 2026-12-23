"""Check explorer identities and the October 25 path through the printed calculation."""

import json
import math
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


class MarsExplorerTests(unittest.TestCase):
    def test_orbital_sightlines_at_every_selected_epoch(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())["orbits"]
        results = explorer.read(explorer.FIGURES / "mars-1595-results.csv")
        self.assertEqual(set(data["models"]), {"ptolemaic", "copernican", "tychonic", "modern"})
        for key, model in data["models"].items():
            self.assertEqual(len(model["trail"]), len(data["trail_jd"]))
            self.assertEqual(set(model["epochs"]), {r["longitude_id"] for r in results})
            for r in results:
                ex, ey, mx, my, gx, gy = model["epochs"][r["longitude_id"]]
                self.assertEqual((ex, ey) if key in ("ptolemaic", "tychonic") else (gx, gy), (0, 0))
                lon = math.degrees(math.atan2(my - ey, mx - ex))
                diff = (lon - float(r[f"{key}_longitude_degrees"]) + 180) % 360 - 180
                self.assertLess(abs(diff), 0.000002)

    def test_withheld_rows_and_folds_match_the_published_fit(self):
        import mars_explorer as explorer

        campaigns = json.loads(explorer.OUTPUT.read_text())["campaigns"]
        predictions = explorer.read(explorer.FIGURES / "mars-withheld-predictions.csv")
        scored = {
            r["id"]: r["withheld"]
            for c in campaigns.values()
            for r in c["reductions"]
            if "withheld" in r
        }
        self.assertEqual(len(scored), 65)
        self.assertEqual(scored, {r["longitude_id"]: r for r in predictions})
        for fold in explorer.read(explorer.FIGURES / "mars-withheld-folds.csv"):
            campaign = campaigns[fold["opposition"]]
            self.assertEqual(campaign["fold"], fold)
            timed = {r["id"] for r in campaign["reductions"] if r["timing"] == "printed"}
            self.assertTrue(
                {r["longitude_id"] for r in predictions if r["opposition"] == fold["opposition"]}
                <= timed
            )

    def test_refraction_presets_match_the_1587_study_at_a_low_altitude(self):
        import mars_explorer as explorer
        import mars_parallax_1587 as study
        from refraction_tables import COLD, STANDARD

        sky = study.Sky()
        source = study.read("mars-parallax-readings.csv")[0]
        night = json.loads(explorer.OUTPUT.read_text())["parallax"][source["julian_date"]]
        row = next(r for r in night["readings"] if r["id"] == source["id"])
        for model, column, air in (
            ("standard", "refraction_arcsec", STANDARD),
            ("cold", "cold_refraction_arcsec", COLD),
            ("tycho", "tycho_refraction_arcsec", study.tycho_table()),
        ):
            reference = study.evaluate(sky, [source], air=air)[0]
            self.assertAlmostEqual(row[column], reference["refraction"], delta=0.00051)
            if model != "standard":
                projections = row["alternate_projections"][model]
                self.assertAlmostEqual(projections["modern"], reference["modern"], delta=0.00051)
                self.assertAlmostEqual(projections["historical"], reference["tycho"], delta=0.00051)
        jd, hip = study.instant(source), source["hip"]
        factor = (
            sky.distance(jd, hip, study.PROBE, None) - sky.distance(jd, hip, air=None)
        ) / study.PROBE
        airless = row["alternate_projections"]["none"]
        self.assertAlmostEqual(airless["modern"], factor * sky.modern_parallax(jd), delta=0.00051)
        self.assertAlmostEqual(airless["historical"], factor * sky.tycho_parallax, delta=0.00051)

    def test_observer_geometry_matches_the_study_at_both_distances_and_clocks(self):
        import mars_explorer as explorer
        import mars_parallax_1583 as early
        import mars_parallax_1587 as late
        from refraction_tables import COLD, STANDARD

        nights = json.loads(explorer.OUTPUT.read_text())["parallax"]
        for night in ("1582-11-25", "1587-02-23"):
            printed = early.Sky() if night.startswith("1582") else late.Sky()
            adjusted = (
                printed
                if night.startswith("1582")
                else late.Sky("mars-parallax-clock-ephemeris.csv")
            )
            readings = nights[night]["readings"]
            for row in (readings[0], readings[-1]):
                for epoch, sky in ((row, printed), (row["clock_adjusted"], adjusted)):
                    jd, geometry = epoch["jd_ut"], epoch["geometry"]
                    self.assertAlmostEqual(math.hypot(*geometry["observer"]), 1, places=9)
                    self.assertLess(math.dist(geometry["observer"], late.zenith(jd)), 4e-8)
                    for name, air in (
                        ("none", None),
                        ("standard", STANDARD),
                        ("cold", COLD),
                        ("tycho", late.tycho_table()),
                    ):
                        rays = {
                            key: late.unit(math.radians(ra), math.radians(dec))
                            for key, (ra, dec) in geometry["frames"][name].items()
                        }
                        for key, parallax in (
                            ("center", 0),
                            ("historical", sky.tycho_parallax),
                            ("modern", None),
                        ):
                            expected = sky.distance(jd, row["hip"], parallax, air)
                            self.assertAlmostEqual(
                                late.angle(rays[key], rays["star"]), expected, delta=0.0001
                            )

    def test_altitude_adjustments_use_published_checks_and_supported_epochs(self):
        import mars_explorer as explorer
        import mars_parallax_1583 as early
        import mars_parallax_1587 as late

        nights = json.loads(explorer.OUTPUT.read_text())["parallax"]
        for year in (1583, 1587):
            published = explorer.read(explorer.FIGURES / f"mars-parallax-{year}-clocks.csv")
            for c in published:
                night = c.get("night") or c["julian_date"]
                checks = nights[night]["clock_evidence"]
                if year == 1583:
                    start, end = map(float, c["hours_after_noon"].split(" to "))
                    match = next(e for e in checks if (e["start"], e["end"]) == (start, end))
                else:
                    match = next(e for e in checks if e["session"] == c["session"])
                self.assertEqual(
                    (match["count"], match["minutes"]),
                    (int(c["altitudes"]), float(c["clock_offset_minutes"])),
                )
        night = "1582-11-25"
        sky = early.Sky()
        altitudes = [
            r for r in late.read("mars-parallax-1583-altitudes.csv") if r["night"] == night
        ]
        _, lines = early.clock_checks(sky, altitudes)
        observations = [
            r for r in late.read("mars-parallax-1583-readings.csv") if r["night"] == night
        ]
        adjusted = early.evaluate(sky, observations, shift=early.clock_shift(lines))
        by_id = {r["row"]["id"]: r for r in adjusted}
        for r in nights[night]["readings"]:
            expected = by_id[r["id"]]
            values = r["clock_adjusted"]
            self.assertAlmostEqual(values["jd_ut"], expected["jd"], delta=6e-9)
            self.assertAlmostEqual(
                values["geocentric_arcsec"], expected["geocentric"], delta=0.00006
            )
            self.assertAlmostEqual(
                values["refraction_arcsec"], expected["refraction"], delta=0.00051
            )
        sky = late.Sky()
        shifted = late.Sky(ephemeris="mars-parallax-clock-ephemeris.csv")
        records = late.evaluate(sky, late.read("mars-parallax-readings.csv"))
        _, offsets = late.clock_check(sky, records)
        wanted = set()
        for r in records:
            date, phase = r["key"]
            row = next(v for v in nights[date]["readings"] if v["id"] == r["row"]["id"])
            if (date, phase) not in offsets:
                self.assertIsNone(row["clock_adjusted"])
                continue
            minutes = offsets[date, phase]
            jd = r["jd"] + minutes / 1440
            wanted.add(f"{jd:.6f}")
            self.assertAlmostEqual(row["clock_adjusted"]["minutes"], minutes, delta=0.000001)
            self.assertAlmostEqual(row["clock_adjusted"]["jd_ut"], jd, delta=6e-9)
            # Check the new Horizons sample against motion over the original ten-minute baseline.
            u, _ = sky.planet(r["jd"])
            v, _ = sky.planet(r["jd"] + late.STEP_MINUTES / 1440)
            w, _ = shifted.planet(jd)
            self.assertLess(late.angle(w, u + (v - u) * minutes / late.STEP_MINUTES), 0.003)
        self.assertEqual(len(wanted), 36)
        self.assertEqual(set(shifted.mars), wanted)

    def test_motion_removed_from_same_star_at_common_nightly_epoch(self):
        import mars_explorer as explorer

        nights = json.loads(explorer.OUTPUT.read_text())["parallax"]
        published = {
            r["id"]: r
            for year in (1583, 1587)
            for r in explorer.read(explorer.FIGURES / f"mars-parallax-{year}-readings.csv")
        }
        inputs = {
            r["id"]: r
            for name in (
                "mars-parallax-1583-readings",
                "mars-parallax-1583-extension",
                "mars-parallax-readings",
            )
            for r in explorer.read(explorer.HERE / f"{name}.csv")
        }
        self.assertEqual(len(nights), 11)
        rows = [r for night in nights.values() for r in night["readings"]]
        self.assertEqual(len(rows), 166)
        self.assertEqual({r["id"] for r in rows}, set(inputs))
        for n, night in nights.items():
            readings = night["readings"]
            self.assertEqual(night["jd_ut"], min(r["jd_ut"] for r in readings))
            self.assertEqual(readings[0]["motion_arcsec"], 0)
            for r in readings:
                orig = inputs[r["id"]]
                self.assertEqual(
                    (r["night"], r["observed_exact_arcsec"], r["hip"]),
                    (n, orig["separation_arcseconds_exact"], orig["hip"]),
                )
                star = night["stars"][r["hip"]]
                a, b = map(math.radians, star["direction"])
                c, d = map(math.radians, night["mars_direction"])
                sep = (
                    math.degrees(
                        math.acos(
                            math.sin(b) * math.sin(d) + math.cos(b) * math.cos(d) * math.cos(a - c)
                        )
                    )
                    * 3600
                )
                self.assertAlmostEqual(sep, star["reference_arcsec"], delta=0.001)
                self.assertAlmostEqual(
                    r["motion_arcsec"], r["geocentric_arcsec"] - sep, delta=0.001
                )
                self.assertAlmostEqual(
                    r["corrected_arcsec"] + r["motion_arcsec"],
                    float(Fraction(r["observed_exact_arcsec"])),
                    delta=0.0001,
                )
                if r["id"] in published:
                    source = published[r["id"]]
                    self.assertAlmostEqual(
                        r["refraction_arcsec"], float(source["refraction_arcsec"]), delta=0.501
                    )
                    if (
                        min(
                            float(source[k])
                            for k in ("computed_altitude_degrees", "star_altitude_degrees")
                        )
                        > 21
                    ):
                        self.assertEqual(r["tycho_refraction_arcsec"], 0)
                    self.assertAlmostEqual(
                        r["geocentric_arcsec"],
                        float(published[r["id"]]["geocentric_arcmin"]) * 60,
                        delta=0.301,
                    )
        self.assertTrue(any(r["hours"] > 12 for r in nights["1587-03-10"]["readings"]))
        self.assertEqual([r["night"] for r in rows if r["use"] == "alignment"], ["1583-01-16"])
        (dec,) = nights["1582-12-26"]["worksheets"]
        jan = nights["1583-01-17"]["worksheets"]
        self.assertEqual(set(dec["rates"].values()), {671.875, 642.3125})
        self.assertEqual([w["apparent"] for w in [dec, *jan]], [689, 420, 450])
        for w in [dec, *jan]:
            self.assertEqual(
                w["apparent"] - sum(int(e["coords"]["along_par"]["arcsec"]) for e in w["epochs"]),
                w["printed_corrected"],
            )

    def test_sky_coordinates_keep_missing_latitudes_and_epochs(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())
        track = {
            r["longitude_id"]: r for r in explorer.read(explorer.FIGURES / "mars-1595-results.csv")
        }
        jpl = {r["key"]: r for r in explorer.read(explorer.HERE / "mars-ephemeris.csv")}
        for r in data["longitudes"]:
            self.assertEqual(r["latitude_id"], track[r["id"]]["latitude_id"])
            self.assertEqual(r["latitude_arcsec"], track[r["id"]]["latitude_arcseconds_exact"])
            self.assertEqual(r["de441_lat"], jpl[r["id"]]["latitude_degrees"])
            self.assertEqual(r["jd_ut"], jpl[r["id"]]["jd_ut"])
        self.assertEqual(sum(bool(r["latitude_id"]) for r in data["longitudes"]), 17)
        self.assertEqual(
            {s["hip"] for s in data["sky"]["stars"]}, {r["hip"] for r in data["distances"]}
        )
        self.assertEqual(len(data["sky"]["path"]), 114)

    def test_worksheet_signals_use_each_worksheets_distance_axis_and_clock(self):
        import mars_explorer as explorer
        import mars_parallax_1583 as early
        import mars_parallax_1587 as late
        import numpy as np

        nights = json.loads(explorer.OUTPUT.read_text())["parallax"]
        sky = early.Sky()
        for night in ("1582-12-26", "1583-01-17"):
            for w in nights[night]["worksheets"]:
                self.assertEqual(w["radii"], 721 if night.startswith("1582") else 778)
                for s in w["scenarios"]:
                    epochs = []
                    for jd in (s["start_jd"], s["end_jd"]):
                        planet, radii = sky.planet(jd)
                        center = late.of_date(planet, jd)
                        up = late.zenith(jd)
                        rays = (center, center - up / w["radii"], center - up / radii)
                        if w["id"] == "dec_night":
                            tilt = math.radians(late.mean_elements(jd)[2])
                            east = np.array([0, math.cos(tilt), math.sin(tilt)])
                            epochs.append(
                                [-math.atan2(v @ east, v[0]) * late.ARCSECONDS for v in rays]
                            )
                        else:
                            foot = w["id"] == "jan_foot_night"
                            star = late.of_date(
                                late.star_direction(sky.stars["25428" if foot else "49669"], jd), jd
                            )
                            epochs.append([(-1 if foot else 1) * late.angle(v, star) for v in rays])
                    geo, historical, modern = np.subtract(*reversed(epochs))
                    for key, value in (
                        ("geocentric_motion", geo),
                        ("historical_signal", historical - geo),
                        ("de441_signal", modern - geo),
                    ):
                        self.assertAlmostEqual(s[key], value, delta=0.00015)
                    self.assertAlmostEqual(
                        (s["end_jd"] - s["start_jd"]) * 86400, s["elapsed_seconds"], delta=20
                    )

    def test_campaigns_use_published_differences_and_reviewed_tenth_opposition(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())["campaigns"]
        self.assertEqual(len(data), 10)
        earlier = {
            r["longitude_id"]: r
            for r in explorer.read(explorer.FIGURES / "mars-oppositions-results.csv")
        }
        for number, campaign in data.items():
            if number != "X":
                for row in campaign["reductions"]:
                    original = earlier[row["id"]]
                    for model, delta in row["delta"].items():
                        self.assertEqual(delta, original[f"{model}_minus_log_arcmin"])
        tenth = data["X"]["reductions"]
        self.assertEqual(len(tenth), 13)
        self.assertEqual(sum(r["timing"] == "printed" for r in tenth), 6)
        self.assertEqual(sum(r["timing"] == "calculated" for r in tenth), 1)
        repeats = {r["repeat_id"]: r for r in tenth if r["repeat_id"]}
        self.assertEqual(len(repeats), 4)
        self.assertFalse(set(repeats) & {r["id"] for r in tenth})
        for p in data["X"]["predictions"]:
            r = repeats[p["reference_id"]]
            self.assertEqual(p["date"], r["date"])
            self.assertEqual(
                Fraction(p["delta"]), 60 * (Fraction(p["degrees"]) - Fraction(r["degrees"]))
            )
        self.assertTrue(any(not p["degrees"] and p["delta"] for p in data["VIII"]["predictions"]))

    def test_published_links_and_values(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())
        self.assertEqual(len(data["distances"]), 248)
        self.assertEqual(len(data["longitudes"]), 21)
        self.assertEqual(len(data["steps"]), 56)
        case = next(r for r in data["longitudes"] if r["id"].endswith("8fad832b40a7dee4ed8d"))
        self.assertEqual(case["date"], "1595-10-25")
        self.assertEqual(case["reading"], "19° 53′ 0″ ♉")
        self.assertTrue(data["pages"][case["page"]].startswith("https://"))
        operands = [data["premises"][i]["reading"] for i in case["operands"]]
        self.assertEqual(set(operands), {"15° 11′", "30° 55′"})
        step = next(r for r in data["steps"] if r["case"] == case["id"])
        self.assertAlmostEqual(float(step["difference"]), -4.555)
        cases = {r["id"] for r in data["longitudes"]}
        self.assertTrue(
            all(set(r["cases"]) <= cases for r in data["distances"] + data["declinations"])
        )
        self.assertEqual(
            sum(bool(r["cases"]) and r["difference"] != "" for r in data["distances"]), 138
        )
        for r in data["distances"]:
            self.assertEqual(bool(r["qualification"]), r["difference"] == "")
        nights = data["parallax"]
        self.assertEqual(nights["1582-12-26"]["log_alone"]["implied_arcsec"], -37)
        self.assertEqual(nights["1587-03-10"]["log_alone"]["session_error_arcsec"], 1230)
        fitted = [
            r["log_alone"] for n in nights.values() for r in n["readings"] if "log_alone" in r
        ]
        self.assertEqual(len(fitted), 132)
        self.assertTrue(all(block["nights"] >= 2 for block in fitted))

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released SQLite catalog")
    def test_regeneration_from_release(self):
        import mars_explorer as explorer

        url = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            self.assertEqual(explorer.dataset(db), json.loads(explorer.OUTPUT.read_text()))
