"""The circle-or-ellipse table regenerates, and its pattern is the one the two paths give."""

import csv
import importlib.util
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
sys.path.insert(0, str(EXAMPLES))
ARCSEC = math.degrees(1) * 3600


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def circle(anomaly, eccentricity):
    """True anomaly from the apogee on a circle whose center lies off the Earth."""
    return math.atan2(math.sin(anomaly), eccentricity + math.cos(anomaly))


def ellipse(anomaly, eccentricity):
    """True anomaly from the apogee on an ellipse, by Kepler's equation."""
    mean = anomaly - math.pi
    eccentric = mean
    for _ in range(50):
        eccentric = mean + eccentricity * math.sin(eccentric)
    perigee = 2 * math.atan2(
        math.sqrt(1 + eccentricity) * math.sin(eccentric / 2),
        math.sqrt(1 - eccentricity) * math.cos(eccentric / 2),
    )
    return perigee + math.pi


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SunPathShapeTests(unittest.TestCase):
    def test_published_table_regenerates_from_the_published_days(self):
        import sun_path_shape

        with tempfile.TemporaryDirectory() as scratch:
            sun_path_shape.write_tables(Path(scratch))
            name = "sun-path-shape.csv"
            self.assertEqual(table(Path(scratch) / name), table(FIGURES / name))

    def test_the_lead_of_the_circle_is_the_difference_of_the_two_constructions(self):
        import sun_path_shape

        e = 0.01688
        for degrees in range(0, 360, 15):
            anomaly = math.radians(degrees)
            exact = circle(anomaly, 2 * e) - ellipse(anomaly, e)
            exact = (exact + math.pi) % (2 * math.pi) - math.pi
            lead = sun_path_shape.ahead(anomaly, e)
            self.assertAlmostEqual(lead, exact * ARCSEC, delta=0.01, msg=degrees)
            # To the second order it is three quarters of e² by the sine of twice the anomaly.
            series = 0.75 * e * e * math.sin(2 * anomaly) * ARCSEC
            self.assertAlmostEqual(lead, series, delta=4.0, msg=degrees)
        self.assertAlmostEqual(sun_path_shape.ahead(0.0, e), 0.0, places=6)

    def test_the_mean_anomaly_undoes_the_ellipse(self):
        import sun_path_shape

        for degrees in (10, 100, 190, 280, 350):
            anomaly = math.radians(degrees)
            true = ellipse(anomaly, 0.01688)
            back = sun_path_shape.mean_anomaly(true, 0.01688)
            self.assertAlmostEqual(math.sin(back - anomaly), 0.0, places=9)

    def test_the_difference_in_declination_is_the_longitude_turned_through_the_tilt(self):
        import sun_path_shape

        # At the equinox a step along the ecliptic lifts the Sun by the sine of the tilt.
        lift = sun_path_shape.lift(
            longitude=0.0, declination=0.0, apogee=45.0, e=0.01688, tilt=30.0
        )
        # Mean anomaly from an apogee at 45° is 315° at the equinox, so the circle runs behind.
        self.assertAlmostEqual(lift, -44.1 * 0.5, delta=2.0)
        # At the solstice the ecliptic runs level, and nothing is lifted.
        self.assertAlmostEqual(
            sun_path_shape.lift(
                longitude=90.0, declination=30.0, apogee=45.0, e=0.01688, tilt=30.0
            ),
            0.0,
            places=6,
        )

    def test_the_two_parts_add_up_and_one_changes_sign_across_the_solstice(self):
        import sun_path_shape

        day = dict(declination=11.4, apogee=95.9, e=0.01688, tilt=23.49)
        same, turned = sun_path_shape.parts(longitude=30.0, **day)
        mirrored_same, mirrored_turned = sun_path_shape.parts(longitude=150.0, **day)
        self.assertAlmostEqual(same + turned, sun_path_shape.lift(longitude=30.0, **day))
        self.assertAlmostEqual(same, mirrored_same)
        self.assertAlmostEqual(turned, -mirrored_turned)
        # With the apogee on the solstice nothing changes sign.
        _same, none = sun_path_shape.parts(longitude=30.0, **{**day, "apogee": 90.0})
        self.assertAlmostEqual(none, 0.0, places=6)

    def test_a_planted_circle_is_recovered_whatever_the_error_in_altitude(self):
        import sun_path_shape

        days = []
        for index in range(120):
            longitude = index * 3.0
            declination = math.degrees(
                math.asin(math.sin(math.radians(23.49)) * math.sin(math.radians(longitude)))
            )
            pattern = sun_path_shape.lift(
                longitude=longitude, declination=declination, apogee=95.9, e=0.01688, tilt=23.49
            )
            error = 20 + 1.5 * declination - 0.04 * declination**2
            days.append(
                {
                    "longitude": longitude,
                    "declination": declination,
                    "pattern": pattern,
                    "residual": error + pattern,
                    "year": 1586 + index % 10,
                }
            )
        share, _error, scatter = sun_path_shape.fit(days, degree=2)
        self.assertAlmostEqual(share, 1.0, places=6)
        self.assertAlmostEqual(scatter, 0.0, places=6)
        for day in days:
            day["residual"] -= day["pattern"]
        share, _error, _scatter = sun_path_shape.fit(days, degree=2)
        self.assertAlmostEqual(share, 0.0, places=6)


if __name__ == "__main__":
    unittest.main()
