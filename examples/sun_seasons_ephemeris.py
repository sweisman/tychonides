"""Cache JPL Horizons positions of the Sun for the study of its seasons in the logs.

The study runs offline from sun-seasons-ephemeris.csv. This script rebuilds
that file from JPL Horizons (DE441): the apparent geocentric ecliptic longitude
and latitude of date of the Sun, and its apparent declination of date. The
instants are apparent noon at Uraniborg on every day that has a selected
reading, and five days about each arrival of the Sun at the four places in
each year from 1586 to 1595.

    python examples/sun_seasons_ephemeris.py
"""

import csv

from mars_ephemeris import fetch
from sun_seasons import HERE, instants


def main():
    epochs = instants()
    moments = [float(jd) for jd in epochs]
    ecliptic = fetch(moments, "10")
    equatorial = fetch(moments, "10", quantities="2")
    with (HERE / "sun-seasons-ephemeris.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["jd_ut", "longitude_degrees", "latitude_degrees", "declination_degrees"])
        for jd, (longitude, latitude), (_ascension, declination) in zip(
            epochs, ecliptic, equatorial, strict=True
        ):
            writer.writerow([jd, f"{longitude:.7f}", f"{latitude:.7f}", f"{declination:.7f}"])
    print(f"cached {len(epochs)} positions")


if __name__ == "__main__":
    main()
