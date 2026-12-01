"""Cache modern places of the stars the new star of 1572 was measured from.

The study runs offline from new-star-catalog.csv. This script rebuilds that
file from the Hipparcos new reduction (van Leeuwen 2007, VizieR catalog
I/311/hip2), as the meridian study does: positions at epoch 1991.25 moved to
J2000 by 8.75 years of proper motion.

    python examples/new_star_catalog.py

Only Hipparcos numbers are sent.
"""

import csv
import math

from meridian_stars_catalog import MAS_PER_DEGREE, YEARS_TO_J2000, fetch
from new_star_select import HERE, STARS

FIELDS = ["hip", "star", "ra_degrees", "dec_degrees", "pm_ra_mas_per_year", "pm_dec_mas_per_year"]


def main():
    modern = {int(hip): designation for hip, designation in STARS.values()}
    places = fetch(sorted(modern))
    with (HERE / "new-star-catalog.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        for number in sorted(modern):
            ascension, declination, pm_ra, pm_dec = places[number]
            later = declination + pm_dec * YEARS_TO_J2000 / MAS_PER_DEGREE
            east = pm_ra * YEARS_TO_J2000 / MAS_PER_DEGREE / math.cos(math.radians(declination))
            writer.writerow(
                [number, modern[number], f"{ascension + east:.8f}", f"{later:.8f}", pm_ra, pm_dec]
            )
    print(f"cached {len(places)} stars")


if __name__ == "__main__":
    main()
