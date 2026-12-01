"""The Moon's parallax from its altitudes: inputs match the catalog and tables regenerate."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

import numpy as np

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


class MoonParallaxSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import moon_parallax_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, excluded, items = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("moon-parallax-altitudes.csv", chosen.ROW_FIELDS, rows),
                ("moon-parallax-excluded.csv", chosen.EXCLUDED_FIELDS, excluded),
                ("moon-parallax-inputs.csv", chosen.ITEM_FIELDS, items),
            ):
                chosen.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_label_names_the_part_of_the_moon(self):
        import moon_parallax_select as chosen

        self.assertEqual(chosen.part("Altitude of the upper limb of ☾"), "upper limb")
        self.assertEqual(
            chosen.part("Altitude of the lower horn by the revolving quadrant"), "lower horn"
        )
        self.assertEqual(chosen.part("Altitude, upper"), "upper")
        self.assertEqual(chosen.part("Meridian altitude of the centre"), "centre")
        self.assertEqual(chosen.part("Altitude of the middle of the Moon"), "centre")
        self.assertEqual(chosen.part("Altitude, upper/lower"), "both")
        self.assertEqual(chosen.part("Altitude of the Moon"), "")

    def test_a_label_names_the_limb_and_the_side_of_the_meridian(self):
        import moon_parallax_select as chosen

        self.assertEqual(
            chosen.limb("Azimuth of the western limb of the Moon, toward the east"),
            ("western", "east"),
        )
        self.assertEqual(
            chosen.limb("Azimuth of the eastern limb of the Moon, west"), ("eastern", "west")
        )
        self.assertEqual(chosen.limb("Azimuth of the western"), ("western", ""))
        self.assertEqual(chosen.limb("Azimuth of ☾, eastern limb"), ("eastern", ""))
        self.assertEqual(chosen.limb("Azimuth"), ("", ""))

    def test_every_row_has_a_date_a_clock_a_part_and_a_limb(self):
        rows = records(EXAMPLES / "moon-parallax-altitudes.csv")
        self.assertGreater(len(rows), 100)
        self.assertEqual(len({row["altitude_id"] for row in rows}), len(rows))
        for row in rows:
            self.assertLessEqual(date.fromisoformat(row["julian_date"]).year, 1596)
            self.assertTrue(row["clock_seconds"], row["altitude_id"])
            self.assertIn(
                row["part"],
                {
                    "upper limb",
                    "lower limb",
                    "upper horn",
                    "lower horn",
                    "upper",
                    "lower",
                    "centre",
                },
            )
            self.assertIn(row["limb"], {"western", "eastern"})
            self.assertIn(row["side"], {"west", "east", ""})

    def test_printed_distances_are_those_of_tychos_table(self):
        items = {row["item"]: row for row in records(EXAMPLES / "moon-parallax-inputs.csv")}
        for name, expression, exact in (
            ("farthest at new and full Moon", "58 8", "872/15"),
            ("mean distance", "56 30", "113/2"),
            ("nearest at new and full Moon", "54 52", "823/15"),
            ("nearest at the quarters", "52⅖", "262/5"),
        ):
            self.assertEqual(items[f"distance: {name}"]["expression"], expression)
            self.assertEqual(items[f"distance: {name}"]["value_exact"], exact)
        self.assertEqual(items["diameter: farthest at new and full Moon"]["expression"], "33 9")
        self.assertEqual(items["parallax: mean distance"]["expression"], "60 51")


class MoonParallaxGeometryTests(unittest.TestCase):
    def test_sidereal_time_follows_the_worked_example(self):
        import moon_parallax as study

        # Meeus, Astronomical Algorithms, example 12.a: 1987 April 10, 0h UT.
        jd = 2446895.5
        self.assertAlmostEqual(study.mean_sidereal(jd), 197.693195, places=5)
        apparent = study.mean_sidereal(jd) + study.equation_of_equinoxes(jd)
        self.assertAlmostEqual(apparent, (13 + 10 / 60 + 46.1351 / 3600) * 15, places=4)

    def test_the_figure_of_the_earth_follows_the_worked_example(self):
        import moon_parallax as study

        # Meeus, example 11.a: Palomar, latitude 33° 21′ 22″, height 1706 m.
        rho_sin, rho_cos = study.figure(np.deg2rad(33 + 21 / 60 + 22 / 3600), 1706.0)
        self.assertAlmostEqual(rho_sin, 0.546861, places=6)
        self.assertAlmostEqual(rho_cos, 0.836339, places=6)

    def test_a_moon_overhead_shows_no_parallax(self):
        import moon_parallax as study

        rho_sin, rho_cos = study.figure(study.LATITUDE)
        declination = np.rad2deg(np.arctan2(rho_sin, rho_cos))
        found = study.topocentric(100.0, declination, 60.0, 100.0)
        self.assertAlmostEqual(found["parallax"], 0.0, places=6)
        self.assertAlmostEqual(found["azimuth"], 0.0, places=3)

    def test_a_moon_on_the_horizon_shows_its_horizontal_parallax(self):
        import moon_parallax as study

        latitude = np.rad2deg(study.LATITUDE)
        found = study.topocentric(40.0, latitude - 90.0, 60.0, 40.0)
        self.assertAlmostEqual(found["geocentric_altitude"], 0.0, places=6)
        horizontal = np.rad2deg(np.arcsin(1 / 60.0)) * 60
        self.assertAlmostEqual(found["parallax"] * 60, horizontal, delta=0.25)
        self.assertAlmostEqual(found["altitude"], -found["parallax"], places=9)
        # West of the meridian the azimuth is positive.
        west = study.topocentric(40.0, 0.0, 60.0, 70.0)
        self.assertGreater(west["azimuth"], 0)
        self.assertLess(study.topocentric(40.0, 0.0, 60.0, 10.0)["azimuth"], 0)

    def test_the_semidiameter_grows_as_the_moon_nears_the_observer(self):
        import moon_parallax as study

        latitude = np.rad2deg(study.LATITUDE)
        high = study.topocentric(40.0, 20.0, 60.0, 40.0)
        low = study.topocentric(40.0, latitude - 90.0, 60.0, 40.0)
        self.assertAlmostEqual(low["semidiameter"] * 60, 15.61, delta=0.05)
        self.assertGreater(high["semidiameter"], low["semidiameter"])

    def test_a_track_returns_its_samples_and_follows_a_curve_between_them(self):
        import moon_parallax as study

        hours = np.arange(12)
        jd = 2300000.0 + hours / 24
        ascension = (358.0 + 0.55 * hours + 0.003 * hours**2) % 360
        declination = 10 + 0.2 * hours - 0.002 * hours**2
        distance = 60 + 0.01 * hours
        track = study.Track(
            jd, ascension, declination, distance, jd[[0, -1]], [10.0, 11.0], [5.0, 5.5]
        )
        found = track.moon(jd[4])
        self.assertAlmostEqual(found[0], ascension[4], places=8)
        middle = track.moon(jd[5] + 0.5 / 24)
        self.assertAlmostEqual(middle[0], (358.0 + 0.55 * 5.5 + 0.003 * 5.5**2) % 360, places=6)
        self.assertAlmostEqual(middle[1], 10 + 0.2 * 5.5 - 0.002 * 5.5**2, places=6)
        self.assertAlmostEqual(middle[2], 60.055, places=6)
        self.assertAlmostEqual(track.sun(jd[0] + 5.5 / 24)[0], 10.5, places=6)

    def test_the_lit_figure_leans_toward_the_sun(self):
        import moon_parallax as study

        # A direction is given by its azimuth, west of south, and its altitude.
        moon = study.direction(30.0, 20.0)
        above = study.disc(moon, study.direction(30.0, 60.0))
        self.assertAlmostEqual(above["lift"], 1.0, places=6)
        self.assertAlmostEqual(above["turn"], 0.0, places=6)
        self.assertEqual(above["bulge"], 0.0)
        # A Sun on the horizon a quarter turn to the west lights the western limb.
        beside = study.disc(moon, study.direction(120.0, 0.0))
        self.assertAlmostEqual(beside["lift"], 0.0, places=6)
        self.assertAlmostEqual(beside["turn"], 1.0, places=6)
        # A Sun 150° away and below leaves a gibbous Moon dark along its upper edge.
        below = study.disc(moon, study.direction(210.0, -50.0))
        self.assertAlmostEqual(below["lift"], -1.0, places=6)
        self.assertAlmostEqual(below["bulge"], np.cos(np.deg2rad(30.0)), places=6)

    def test_the_edge_of_the_lit_figure_is_the_limb_the_horn_or_the_terminator(self):
        import moon_parallax as study

        # Toward the Sun the edge is the limb.
        self.assertEqual(study.edge(0.3, 0.0), 1.0)
        # Away from the Sun a crescent ends at its horn.
        self.assertAlmostEqual(study.edge(-0.6, 0.0), 0.8)
        self.assertAlmostEqual(study.edge(-1.0, 0.0), 0.0)
        # A gibbous Moon ends there at its terminator.
        self.assertAlmostEqual(study.edge(-1.0, 0.5), 0.5)
        self.assertAlmostEqual(study.edge(-0.6, 0.5), np.sqrt(0.73))

    def test_a_named_point_stands_a_semidiameter_or_less_from_the_centre(self):
        import moon_parallax as study

        crescent = {"lift": -0.6, "turn": 0.8, "bulge": 0.0}
        self.assertAlmostEqual(study.offset("upper limb", crescent), 0.8)
        self.assertAlmostEqual(study.offset("lower limb", crescent), -1.0)
        self.assertAlmostEqual(study.offset("upper horn", crescent), 0.8)
        self.assertAlmostEqual(study.offset("lower horn", crescent), -0.8)
        self.assertAlmostEqual(study.offset("upper", crescent), 0.8)
        self.assertAlmostEqual(study.offset("lower", crescent), -1.0)
        self.assertEqual(study.offset("centre", crescent), 0.0)
        gibbous = {"lift": -0.6, "turn": 0.8, "bulge": 0.5}
        self.assertAlmostEqual(study.offset("upper limb", gibbous), np.sqrt(0.73))
        self.assertAlmostEqual(study.offset("upper horn", gibbous), 0.8)
        self.assertEqual(study.point("upper limb", crescent), "upper horn")
        self.assertEqual(study.point("upper limb", gibbous), "upper terminator")
        self.assertEqual(study.point("lower", gibbous), "lower limb")
        self.assertEqual(study.point("lower horn", gibbous), "lower horn")
        self.assertEqual(study.point("centre", gibbous), "centre")

    def test_a_limb_stands_east_or_west_of_the_centre_by_the_edge_of_the_lit_figure(self):
        import moon_parallax as study

        seen = {"semidiameter": 0.25, "altitude": 60.0, "lift": -0.6, "turn": 0.8, "bulge": 0.0}
        self.assertAlmostEqual(study.limb_shift("western", seen), 0.5, places=4)
        self.assertAlmostEqual(study.limb_shift("eastern", seen), -0.3, places=4)

    def test_a_crossing_returns_the_instant_at_which_a_limb_stood_at_an_azimuth(self):
        import moon_parallax as study

        jd = 2300000.0 + np.arange(40) / 24
        track = study.Track(
            jd,
            np.full(40, 80.0),
            np.full(40, 10.0),
            np.full(40, 60.0),
            jd[[0, -1]],
            [200.0, 201.0],
            [-8.0, -8.4],
        )
        moment = jd[7] + 0.3 / 24
        seen = study.place(track, moment)
        wanted = seen["azimuth"] + study.limb_shift("western", seen)
        found = study.crossings(track, wanted, "western", jd[1], jd[-2])
        nearest = min(found, key=lambda instant: abs(instant - moment))
        self.assertAlmostEqual(nearest, moment, delta=1 / 86400)
        # The Moon crosses each azimuth once on each side of the meridian in a day.
        other = study.crossings(track, -wanted, "western", jd[1], jd[-2])
        self.assertTrue(other)
        mirrored = study.place(track, other[0])
        self.assertLess(mirrored["azimuth"] * seen["azimuth"], 0)
        self.assertAlmostEqual(
            mirrored["azimuth"] + study.limb_shift("western", mirrored), -wanted, places=4
        )

    def test_the_printed_clock_is_apparent_time_from_noon_or_midnight_of_either_date(self):
        import moon_parallax as study

        day = date(1586, 11, 18)
        jd = np.array(study.window(day))
        track = study.Track(
            jd,
            np.full(40, 80.0),
            np.full(40, 10.0),
            np.full(40, 60.0),
            jd,
            np.full(40, 244.3),  # The Sun's right ascension on that date.
            np.full(40, -21.0),
        )
        # Apparent time is the hour angle of the Sun, counted from midnight.
        moment = jd[20] + 0.01
        self.assertAlmostEqual(
            (study.sidereal(moment) - 244.3) % 360 / 15,
            (study.apparent_hours(track, moment) - 12) % 24,
            places=9,
        )
        late = dict(study.clock_instants(day, 13 * 3600 + 8 * 60 + 45, track))
        self.assertEqual(set(late), {"from midnight", "from noon", "from noon of the day before"})
        for basis, hours in (
            ("from midnight", 13.145833),
            ("from noon", 1.145833),
            ("from noon of the day before", 1.145833),
        ):
            self.assertAlmostEqual(study.apparent_hours(track, late[basis]), hours, places=4)
        self.assertLess(late["from noon of the day before"], late["from midnight"])
        self.assertLess(late["from midnight"], late["from noon"])
        self.assertAlmostEqual(
            late["from noon"] - late["from noon of the day before"], 1.0, delta=0.01
        )
        # Late in November the Sun runs about 12 minutes ahead of mean time.
        midnight = study.mm.julian_day_number(day) - 0.5 - study.mm.SITE_EAST_LONGITUDE / 360
        mean = midnight + (13 * 3600 + 8 * 60 + 45) / 86400
        self.assertAlmostEqual((mean - late["from midnight"]) * 1440, 12.0, delta=3.0)
        early = dict(study.clock_instants(day, 3600, track))
        self.assertEqual(
            set(early), {"from midnight", "from noon", "from midnight of the day after"}
        )
        self.assertAlmostEqual(
            early["from midnight of the day after"] - early["from midnight"], 1.0, delta=0.01
        )

    def test_the_fit_recovers_what_is_placed_in_the_rows(self):
        import moon_parallax as study

        rng = np.random.default_rng(3)
        lines = []
        for index in range(60):
            parallax = rng.uniform(35, 58)
            sign = 1.0 if index % 3 else -1.0
            slope = rng.uniform(-0.4, 0.4)
            difference = 0.4 - 0.03 * parallax + 1.2 * sign + 2.0 * slope
            lines.append(
                {
                    "status": "kept",
                    "julian_date": f"1586-11-{1 + index % 20:02d}",
                    "log_minus_de441_arcmin": f"{difference:.6f}",
                    "parallax_de441_arcmin": f"{parallax:.6f}",
                    "limb_sign": f"{sign:.0f}",
                    "altitude_per_azimuth": f"{slope:.6f}",
                }
            )
        found = study.fit(lines)
        self.assertAlmostEqual(found["altitude_zero_arcmin"][0], 0.4, places=3)
        self.assertAlmostEqual(found["parallax_ratio"][0], 1.03, places=4)
        self.assertAlmostEqual(found["limb_excess_arcmin"][0], 1.2, places=3)
        self.assertAlmostEqual(found["azimuth_zero_arcmin"][0], -2.0, places=3)


class MoonParallaxStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import moon_parallax as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in ("rows", "summary", "nights", "fit", "printed"):
                file = f"moon-parallax-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_cached_ephemeris_holds_the_hours_of_every_date(self):
        import moon_parallax as study

        cached = {row["jd_ut"] for row in records(EXAMPLES / "moon-parallax-ephemeris.csv")}
        wanted = {f"{jd:.6f}" for jd in study.wanted()}
        self.assertEqual(cached, wanted)
        days = {row["julian_date"] for row in records(EXAMPLES / "moon-parallax-altitudes.csv")}
        for day in days:
            hours = study.window(date.fromisoformat(day))
            self.assertEqual(len(hours), study.HOURS)
            self.assertLessEqual({f"{jd:.6f}" for jd in hours}, wanted, day)

    def test_the_moon_from_uraniborg_agrees_with_horizons_for_the_same_place(self):
        import moon_parallax as study

        # JPL Horizons, an observer at the study's coordinates, airless: the azimuth
        # from the south toward the west, the altitude, and the semidiameter in arcseconds.
        for day, jd, azimuth, altitude, semidiameter in (
            (date(1586, 10, 25), 2300641.785154, 35.35710, 41.71807, 959.7),
            (date(1586, 11, 18), 2300665.492493, -13.08566, 51.60787, 926.5),
            (date(1593, 8, 24), 2303137.250933, 3.49973, 8.20547, 892.1),
            (date(1595, 10, 16), 2303919.762992, 25.97831, 56.33943, 953.6),
        ):
            seen = study.place(study.track(day), jd)
            self.assertAlmostEqual(seen["azimuth"], azimuth, delta=1 / 3600, msg=day)
            self.assertAlmostEqual(seen["altitude"], altitude, delta=1 / 3600, msg=day)
            self.assertAlmostEqual(seen["semidiameter"] * 3600, semidiameter, delta=1.0, msg=day)

    def test_every_selected_row_is_accounted_for(self):
        import moon_parallax as study

        rows = records(EXAMPLES / "moon-parallax-altitudes.csv")
        lines = records(FIGURES / "moon-parallax-rows.csv")
        self.assertEqual(
            [line["altitude_id"] for line in lines], [row["altitude_id"] for row in rows]
        )
        kept = [line for line in lines if line["status"] == "kept"]
        self.assertGreater(len(kept), 50)
        for line in kept:
            self.assertLess(abs(float(line["log_minus_de441_arcmin"])), study.FLAG_ARCMIN)
            self.assertLess(abs(float(line["clock_minus_instant_minutes"])), study.CLOCK_MINUTES)
            parallax = float(line["parallax_de441_arcmin"])
            shown = float(line["parallax_log_arcmin"])
            self.assertAlmostEqual(
                shown, parallax - float(line["log_minus_de441_arcmin"]), delta=0.011
            )

    def test_summary_weighs_the_rows_of_one_date_as_one(self):
        import moon_parallax as study

        lines = [
            {"status": "kept", "julian_date": "1586-11-05", "part": "upper limb", "x": "1.0"},
            {"status": "kept", "julian_date": "1586-11-05", "part": "upper limb", "x": "3.0"},
            {"status": "kept", "julian_date": "1586-11-07", "part": "upper limb", "x": "8.0"},
        ]
        mean, spread, dates = study.by_date(lines, "x")
        self.assertAlmostEqual(mean, 5.0)
        self.assertEqual(dates, 2)
        self.assertAlmostEqual(spread, 3.0 * np.sqrt(2) / np.sqrt(2), places=6)

    def test_summary_gives_the_middle_date_and_counts_the_dates_below_de441(self):
        import moon_parallax as study

        def line(day, difference):
            return {
                "status": "kept",
                "julian_date": day,
                "point": "upper limb",
                "side": "east",
                "log_minus_de441_arcmin": f"{difference:.2f}",
                "parallax_de441_arcmin": "50.00",
                "parallax_log_arcmin": f"{50 - difference:.2f}",
                "horizontal_de441_arcmin": "57.00",
                "horizontal_log_arcmin": f"{57 * (50 - difference) / 50:.2f}",
            }

        lines = [
            line("1586-11-05", -4.0),
            line("1586-11-05", -2.0),
            line("1586-11-07", -1.0),
            line("1586-11-12", 2.0),
        ]
        every = study.summary_rows(lines)[0]
        self.assertEqual(every["set"], "every kept row")
        self.assertEqual((every["rows"], every["dates"]), (4, 3))
        self.assertEqual(every["log_minus_de441_median_arcmin"], "-1.00")
        self.assertEqual(every["dates_below_de441"], 2)
        self.assertEqual(every["log_minus_de441_mean_arcmin"], "-0.67")

    def test_a_date_observed_on_both_sides_of_the_meridian_gives_two_lines(self):
        import moon_parallax as study

        def line(side, difference, slope):
            return {
                "status": "kept",
                "julian_date": "1595-02-12",
                "side": side,
                "part": "upper limb",
                "hour_basis": "from noon",
                "jd_ut": "2303673.400000",
                "clock_minus_instant_minutes": "2.00",
                "elongation_degrees": "158.0",
                "altitude_degrees": "48.0000",
                "altitude_per_azimuth": f"{slope:.4f}",
                "log_minus_de441_arcmin": f"{difference:.2f}",
                "parallax_de441_arcmin": "40.00",
                "horizontal_de441_arcmin": "60.00",
                "horizontal_log_arcmin": f"{60 * (40 - difference) / 40:.2f}",
            }

        nights = study.night_rows(
            [line("east", -3.0, 0.3), line("west", -2.0, -0.2), line("east", -1.0, 0.3)]
        )
        self.assertEqual(
            [(night["julian_date"], night["side"], night["rows_kept"]) for night in nights],
            [("1595-02-12", "east", 2), ("1595-02-12", "west", 1)],
        )
        self.assertEqual(nights[0]["log_minus_de441_mean_arcmin"], "-2.00")
        self.assertEqual(nights[0]["altitude_per_azimuth"], "0.30")
        self.assertEqual(nights[1]["altitude_per_azimuth"], "-0.20")
        self.assertEqual(nights[0]["parallax_de441_arcmin"], "40.00")
        self.assertEqual(nights[0]["horizontal_log_arcmin"], "63.00")

    def test_printed_distances_give_the_printed_parallaxes(self):
        import moon_parallax as study

        rows = {row["place"]: row for row in study.printed_rows()}
        mean = rows["mean distance"]
        self.assertEqual(mean["distance_earth_radii"], "56.5000")
        self.assertEqual(mean["printed_parallax"], "60 51")
        self.assertAlmostEqual(float(mean["parallax_from_distance_arcmin"]), 60.85, delta=0.01)
        far = rows["farthest at new and full Moon"]
        self.assertAlmostEqual(float(far["parallax_from_distance_arcmin"]), 59.15, delta=0.01)


if __name__ == "__main__":
    unittest.main()
