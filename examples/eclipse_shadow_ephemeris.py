"""Cache JPL Horizons positions of the Moon and the Sun for the eclipse-shadow study.

The study runs offline from eclipse-shadow-ephemeris.csv. This script rebuilds
that file from JPL Horizons (DE441). For each eclipse it first finds the
opposition of the Moon and the Sun in longitude within four days of the
recorded date, from positions three hours apart. It then stores the apparent
geocentric ecliptic longitude, latitude, and distance of both bodies every
fifteen minutes for four hours on either side.

    python examples/eclipse_shadow_ephemeris.py

Only the date of an eclipse enters. No recorded time or magnitude is used.
"""

import csv
import urllib.parse
import urllib.request
from datetime import date

from eclipse_shadow import HERE, eclipses
from mars_ephemeris import API, SETTINGS, fetch, numbers
from mars_model import julian_day_number

STEP = 1 / 96  # Fifteen minutes, in days.
HALF = 16  # Steps on either side of the opposition.
FIELDS = [
    "eclipse",
    "jd_ut",
    "moon_longitude_degrees",
    "moon_latitude_degrees",
    "moon_distance_au",
    "sun_longitude_degrees",
    "sun_latitude_degrees",
    "sun_distance_au",
]


def noon(key, calendar):
    """Julian day number at noon of a recorded date."""
    day = date.fromisoformat(key)
    return julian_day_number(day) if calendar == "Julian" else day.toordinal() + 1721425


def opposition(start):
    """UT Julian date at which the Moon stands opposite the Sun in longitude, after a start."""
    epochs = [start + index / 8 for index in range(33)]
    moon = fetch(epochs, "301")
    sun = fetch(epochs, "10")
    gaps = [(lunar - solar) % 360 - 180 for (lunar, _), (solar, _) in zip(moon, sun, strict=True)]
    for index in range(len(gaps) - 1):
        if gaps[index] < 0 <= gaps[index + 1] and gaps[index + 1] - gaps[index] < 10:
            return epochs[index] - gaps[index] / (gaps[index + 1] - gaps[index]) / 8
    raise RuntimeError("No opposition within four days of the recorded date")


def positions(epochs, target):
    """Distance, longitude, and latitude that Horizons prints for a target at each Julian date."""
    query = {
        **SETTINGS,
        "COMMAND": f"'{target}'",
        "QUANTITIES": "'20,31'",
        "TLIST": "'" + " ".join(f"{jd:.6f}" for jd in epochs) + "'",
    }
    request = urllib.request.Request(
        API + "?" + urllib.parse.urlencode(query), headers={"User-Agent": "ephemeris-cache"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        text = response.read().decode("utf-8")
    if "$$SOE" not in text:
        raise RuntimeError("Horizons returned no table:\n" + text[-600:])
    table = [numbers(line) for line in text.split("$$SOE")[1].split("$$EOE")[0].splitlines()]
    table = [row for row in table if len(row) >= 5]
    found = []
    for jd in epochs:
        row = min(table, key=lambda item: abs(item[0] - jd))
        if abs(row[0] - jd) > 2e-6:
            raise RuntimeError(f"Horizons table lacks JD {jd:.6f}")
        found.append((row[-4], row[-2], row[-1]))
    return found


def main():
    rows = []
    for key, calendar in eclipses():
        centre = round(opposition(noon(key, calendar) - 1.5) / STEP) * STEP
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
    with (HERE / "eclipse-shadow-ephemeris.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"cached {len(rows)} positions")


if __name__ == "__main__":
    main()
