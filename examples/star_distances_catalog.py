"""Cache modern places of the stars of the star-distance study.

The study runs offline from star-distances-catalog.csv. This script rebuilds
that file from the Hipparcos new reduction (van Leeuwen 2007, VizieR catalog
I/311/hip2), as the meridian study does: positions at epoch 1991.25 moved to
J2000 by 8.75 years of proper motion.

    python examples/star_distances_catalog.py

Only Hipparcos numbers are sent.
"""

import csv
import math

from meridian_stars_catalog import MAS_PER_DEGREE, YEARS_TO_J2000, fetch
from star_distances_select import HERE, MODERN

FIELDS = ["hip", "star", "ra_degrees", "dec_degrees", "pm_ra_mas_per_year", "pm_dec_mas_per_year"]


def main():
    places = fetch(sorted(MODERN))
    with (HERE / "star-distances-catalog.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        for number in sorted(MODERN):
            ascension, declination, pm_ra, pm_dec = places[number]
            later = declination + pm_dec * YEARS_TO_J2000 / MAS_PER_DEGREE
            east = pm_ra * YEARS_TO_J2000 / MAS_PER_DEGREE / math.cos(math.radians(declination))
            writer.writerow(
                [number, MODERN[number], f"{ascension + east:.8f}", f"{later:.8f}", pm_ra, pm_dec]
            )
    print(f"cached {len(places)} stars")


if __name__ == "__main__":
    main()
