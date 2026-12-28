"""Checks for the cross-campaign diurnal parallax experiment."""

import csv
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
if not all(importlib.util.find_spec(name) for name in ("numpy", "scipy")):
    raise unittest.SkipTest("The comparison uses NumPy and SciPy")

import diurnal_mars as study


class DiurnalMars(unittest.TestCase):
    def test_zenith_distance_and_both_queried_seconds(self):
        bend = study.flamsteed_table(study.read_table())
        for altitude, seconds in [(0, 1980), (15, 180), (25, 105), (31, 80), (31.5, 78.5), (90, 0)]:
            self.assertAlmostEqual(bend(altitude), seconds)
        rows = study.read_table()
        with self.assertRaises(ValueError):
            study.flamsteed_table(rows[:-1])

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the release database")
    def test_bindings_match_the_public_table(self):
        self.assertEqual(
            study.select_table(Path(os.environ["TYCHONIDES_CATALOG"])), study.read_table()
        )

    def test_whole_sessions_and_same_star_across_midnight(self):
        def sight(hip, session, time):
            return dict(
                hip=hip,
                night="1587-03-10",
                session=session,
                clock_origin="noon",
                clock_seconds=str(time * 3600),
            )

        rows = [
            sight("1", "early", 7),
            sight("1", "early", 8),
            sight("1", "middle", 11),
            sight("1", "late", 16),
            sight("2", "early", 7),
            sight("3", "late", 17),
            sight("4", "early", 8),
            sight("4", "middle", 11),
            sight("4", "middle", 13),
            dict(sight("2", "late", 17), night="1587-03-11"),
        ]
        self.assertCountEqual(study.endpoints(rows[::-1]), [rows[0], rows[1], rows[3]])

    def test_signed_fit_and_omissions_keep_a_whole_night_together(self):
        rows = [
            dict(day="A", signal=1, remainder=2),
            dict(day="A", signal=-2, remainder=-4),
            dict(day="B", signal=3, remainder=-3),
        ]
        self.assertAlmostEqual(study.scale(rows), 1 / 14)
        self.assertEqual(study.omissions(rows), {"A": -1, "B": 2})
        with self.assertRaises(ValueError):
            study.scale([dict(signal=0, remainder=2)])

    def test_distance_hypotheses_scale_the_projected_shift(self):
        # At twice the Sun's parallax, a 10″ trial gives 20″.
        rows = [dict(day="A", evening=2, morning=1, signal=-2, remainder=-20)]
        result = study.summarize(rows)
        self.assertAlmostEqual(result["solar"], 10, places=5)
        self.assertAlmostEqual(result["rms_ten"], 0, places=5)
        self.assertAlmostEqual(result["max_ten_difference"], 2.42, places=5)
        self.assertAlmostEqual(result["rms_tycho"], 338.72145, places=4)

    def test_known_scale_survives_different_stellar_offsets(self):
        # Inject 15 arcseconds of solar parallax at every actual Tycho clock.
        for campaign in ("1582-83", "1587"):
            observations = []
            for r in study.tycho_settings(campaign):
                r.update(study.projection(r, "as directed", study.sky.tycho_table()))
                offset = r["hip"] % 100
                r["value"] = r["base"] + offset + 15 * r["shift"]
                observations.append(r)
            pairs = list(study.fp.intervals(observations))
            self.assertAlmostEqual(study.scale(pairs), 15)
            self.assertTrue(all(abs(k - 15) < 1e-7 for k in study.omissions(pairs).values()))

    def test_derby_uses_julian_midnight_and_the_historical_orb(self):
        row = study.derby()
        self.assertAlmostEqual(row["ratio"], 0.45031, places=5)
        self.assertAlmostEqual(row["solar_from_25"], 11.258, places=3)
        self.assertAlmostEqual(row["mars_at_10"], 22.207, places=3)

    def test_comparisons_reproduce_and_keep_the_same_pointings(self):
        with tempfile.TemporaryDirectory() as tmp:
            study.write_tables(Path(tmp))
            for name in ("intervals", "fits", "omissions"):
                filename = f"diurnal-mars-{name}.csv"
                with (Path(tmp) / filename).open() as handle:
                    actual = list(csv.DictReader(handle))
                with (ROOT / "docs/figures" / filename).open() as handle:
                    expected = list(csv.DictReader(handle))
                self.assertEqual(len(actual), len(expected))
                for a, b in zip(actual, expected, strict=True):
                    self.assertEqual(a.keys(), b.keys())
                    for key in a:
                        if a[key] != b[key]:
                            self.assertAlmostEqual(float(a[key]), float(b[key]), delta=1e-5)
                if name == "intervals":
                    intervals = actual
                if name == "fits":
                    paired = [
                        r
                        for r in actual
                        if r["sample"] == "paired"
                        and r["air_model"] == "Flamsteed"
                        and r["path"] == "as directed"
                    ]
                    self.assertCountEqual([r["field"] for r in paired], ["screw_arc", "diagonal"])
                    self.assertEqual([r["readings"] for r in paired], ["30", "30"])
        controls = {}
        for row in intervals:
            key = row["day"], row["star"], row["field"]
            values = row["observed"], row["evening"], row["morning"]
            self.assertEqual(controls.setdefault(key, values), values)
            self.assertAlmostEqual(
                float(row["observed"]) - float(row["motion"]) - float(row["air"]),
                float(row["remainder"]),
                delta=2e-5,
            )
        self.assertFalse(any(key[0] in ("1681-01-23", "1672-09-26") for key in controls))
        self.assertEqual(len([key for key in controls if key[0] == "1679-01-14"]), 6)
        gamma = [
            r
            for r in intervals
            if r["day"] == "1679-01-14"
            and r["morning"] == "5"
            and r["air_model"] == "Flamsteed"
            and r["path"] == "as directed"
        ]
        self.assertEqual(len(gamma), 2)
        self.assertEqual(gamma[0]["signal"], gamma[1]["signal"])
        self.assertAlmostEqual(
            abs(float(gamma[0]["remainder"]) - float(gamma[1]["remainder"])), 50.9
        )

    @unittest.skipUnless(os.environ.get("ATLAS_BROWSER") and shutil.which("chromium"), "Chromium")
    def test_plot_matches_source_and_handles_unresolved_derby(self):
        figures = ROOT / "docs/figures"
        html = (figures / "diurnal-mars.html").read_text()
        data = (figures / "diurnal-mars-intervals.csv").read_text()
        # Serve the real CSV locally without a network request under file://.
        html = html.replace(
            "<head>",
            "<head><script>window.fetch=async()=>new Response(" + repr(data) + ")</script>",
        )
        probe = """<script>
        addEventListener('load', () => setTimeout(() => {
          const select = (id, value) => {
            const e = document.getElementById(id);
            e.value = value;
            e.dispatchEvent(new Event('change'));
          };
          select('sample', 'diagonal');
          select('air', 'Flamsteed');
          select('solar', '10');
          const first = document.querySelector('#points button');
          if (!first || document.querySelectorAll('#points button').length !== 6) return;
          first.click();
          const text = document.querySelector('#detail').textContent;
          if (!text.includes('17.15') || !text.includes('514.00')) return;
          select('sample', 'Derby');
          if (document.querySelector('#points button') ||
              !document.querySelector('#detail').textContent.includes('1672')) return;
          document.body.textContent='DIURNAL-PASS';
        }, 200));
        </script>"""
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "test.html"
            page.write_text(html.replace("</body>", probe + "</body>"))
            result = subprocess.run(
                [
                    "chromium",
                    "--headless",
                    "--disable-gpu",
                    "--no-first-run",
                    "--disable-background-networking",
                    "--user-data-dir=" + tmp + "/profile",
                    "--virtual-time-budget=3000",
                    "--dump-dom",
                    page.as_uri(),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
        self.assertEqual(result.returncode, 0, result.stderr[:250])
        self.assertIn("<body>DIURNAL-PASS</body>", result.stdout)
