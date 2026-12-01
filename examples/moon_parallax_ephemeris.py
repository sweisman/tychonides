"""Cache JPL Horizons positions of the Moon and the Sun for the study of the Moon's parallax.

The study runs offline from moon-parallax-ephemeris.csv. This script rebuilds
that file from JPL Horizons (DE441): the apparent geocentric right ascension
and declination of date of the Moon and of the Sun, and the distance of the
Moon, at each of forty hours that open two hours before 0h UT of every date
with a selected altitude.

    python examples/moon_parallax_ephemeris.py

Only Julian dates are sent.
"""

import csv
import urllib.parse
import urllib.request

from mars_ephemeris import API, CHUNK, SETTINGS, numbers
from moon_parallax import HERE, wanted

MOON, SUN = "301", "10"


def table(epochs, target, quantities, *, source=None):
    """The numbers Horizons prints for a target at each UT Julian date, in the order given."""
    found = []
    for start in range(0, len(epochs), CHUNK):
        part = epochs[start : start + CHUNK]
        query = {
            **SETTINGS,
            "COMMAND": f"'{target}'",
            "QUANTITIES": f"'{quantities}'",
            "TLIST": "'" + " ".join(f"{jd:.6f}" for jd in part) + "'",
        }
        request = urllib.request.Request(
            API + "?" + urllib.parse.urlencode(query), headers={"User-Agent": "ephemeris-cache"}
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            text = response.read().decode("utf-8")
        if "$$SOE" not in text:
            raise RuntimeError("Horizons returned no table:\n" + text[-600:])
        if source and not any(
            line.startswith("Target body name:") and "{source: " + source + "}" in line
            for line in text.splitlines()
        ):
            raise RuntimeError(f"Horizons did not identify {source} as its target ephemeris")
        lines = [numbers(line) for line in text.split("$$SOE")[1].split("$$EOE")[0].splitlines()]
        lines = [line for line in lines if len(line) >= 3]
        for jd in part:
            line = min(lines, key=lambda item: abs(item[0] - jd))
            if abs(line[0] - jd) > 2e-6:
                raise RuntimeError(f"Horizons table lacks JD {jd:.6f}")
            found.append(line[1:])
    return found


def main():
    epochs = wanted()
    moon = table(epochs, MOON, "2,20")
    sun = table(epochs, SUN, "2")
    with (HERE / "moon-parallax-ephemeris.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "jd_ut",
                "moon_ascension_degrees",
                "moon_declination_degrees",
                "moon_distance_au",
                "sun_ascension_degrees",
                "sun_declination_degrees",
            ]
        )
        for jd, (ascension, declination, distance, *_), (sun_ascension, sun_declination, *_) in zip(
            epochs, moon, sun, strict=True
        ):
            writer.writerow(
                [
                    f"{jd:.6f}",
                    f"{ascension:.7f}",
                    f"{declination:.7f}",
                    f"{distance:.12f}",
                    f"{sun_ascension:.7f}",
                    f"{sun_declination:.7f}",
                ]
            )
    print(f"cached {len(epochs)} hours")


if __name__ == "__main__":
    main()
