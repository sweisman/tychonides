# Tycho’s azimuth circles and observing clocks

On December 22, 1586, Tycho’s observers asked the reader to check the clock
before using their seven positions of Venus. Three measurements of Saturn’s
distance east of the meridian with the equatorial armillae give independent
clock leads of 20.79, 20.92 and 21.16 minutes against modern local apparent
solar time. The final check, from the bright star of Aries, gives 20.75
minutes if its angle is another equatorial distance east of the meridian.
The calculation uses the median of the Saturn checks. [*Opera Omnia* XI,
p. 72](sources.md)

| Venus altitude | Measured height above the airless place | Standard refraction | Azimuth recorded minus calculated, west positive |
| ---: | ---: | ---: | ---: |
| 17° 24½′ | +2.03′ | 3.13′ | +8.66′ |
| 17° 12⅓′ | +5.41′ | 3.16′ | −4.28′ |
| 16° 47′ | +2.93′ | 3.24′ | +5.35′ |
| 15° 49¼′ | +3.33′ | 3.45′ | +7.69′ |
| 15° 41¼′ | +2.33′ | 3.48′ | +8.59′ |
| 15° 37′ | +2.95′ | 3.49′ | +9.23′ |
| 15° 27¾′ | +2.40′ | 3.53′ | +11.90′ |

The reference uses the apparent, topocentric place from JPL DE441 and
standard atmospheric refraction. The measured lift also includes any
altitude zero and timing error. The log gives a revolving quadrant for
Venus and calls the Saturn readings clock checks. [Inputs](../examples/azimuth-clock-series.csv)

## Where a circle zero can be estimated

| Date and source | Independent constraint | Indicated minus calculated azimuth |
| --- | --- | --- |
| Oct. 25, 1586, Moon, XI, p. 28 | The log says the clock was set at 4h30 in the morning and fast by 5½ minutes about 10h21. A constant drift between those checks gives the lead at the five crossings. | Mean +51.4′ west, range +48.9′ to +52.8′. Assuming a zero circle error instead gives a clock lead of +0.35 minutes. |
| Mar. 12, 1587, Sun, XI, p. 134 | Nine heights on the revolving quadrant at signed azimuths from 2° east to 2° west. Fit the azimuth zero and a common altitude offset, including the change of solar declination through noon. | −4.3′ west, with a within-series standard error of 4.9′. The uncorrected parabola peaks at +2.7′ west. The fitted height offset is −0.6′, with residual RMS 0.13′. The log independently reports its clock fast by three minutes at noon. |
| Jan. 16, 1588, heart of Leo, XI, p. 271 | Six rising heights on the revolving quadrant with decreasing unsigned distance from the meridian. This sequence supplies the eastern branch. Assume standard refraction and use the declination of Regulus. | Mean +6.9′ west, range −3.0′ to +11.8′. |
| Jan. 3, 1596, Aldebaran, XIII, p. 5 | The observers explicitly took Aldebaran for comparison with the previous evening’s Moon. The star’s meridian crossing sets the clock lead at +2.33 minutes, assumed constant over the preceding 33 minutes. | Five eastern azimuths give +5.2′ west, range +0.7′ to +13.6′. The mean altitude is 1.1′ below the refracted stellar place. |

These estimates apply to the dated observations and assumptions in each row.
Continuity of an instrument’s setting between sessions would require
independent evidence. The low-altitude solar sequences of March 1587 have a
separate reconstruction at their individual altitudes. [Solar refraction in
the logs](refraction-logs.md) · [Lunar instrument comparison](moon-parallax.md#altitudes-on-the-clock-and-the-armillary-declinations)

## The clock from the Moon

For six dates the earlier study has timed crossings with an explicit east or
west limb direction. Each dated account fixes morning or evening. On November
18 the morning hours 12 and 13 are counted from the preceding noon. A
single azimuth can accompany two limb heights and counts once. The
calculation treats the circle zero as known and compares the indicated
clock with the time that the named lunar limb reached its azimuth.

| Julian date | Independent crossings | Median apparent clock lead | Range, minutes |
| --- | ---: | ---: | ---: |
| Oct. 25, 1586 | 5 | +0.35 min | +0.25 to +0.42 |
| Nov. 12, 1586 | 11 | −3.42 min | −3.83 to −2.59 |
| Nov. 18, 1586 | 10 | −5.44 min | −5.61 to −5.22 |
| Nov. 24, 1586 | 11 | −0.10 min | −0.41 to +0.39 |
| Aug. 31, 1587 | 3 | −14.65 min | −14.75 to −14.65 |
| Sept. 6, 1587 | 2 | −2.00 min | −2.21 to −1.79 |
| Jan. 2, 1596 | 6 | −2.48 min | −3.08 to −2.25 |

Ten further dates supply lunar clock checks when the source names a
meridian passage, the eastern prime vertical, a limb in the neighboring
text, or a clock reset. On the evening of February 13, 1595, sixteen
checks give a median lead of +5.66 minutes before the reset and fourteen
give −1.06 minutes afterward. [Lunar clock checks and conditional parallaxes](moon-parallax.md#ten-more-dated-sessions)

The catalog survey located 1,360 dated exact azimuth candidates through 1596
after excluding Mars, Mercury, Jupiter, Saturn and comets. A clock, a sense
of increasing azimuth and an instrument identity need separate evidence.
These data give dated solutions for the series above. Annual zeros for all
circles and nightly corrections across the full observing run remain open.

## The Sun and Venus at a recorded azimuth

On March 21, 1590, the observers proposed comparing Venus at the meridian
with Venus near the 90th degree of azimuth. They describe the planet at that
altitude as free of refraction. The last two paired readings on the page give
azimuths of 91° and 92° and altitudes of 27°55¾′ and 27°13′. Read westward
from south, consistently with the recorded afternoon, those heights exceed
the airless topocentric center of Venus by **+1.56′ and −0.27′**. Tycho’s
fixed-star table gives zero at both heights. Bennett’s formula for standard
air gives +1.87′ and +1.93′. The table continues an earlier Venus azimuth
column, and the circle zero has no independent determination here.
[*Opera Omnia* XII, p. 60](sources.md)

Across the logs, 376 solar pairs on 34 days and 549 Venus pairs on 79 days
give both coordinates on the same printed line. The days run from April 30,
1584, through October 28, 1595, with some dates in both series. Of the
1,007 candidates reviewed, 64 lack an exact altitude of the same body on
that line, and internal headings identify another observable for 18. The
input records each decision, the altitude and azimuth instruments where
named, and the observed part of the disk where specified. The three solar
pairs of December 16, 1586, explicitly refer to the center. The other solar
pairs lack that identification in this selection. An upper- or lower-limb
reading differs from a center reading by approximately one solar radius,
about 16′. [Reviewed inputs](../examples/solar-venus-azimuths.csv)

For each admissible bearing the calculation finds when the body reaches it
at Uraniborg and subtracts the airless altitude of its center from the
recorded height. The table uses a single crossing with a known origin and
direction, consistent with the stated part of the day when available.
Each number is the median of the individual rows in its altitude band.
The historical column gives Tycho’s solar table for the Sun and his
fixed-star table as a comparison for Venus. The solar entries include the
parallax he added when inferring refraction from the apparent lift. The
airless reference in the measured-difference column already places the observer
at Uraniborg. The last column assumes 1010 hPa and 10 °C. [Historical refraction tables](refraction-tables.md) · [Solstice derivation](refraction-solstice.md)

| Body | Recorded altitude | Pairs | Recorded height minus airless center | Tycho’s table | Standard air |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sun | 0° to <2° | 11 | +36.36′ | 26.00′ | 24.33′ |
| Sun | 2° to <5° | 35 | +17.66′ | 16.21′ | 12.85′ |
| Sun | 5° to <10° | 39 | +9.96′ | 12.68′ | 7.41′ |
| Sun | 10° to <20° | 18 | +8.33′ | 9.62′ | 5.04′ |
| Sun | ≥20° | 28 | +1.32′ | 0.65′ | 1.44′ |
| Venus | 5° to <10° | 15 | +5.99′ | 6.75′ | 6.62′ |
| Venus | 10° to <20° | 22 | +4.42′ | 2.31′ | 3.33′ |
| Venus | ≥20° | 31 | +0.74′ | 0.00′ | 2.32′ |

These are conditional altitude differences. Circle zero, leveling, the
sighted point and the atmosphere all enter. The solution retains east and
west readings wherever the side is unknown and states the assumption of a
southern zero wherever the origin is unknown. On June 12–13, 1589, the
headings specify a count from the eastern point toward the meridian.
Taking that label literally puts 25 of 26 crossings outside the named
morning. Those readings are available individually. [All 1,397 crossings](figures/solar-venus-azimuth-crossings.csv)

The same lines preserve a clock for 266 solar and 538 Venus pairs, including
28 pairs with two clock readings. The output compares their indicated times
with local apparent solar time at each crossing. It keeps both noon and
midnight origins where the daypart leaves them open. On August 20, 1592,
two printed clock corrections accompany three solar pairs. The calculation
keeps each correction beside the original. The ephemeris interpolates
apparent right ascension and declination between four-hourly topocentric
DE441 positions. On December 22, 1586, the resulting Venus places differ
by at most 0.09″ from five independent hourly samples. [Ephemeris](../examples/solar-venus-azimuth-ephemeris.csv) · [Calculation](../examples/solar_venus_azimuths.py)

Run `python examples/observing_circles.py --catalog downloads/tychonides.sqlite` for the offline calculations and source-input checks.
The optional `--ephemeris` and `--january-ephemeris` refresh the Venus and
Saturn positions and the January Moon and Sun positions, respectively.
[Calculation](../examples/observing_circles.py) · [January readings](../examples/azimuth-january-1596.csv) · [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
