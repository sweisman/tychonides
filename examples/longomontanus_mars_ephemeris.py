"""Cache JPL Horizons positions of Mars for the study of Longomontanus's theory.

The study runs offline from longomontanus-mars-ephemeris.csv. This script
rebuilds that file from JPL Horizons (DE441): the apparent geocentric ecliptic
longitude and latitude of date for the Mars system barycenter, at the UT
instant assigned to each selected row of the logs, at the hour of each of his
three worked examples, and at noon every ten days from 1580 to 1601.

    python examples/longomontanus_mars_ephemeris.py

Only Julian dates are sent.
"""

import csv

from longomontanus_mars import HERE, wanted
from mars_ephemeris import fetch


def main():
    targets = wanted()
    positions = fetch([jd for _, jd in targets])
    with (HERE / "longomontanus-mars-ephemeris.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["key", "jd_ut", "longitude_degrees", "latitude_degrees"])
        for (key, jd), (longitude, latitude) in zip(targets, positions, strict=True):
            writer.writerow([key, f"{jd:.6f}", f"{longitude:.7f}", f"{latitude:.7f}"])
    print(f"cached {len(targets)} positions")


if __name__ == "__main__":
    main()
