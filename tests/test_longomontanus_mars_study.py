"""Longomontanus's theory of Mars: its inputs match the catalog and its tables regenerate."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def degrees(whole, minutes=0, seconds=0):
    return whole + minutes / 60 + seconds / 3600


class LongomontanusMarsSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import longomontanus_mars_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, items = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("longomontanus-mars-observations.csv", chosen.ROW_FIELDS, rows),
                ("longomontanus-mars-inputs.csv", chosen.ITEM_FIELDS, items),
            ):
                chosen.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_rows_near_an_opposition_are_those_of_the_oppositions_study(self):
        ours = {
            row["longitude_id"]: row
            for row in records(EXAMPLES / "longomontanus-mars-observations.csv")
            if row["opposition"]
        }
        theirs = {row["longitude_id"]: row for row in records(EXAMPLES / "mars-observations.csv")}
        self.assertEqual(set(ours), set(theirs))
        for identifier, row in theirs.items():
            self.assertEqual(ours[identifier], row, identifier)

    def test_every_row_has_one_date_and_a_printed_sign(self):
        rows = records(EXAMPLES / "longomontanus-mars-observations.csv")
        self.assertEqual(len({row["longitude_id"] for row in rows}), len(rows))
        for row in rows:
            date.fromisoformat(row["julian_date"])
            self.assertTrue(row["longitude_degrees_exact"], row["longitude_id"])
        self.assertTrue(any(not row["opposition"] for row in rows))

    def test_rows_of_one_date_share_a_weight_of_one(self):
        from fractions import Fraction

        totals = {}
        for row in records(EXAMPLES / "longomontanus-mars-observations.csv"):
            totals[row["julian_date"]] = totals.get(row["julian_date"], 0) + Fraction(
                row["date_weight"]
            )
        self.assertEqual(set(totals.values()), {1})

    def test_every_element_and_example_is_a_catalog_quantity(self):
        items = {row["item"]: row for row in records(EXAMPLES / "longomontanus-mars-inputs.csv")}
        for name in (
            "radius of the first epicycle",
            "radius of the second epicycle",
            "least semidiameter of the annual orb, as derived",
            "least semidiameter of the annual orb, as directed",
            "greatest inequality of the annual orb from the Sun",
            "mean longitude at the epoch of Christ",
            "apogee at the epoch of Christ",
            "motion in longitude in 1000 Julian years",
            "motion of the apogee in 1000 Julian years",
            "northern node at the epoch of Christ",
            "motion of the northern node in 1000 Julian years",
            "inclination",
            "1587: longitude from the mean equinox",
            "1594: anomaly of Mars",
            "1613: longitude within Cancer",
        ):
            self.assertTrue(items[name]["id"].startswith("assertion-s"), name)
            self.assertTrue(items[name]["value_exact"], name)
        self.assertEqual(items["radius of the first epicycle"]["value_exact"], "14840")
        self.assertEqual(
            items["least semidiameter of the annual orb, as directed"]["value_exact"], "631000"
        )


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class LongomontanusMarsStudyTests(unittest.TestCase):
    def theory(self, least="as derived"):
        import longomontanus_mars as study

        return study.Theory(study.items(), study.sun(), least)

    def test_published_tables_regenerate_from_committed_inputs(self):
        import longomontanus_mars as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in (
                "examples",
                "oppositions",
                "rows",
                "summary",
                "cycle",
                "elongation",
                "elements",
            ):
                file = f"longomontanus-mars-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_cached_ephemeris_holds_the_instants_of_the_study(self):
        import longomontanus_mars as study

        cached = records(EXAMPLES / "longomontanus-mars-ephemeris.csv")
        self.assertEqual(
            [(row["key"], row["jd_ut"]) for row in cached],
            [(key, f"{jd:.6f}") for key, jd in study.wanted()],
        )

    def test_the_grid_runs_every_ten_days_from_1580_to_1601(self):
        import longomontanus_mars as study
        import mars_model as mm

        grid = study.grid()
        self.assertEqual(grid[0], mm.julian_day_number(date(1580, 1, 1)))
        self.assertEqual(grid[1] - grid[0], 10)
        self.assertLessEqual(grid[-1], mm.julian_day_number(date(1601, 1, 1)))
        self.assertGreater(grid[-1] + 10, mm.julian_day_number(date(1601, 1, 1)))

    def test_table_time_is_the_printed_hour_at_uraniborg(self):
        import longomontanus_mars as study
        import longomontanus_sun as ls
        import mars_model as mm

        day = date(1587, 1, 15)
        hours = 15 + 50 / 60
        self.assertAlmostEqual(
            study.table_days(mm.jd_ut(day, 12 + hours)), ls.day_count(day) + hours / 24, places=6
        )

    def test_mean_motions_reach_the_printed_places_of_1600(self):
        import longomontanus_mars as study
        import longomontanus_sun as ls

        theory = self.theory()
        days = ls.day_count(date(1601, 1, 1))
        printed = study.items()
        longitude, _anomaly = theory.mean(days)
        self.assertAlmostEqual(
            longitude, study.value("mean longitude at the end of 1600") / 3600, delta=5 / 3600
        )
        self.assertAlmostEqual(
            theory.apogee(days), study.value("apogee at the end of 1600") / 3600, delta=30 / 3600
        )
        node = float(printed["northern node at the end of 1600"]["value_exact"]) / 3600
        self.assertAlmostEqual(theory.node(days) % 30, node, delta=30 / 3600)

    def test_anomaly_is_the_mean_longitude_less_the_apogee(self):
        theory = self.theory()
        longitude, anomaly = theory.mean(500000.0)
        self.assertAlmostEqual((longitude - theory.apogee(500000.0)) % 360, anomaly, places=9)

    def test_first_inequality_follows_the_two_epicycles(self):
        theory = self.theory()
        equation, distance = theory.first(0.0)
        self.assertAlmostEqual(equation, 0.0, places=9)
        self.assertAlmostEqual(distance, 1 + 0.1484 - 0.0371, places=9)
        self.assertAlmostEqual(theory.first(180.0)[1], 1 - 0.1484 + 0.0371, places=9)
        # The example of 1613: 3° 31½′ to add at an anomaly of 11 signs 8° 27′ 40″.
        equation, _distance = theory.first(degrees(338, 27, 40))
        self.assertAlmostEqual(equation, degrees(3, 31.5), delta=0.5 / 60)
        # The example of 1587: 1° 4′ 3″ to subtract and a distance of 1,110,680.
        # The two epicycles give 1,110,798 at that anomaly.
        equation, distance = theory.first(degrees(6, 24, 20))
        self.assertAlmostEqual(equation, -degrees(1, 4, 3), delta=10 / 3600)
        self.assertAlmostEqual(distance, 1.110680, delta=2e-4)
        # The example of 1594: 10° 33′ 30″ to add and a distance of 9,969,763.
        # The two epicycles give 10° 32′ 55″ and 9,969,565 at that anomaly.
        equation, distance = theory.first(degrees(259, 42, 20))
        self.assertAlmostEqual(equation, degrees(10, 33, 30), delta=45 / 3600)
        self.assertAlmostEqual(distance, 0.9969763, delta=3e-5)

    def test_semidiameter_follows_the_printed_table_and_its_rule(self):
        import longomontanus_mars as study

        theory = self.theory()
        for anomaly, printed in ((0, 23500), (60, 17625), (90, 11750), (120, 5875), (180, 0)):
            self.assertAlmostEqual(theory.analogy(anomaly), printed, delta=0.5)
        self.assertAlmostEqual(theory.analogy(30), 21927, delta=2)
        self.assertAlmostEqual(theory.analogy(340), 22791, delta=2)
        # The example of 1613: 38,743 added to 630,275 makes 669,018.
        found = theory.semidiameter(degrees(278, 42), degrees(341, 59))
        printed = study.parts_of("1613: semidiameter of the annual orb")
        self.assertAlmostEqual(found, printed / 1e6, places=5)
        directed = self.theory("as directed").semidiameter(degrees(278, 42), degrees(341, 59))
        self.assertAlmostEqual(directed - found, (631000 - 630275) / 1e6, places=9)

    def test_the_seen_place_closes_the_triangle_of_the_worked_examples(self):
        import longomontanus_mars as study

        # 1613: the Sun at 14° 31′ 20″, Mars on the eccentric at 131° 5½′.
        longitude, _distance = study.seen(
            degrees(14, 31, 20), 0.669018, degrees(131, 5.5), 1.105305
        )
        self.assertAlmostEqual(longitude, degrees(94, 30.25), delta=0.5 / 60)
        # 1587: the Sun at 305° 39′ 24″, Mars on the eccentric at 153° 37′ 19″.
        longitude, _distance = study.seen(
            degrees(305, 39, 24), 0.657538, degrees(153, 37, 19), 1.110680
        )
        self.assertAlmostEqual(longitude, degrees(183, 48, 59), delta=0.5 / 60)

    def test_at_opposition_mars_is_seen_at_its_place_on_the_eccentric(self):
        import longomontanus_mars as study

        longitude, distance = study.seen(47.5 + 180, 0.6446, 47.5, 0.9747)
        self.assertAlmostEqual(longitude, 47.5, places=9)
        self.assertAlmostEqual(distance, 0.9747 - 0.6446, places=9)

    def test_an_error_on_the_eccentric_grows_when_seen_at_opposition(self):
        import longomontanus_mars as study

        exact, _ = study.seen(47.5 + 180, 0.6446, 47.5, 0.9747)
        moved, _ = study.seen(47.5 + 180, 0.6446, 47.5 - 2 / 60, 0.9747)
        self.assertAlmostEqual((exact - moved) * 60, 2 * 0.9747 / (0.9747 - 0.6446), delta=0.01)

    def test_theory_reproduces_the_example_of_1587(self):
        import longomontanus_mars as study

        found = self.theory().place(study.example_days("1587"))
        for name, key, limit in (
            ("1587: mean longitude of Mars", "mean", 5),
            ("1587: place of the Sun from the mean equinox", "sun", 5),
            ("1587: anomaly of Mars", "anomaly", 8 * 60),
            ("1587: place on the eccentric", "eccentric", 2 * 60),
            ("1587: anomaly of the annual orb", "annual_anomaly", 2 * 60),
            ("1587: longitude from the mean equinox", "from_mean_equinox", 3 * 60),
        ):
            self.assertAlmostEqual(found[key] * 3600, study.value(name), delta=limit, msg=name)
        self.assertAlmostEqual(
            found["equinox"] * 3600, study.value("1587: inequality of the equinox"), delta=5
        )
        self.assertAlmostEqual(
            found["semidiameter"] * 1e6,
            study.parts_of("1587: semidiameter of the annual orb"),
            delta=200,
        )

    def test_theory_reproduces_the_examples_of_1594_and_1613(self):
        import longomontanus_mars as study

        early = self.theory().place(study.example_days("1594"))
        self.assertAlmostEqual(
            (early["mean"] + early["equinox"]) * 3600,
            study.value("1594: mean longitude from the true equinox"),
            delta=60,
        )
        self.assertAlmostEqual(
            early["anomaly"] * 3600, study.value("1594: anomaly of Mars"), delta=15
        )
        late = self.theory().place(study.example_days("1613"))
        self.assertAlmostEqual(
            (late["mean"] + late["equinox"]) * 3600,
            study.value("1613: mean longitude from the true equinox"),
            delta=60,
        )
        self.assertAlmostEqual(
            late["anomaly"] * 3600, study.value("1613: anomaly of Mars"), delta=120
        )
        self.assertAlmostEqual(
            late["longitude"] % 30 * 3600, study.value("1613: longitude within Cancer"), delta=120
        )

    def test_the_directed_semidiameter_carries_mars_farther_from_the_sun_side(self):
        import longomontanus_mars as study

        days = study.example_days("1587")
        derived = self.theory("as derived").place(days)
        directed = self.theory("as directed").place(days)
        self.assertAlmostEqual(directed["semidiameter"] - derived["semidiameter"], 725e-6, places=9)
        self.assertGreater(directed["longitude"], derived["longitude"])
        self.assertAlmostEqual(directed["eccentric"], derived["eccentric"], places=9)

    def test_latitude_follows_the_inclined_orb(self):
        import longomontanus_mars as study

        theory = self.theory()
        tilt = study.value("inclination") / 3600
        self.assertAlmostEqual(theory.latitude(1.0, 90.0, 1.0), tilt, delta=1e-3)
        self.assertAlmostEqual(theory.latitude(1.0, 0.0, 1.0), 0.0, places=9)
        self.assertAlmostEqual(theory.latitude(1.0, 270.0, 1.0), -tilt, delta=1e-3)
        self.assertGreater(theory.latitude(1.0, 90.0, 0.5), theory.latitude(1.0, 90.0, 1.0))
        found = theory.place(study.example_days("1587"))
        self.assertAlmostEqual(found["node"] * 3600, study.value("1587: northern node"), delta=90)
        self.assertAlmostEqual(
            found["latitude"] * 3600, study.value("1587: latitude by his table"), delta=5 * 60
        )

    def test_rows_fall_in_four_sets(self):
        import longomontanus_mars as study

        self.assertEqual(
            study.named({"julian_date": "1570-03-01", "opposition": ""}), "before 1580"
        )
        self.assertEqual(
            study.named({"julian_date": "1595-10-30", "opposition": "VIII"}), "near an opposition"
        )
        self.assertEqual(
            study.named({"julian_date": "1594-01-03", "opposition": ""}), "away from opposition"
        )
        self.assertEqual(
            study.named({"julian_date": "1600-01-20", "opposition": "X"}), "1599 and 1600"
        )
        self.assertEqual(
            study.named({"julian_date": "1599-03-01", "opposition": ""}), "1599 and 1600"
        )

    def test_an_offset_placed_in_the_rows_is_recovered(self):
        import longomontanus_mars as study

        theory = self.theory("as directed")
        rows = [row for row in study.observations() if row["time_basis"].startswith("printed")]
        ephemeris = study.load_ephemeris()
        for row in rows:
            found = theory.place(study.table_days(row["jd_ut"]))
            row["longitude_degrees_exact"] = repr(float(found["longitude"] - 5 / 60))
            row["latitude_arcseconds_exact"] = repr(float(found["latitude"] * 3600 + 120))
        lines = study.row_records(rows, ephemeris)
        for line in lines:
            self.assertAlmostEqual(float(line["theory_minus_log_arcmin"]), 5.0, delta=0.006)
            self.assertAlmostEqual(
                float(line["theory_latitude_minus_log_arcmin"]), -2.0, delta=0.006
            )
        summary = {(row["set"], row["rows_used"]): row for row in study.summary_rows(lines)}
        line = summary[("near an opposition", "with a printed hour")]
        self.assertAlmostEqual(float(line["theory_minus_log_mean_arcmin"]), 5.0, delta=0.006)
        self.assertAlmostEqual(float(line["theory_minus_log_rms_arcmin"]), 5.0, delta=0.006)

    def test_summary_counts_every_row_once(self):
        import longomontanus_mars as study

        lines = study.row_records(study.observations(), study.load_ephemeris())
        summary = study.summary_rows(lines)
        every = [row for row in summary if row["rows_used"] == "every row"]
        sets = {row["set"]: int(row["rows"]) for row in every}
        self.assertEqual(
            sum(sets[name] for name in study.SETS),
            len(records(EXAMPLES / "longomontanus-mars-observations.csv")),
        )
        self.assertEqual(
            sets["1580 to 1597"], sets["near an opposition"] + sets["away from opposition"]
        )

    def test_oppositions_table_has_his_fourteen_rows(self):
        import longomontanus_mars as study

        lines = study.opposition_rows()
        self.assertEqual([line["opposition"] for line in lines][:3], ["I", "II", "III"])
        self.assertEqual(len(lines), 14)
        eighth = lines[7]
        self.assertEqual(eighth["julian_date"], "1595-10-31")
        # His computed place of 1595 is ♉ 17° 29⅙′; the epochs give it within 1′.
        self.assertLess(abs(float(eighth["eccentric_from_epochs_minus_printed_arcmin"])), 1.0)
        # The computed place of 1589 is printed under ♍ and the observed under ♏.
        fifth = lines[4]
        self.assertLess(abs(float(fifth["printed_computed_minus_observed_arcmin"])), 5.0)
        self.assertLess(abs(float(fifth["eccentric_from_epochs_minus_printed_arcmin"])), 5.0)

    def test_example_of_1594_sets_its_own_semidiameter_beside_the_rule(self):
        import longomontanus_mars as study

        # Chapter IX finds 64,738 of a radius 100,000 from the observation of 1594.
        name = "1594: semidiameter of the annual orb from the observation"
        self.assertEqual(study.value(name), 64738)
        theory = study.Theory(study.items(), study.sun(), "as directed")
        found = theory.place(study.example_days("1594"))
        self.assertAlmostEqual(found["semidiameter"], 0.6446, delta=0.0005)
        rows = {(row["example"], row["quantity"]): row for row in study.study()["examples"][1]}
        row = rows[("1594", "semidiameter from the observation, and by the rule with 631,000")]
        self.assertEqual(row["printed_value"], "647380")
        self.assertLess(float(row["difference"]), -2000)

    def test_parts_are_read_whatever_unit_the_catalog_gives_the_cell(self):
        import longomontanus_mars as study

        self.assertEqual(study.parts_of("1587: addition to the semidiameter"), 27263)
        self.assertEqual(study.parts_of("1587: semidiameter of the annual orb"), 657538)
        self.assertEqual(study.parts_of("1613: distance from the center"), 1105305)

    def test_elongation_bands_hold_every_instant_of_the_grid(self):
        import longomontanus_mars as study

        self.assertEqual(study.band(-95.0), (-120, -90))
        self.assertEqual(study.band(179.9), (150, 180))
        self.assertEqual(study.band(-180.0), (-180, -150))
        tables = study.study()
        bands = tables["elongation"][1]
        self.assertEqual(len(bands), 13)
        self.assertEqual(sum(int(row["instants"]) for row in bands[:-1]), len(study.grid()))
        self.assertEqual(int(bands[-1]["instants"]), len(study.grid()))
        self.assertEqual(bands[-1]["elongation_from_degrees"], "-180")
        self.assertEqual(bands[-1]["elongation_to_degrees"], "180")

    def test_modern_elements_of_date_stand_beside_his(self):
        import longomontanus_mars as study

        lines = {row["element"]: row for row in study.element_rows()}
        apogee = lines["apogee at the end of 1600"]
        self.assertAlmostEqual(float(apogee["longomontanus"]), 148.70, delta=0.01)
        self.assertAlmostEqual(float(apogee["modern"]), 148.70, delta=0.1)
        tilt = lines["inclination"]
        self.assertAlmostEqual(float(tilt["longomontanus"]), 1.8333, delta=0.001)
        self.assertAlmostEqual(float(tilt["modern"]), 1.852, delta=0.002)


if __name__ == "__main__":
    unittest.main()
