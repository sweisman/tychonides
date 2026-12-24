# The two horizons in Mästlin’s eclipse of July 7, 1590

At Tübingen, as the Sun’s center emerged, Michael Mästlin saw the partly eclipsed Moon still raised “almost two degrees.” When the Moon’s center disappeared in the west, he reported the Sun two degrees high in the east. The Moon set before greatest eclipse. The report stands in Tycho’s log as an excerpt from Mästlin’s disputation on eclipses of 1596. The excerpt places these observations under the heading of refraction and explicitly mentions mountains on both horizons. [Tycho Brahe, *Opera Omnia* XIII, pp. 246–247](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-quartus/)

| At the contact | Other body | What the observer supplied |
| --- | --- | --- |
| Sun’s center rising | Moon | Almost 2°. The shortfall is unstated. |
| Moon’s center setting | Sun | 2°. The precision and the limb or center used for this altitude are unstated. |

### What refraction can the report measure?

Take the quoted heights as clearances above the visible skyline and, for this calculation, take both heights to the centers. At either contact one body has zero clearance. The sum of the two apparent center elevations above the horizontal therefore equals the reported clearance plus the eastern and western skyline elevations. Subtract the two airless center elevations at that instant to obtain the **sum of the two refractions**.

The historical July 7 corresponds to July 17 Gregorian under a Julian reading. The modern eclipse catalog gives greatest eclipse at 04:09:55 dynamical time, a dynamical-time offset of 123 seconds from UT, and a partial phase lasting 93.9 minutes. These give approximately 03:21 UT for entry into the umbra and 04:08 UT for greatest eclipse. Both reported contacts fall between those events under this identification. [NASA catalog of lunar eclipses, entry 08642](https://eclipse.gsfc.nasa.gov/LEcat5/LE1501-1600.html)

On the five-minute grid bracketing that interval (03:20–04:10 UT), the sum of the two airless elevations runs from −0.56° to −0.31°. At moonset, the reported 2° therefore gives **2.31° to 2.56° on the grid for the combined lift less the two skyline elevations**. At sunrise the same calculation applies to the *upper endpoint* of the Moon’s reported height. Whatever shortfall Mästlin meant by “almost” reduces the result by the same amount. The grid spread describes sensitivity to the missing times.

Adding the skyline elevations would increase the required combined lift if both skylines stood above the horizontal. If the instrument measured an altitude from the horizontal, only the contacting body's skyline enters that calculation. The text gives neither skyline elevation, the two clock readings, nor which part of the opposite disk supplied each measured altitude. Each observation constrains a combination of quantities. A separate refraction for either body would require further evidence.

### Inputs and reproduction

## Reproduce the comparison

[Catalog release 1.4.7](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.7) supplies the reviewed historical inputs.

The two catalog rows preserve the wording, observing site, date, and opposite contact. The 7,200 arcseconds on the lunar row expresses the approximate upper endpoint. The analysis reads that qualification along with the angle. [Selection and calculation](../examples/maestlin_eclipse.py)

The cached grid uses JPL Horizons DE441 observer ephemerides for the Moon (301) and Sun (10), with airless azimuth and elevation (quantity 4). The assumed station is 9.05° east, 48.52° north, elevation 0.35 km, representative of Tübingen. The report gives the town only. For each body, use observer center `coord@399` and five-minute steps on July 17, 1590 Gregorian, 03:00–04:10 UT. [Cached elevations](../examples/maestlin-eclipse-ephemeris.csv) · [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)

Run `python examples/maestlin_eclipse.py downloads/tychonides.sqlite` with the catalog containing the two reviewed altitudes.
