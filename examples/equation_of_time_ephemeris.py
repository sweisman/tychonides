"""Cache JPL Horizons positions of the Moon and the Sun for the equation-of-time study.

The study runs offline from equation-of-time-ephemeris.csv. This script
rebuilds that file from JPL Horizons (DE441) in the way the eclipse-shadow
study does. For each eclipse of Tycho's list and of his logs it finds the
opposition of the Moon and the Sun in longitude within four days of the
recorded date, then
stores the apparent geocentric ecliptic longitude, latitude, and distance of
both bodies every fifteen minutes for four hours on either side.

    python examples/equation_of_time_ephemeris.py

Only the date of an eclipse enters. No recorded time is used.
"""

import csv

from eclipse_shadow_ephemeris import FIELDS, HALF, STEP, noon, opposition, positions
from equation_of_time import HERE, nights


def main():
    rows = []
    for key in nights():
        try:
            centre = round(opposition(noon(key, "Julian") - 1.5) / STEP) * STEP
        except RuntimeError as none:  # The study lists the date as one without a full Moon.
            print(key, none)
            continue
        epochs = [centre + (index - HALF) * STEP for index in range(2 * HALF + 1)]
        moon = positions(epochs, "301")
        sun = positions(epochs, "10")
        for jd, lunar, solar in zip(epochs, moon, sun, strict=True):
            rows.append(
                [
                    key,
                    f"{jd:.6f}",
                    f"{lunar[1]:.7f}",
                    f"{lunar[2]:.7f}",
                    f"{lunar[0]:.10f}",
                    f"{solar[1]:.7f}",
                    f"{solar[2]:.7f}",
                    f"{solar[0]:.9f}",
                ]
            )
    with (HERE / "equation-of-time-ephemeris.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"cached {len(rows)} positions")


if __name__ == "__main__":
    main()
