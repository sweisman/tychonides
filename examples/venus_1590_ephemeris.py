"""Cache DE441 for the late March Venus crossings and the December 19 Spica clock."""

from datetime import date
from pathlib import Path

from later_comets import read, write
from mars_ephemeris import fetch
from mars_model import jd_ut, wrapped
from moon_parallax import sidereal
from planetary_parallax import local_jd
from solar_venus_azimuths import SITE
from venus_reductions import seconds
from zero_point import apparent_ascension, stars

HERE = Path(__file__).resolve().parent
MARCH = HERE / "venus-1590-late-crossings.csv"
DAWN = HERE / "venus-1590-jupiter-dawn.csv"
SPICA_CLOCK = seconds("07:02:40")


def transit():
    """Find the upper transit of Spica on the labeled Julian morning at Uraniborg."""
    instant = jd_ut(date(1590, 12, 19), 7)
    for _ in range(4):
        hour_angle = wrapped(sidereal(instant) - apparent_ascension(stars()["65474"], instant))
        instant -= hour_angle / 360.985647
    return instant


def march_epochs():
    result = []
    for r in read(MARCH):
        for basis, clock in (
            ("nightly", r["corrected_clock"] or r["raw_clock"]),
            ("recap", r["recap_clock"]),
        ):
            dt = local_jd(date(1590, 3, int(r["day"])), seconds(clock) / 3600)
            result.append(dict(day=r["day"], phase=r["phase"], basis=basis, jd_ut=round(dt, 7)))
    return result


def dawn_epochs():
    result = []
    spica = transit()
    for r in read(DAWN):
        elapsed = seconds(r["clock"]) - SPICA_CLOCK
        for offset in (-120, 0, 120):
            result.append(
                dict(
                    clock=r["clock"],
                    offset_seconds=offset,
                    jd_ut=round(spica + (elapsed + offset) / 86400, 7),
                )
            )
    return result


def refresh():
    rows = march_epochs()
    epochs = sorted({r["jd_ut"] for r in rows})
    for key, site in (("geocentric_dec", None), ("topocentric_dec", SITE)):
        values = dict(
            zip(epochs, fetch(epochs, "299", "2", site=site, source="DE441"), strict=True)
        )
        for r in rows:
            r[key] = values[r["jd_ut"]][1]
    write(HERE / "venus-1590-late-ephemeris.csv", rows)

    rows = dawn_epochs()
    epochs = sorted({r["jd_ut"] for r in rows})
    for body, target in (("venus", "2"), ("jupiter", "5")):
        values = dict(
            zip(epochs, fetch(epochs, target, "4", site=SITE, source="DE441"), strict=True)
        )
        for r in rows:
            r[body + "_az"], r[body + "_alt"] = values[r["jd_ut"]]
    write(HERE / "venus-1590-dawn-ephemeris.csv", rows)


if __name__ == "__main__":
    refresh()
