"""Cache JPL Horizons positions of the Sun for the study of refraction in Tycho's logs.

The study runs offline from refraction-logs-ephemeris.csv. This script rebuilds
that file from JPL Horizons (DE441): the apparent right ascension and
declination of date of the Sun, seen from the center of the Earth, at each hour
of local apparent time that the three series of March 1587 span. The requests
send dates only.

    python examples/refraction_logs_ephemeris.py
"""

import csv

from mars_ephemeris import fetch
from refraction_logs import HERE, grid


def main():
    epochs = grid()
    places = fetch([float(jd) for jd in epochs], "10", quantities="2")
    with (HERE / "refraction-logs-ephemeris.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["jd_ut", "ra_degrees", "dec_degrees"])
        for jd, (ascension, declination) in zip(epochs, places, strict=True):
            writer.writerow([jd, f"{ascension:.7f}", f"{declination:.7f}"])
    print(f"cached {len(epochs)} positions")


if __name__ == "__main__":
    main()
