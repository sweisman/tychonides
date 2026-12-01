"""Cache modern places of the stars of the meridian study.

The study runs offline from meridian-stars-catalog.csv. This script rebuilds
that file from the Hipparcos new reduction (van Leeuwen 2007, VizieR catalog
I/311/hip2), by Hipparcos number: RArad, DErad, pmRA, and pmDE. The catalog
gives positions in the ICRS at epoch 1991.25. The file moves each to J2000 by
8.75 years of its proper motion, the right ascension by pmRA / cos(declination).

    python examples/meridian_stars_catalog.py

Only Hipparcos numbers are sent.
"""

import csv
import math
import urllib.parse
import urllib.request

from meridian_stars_select import HERE, MODERN

API = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"  # The VizieR mirror at the CfA.
YEARS_TO_J2000 = 8.75
MAS_PER_DEGREE = 3.6e6


def fetch(numbers, *, allow_missing=False):
    """Right ascension, declination, and proper motions of each Hipparcos number, at 1991.25."""
    query = {
        "-source": "I/311/hip2",
        "-out": "HIP,RArad,DErad,pmRA,pmDE",
        "-out.max": "unlimited",
        "HIP": ",".join(str(number) for number in numbers),
    }
    request = urllib.request.Request(
        API + "?" + urllib.parse.urlencode(query, safe="/"),
        headers={"User-Agent": "ephemeris-cache"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        text = response.read().decode("utf-8")
    found = {}
    for line in text.splitlines():
        fields = [field.strip() for field in line.split("\t")]
        if len(fields) != 5 or not fields[0].isdigit():
            continue
        found[int(fields[0])] = tuple(float(field) for field in fields[1:])
    missing = sorted(set(numbers) - set(found))
    if missing and not allow_missing:
        raise RuntimeError(f"VizieR returned no row for {missing}:\n" + text[-600:])
    return found


def main():
    places = fetch(sorted(MODERN))
    with (HERE / "meridian-stars-catalog.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "hip",
                "star",
                "ra_degrees",
                "dec_degrees",
                "pm_ra_mas_per_year",
                "pm_dec_mas_per_year",
            ]
        )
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
