"""Cache JPL Horizons positions of the Sun for the study of Tycho's zero point.

The study runs offline from zero-point-ephemeris.csv. This script rebuilds that
file from JPL Horizons (DE441): the apparent geocentric ecliptic longitude and
latitude of date of the Sun at each daytime observation of Venus and the Sun in
the fifteen investigations, and at the same hour on the date that the table of
results reports where that date differs from the text's. Only dates are sent.

    python examples/zero_point_ephemeris.py
"""

import csv

from mars_ephemeris import fetch
from zero_point import HERE, instants


def main():
    epochs = instants()
    positions = fetch([float(jd) for jd in epochs], "10")
    with (HERE / "zero-point-ephemeris.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["jd_ut", "longitude_degrees", "latitude_degrees"])
        for jd, (longitude, latitude) in zip(epochs, positions, strict=True):
            writer.writerow([jd, f"{longitude:.7f}", f"{latitude:.7f}"])
    print(f"cached {len(epochs)} positions")


if __name__ == "__main__":
    main()
