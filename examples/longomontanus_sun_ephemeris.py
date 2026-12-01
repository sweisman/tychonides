"""Cache JPL Horizons positions of the Sun for the study of Longomontanus's solar theory.

The study runs offline from longomontanus-sun-ephemeris.csv. This script
rebuilds that file from JPL Horizons (DE441): the apparent geocentric ecliptic
longitude and latitude of date of the Sun, and its apparent declination of
date, at apparent noon at Uraniborg on each of the 36 days of the table and at
apparent noon at Copenhagen on the day of the altitude of 1610.

    python examples/longomontanus_sun_ephemeris.py
"""

import csv

from longomontanus_sun import HERE, instants
from mars_ephemeris import fetch


def main():
    epochs = instants()
    moments = [float(jd) for jd in epochs]
    ecliptic = fetch(moments, "10")
    equatorial = fetch(moments, "10", quantities="2")
    path = HERE / "longomontanus-sun-ephemeris.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["jd_ut", "longitude_degrees", "latitude_degrees", "declination_degrees"])
        for jd, (longitude, latitude), (_ascension, declination) in zip(
            epochs, ecliptic, equatorial, strict=True
        ):
            writer.writerow([jd, f"{longitude:.7f}", f"{latitude:.7f}", f"{declination:.7f}"])
    print(f"cached {len(epochs)} positions")


if __name__ == "__main__":
    main()
