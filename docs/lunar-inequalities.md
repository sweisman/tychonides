# The Moon’s variation in Tycho’s calculations and observations

Tycho wrote that an additional inequality in the Moon’s longitude reaches its
greatest size halfway between a quarter Moon and a new or full Moon. He gave
the term a maximum of 40′ 30″. In his worked observation of August 18, 1587,
the term amounts to 29′ 36″, and his final longitude stands 39″ above the
longitude printed in the log. His table of ten later dates shows how the
differences between the observed longitudes and two ephemerides changed as
the Moon passed through different angles from the Sun.

## The calculation of August 18, 1587

In the *Progymnasmata*, Tycho multiplies 40′ 30″ by the sine of twice the
Moon’s angular distance from the Sun in longitude. He uses the lunar
longitude after the first equation and the Sun’s true longitude. For the
doubled angle he prints seven signs plus 16° 58′ 12″, or 226° 58′ 12″.
The multiplication gives −29′ 36.32″. His subtraction of 29′ 36″ agrees
to the printed second. [Tycho’s *Progymnasmata*, “On the Computation of the True Longitude of the Moon from These Tables”](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

| Step in the printed calculation | Longitude within Gemini |
| --- | ---: |
| After the first equation | 27° 34′ 18″ |
| Subtract 41′ 22″ for eccentricity | 26° 52′ 56″ |
| Subtract 29′ 36″ for variation | 26° 23′ 20″ |
| Subtract the printed 1′ 09″ to refer the place to the ecliptic | 26° 22′ 11″ |
| Final ecliptic longitude as printed | 26° 22′ 09″ |
| From observation in the log | 26° 21′ 30″ |

The final subtraction gives a longitude 2″ east of the printed result and
41″ east of the longitude in the log. Both accounts describe the August 18
investigation. The log gives the observing hour as 7¼ in the morning and
lists a reduced time for the ephemerides. In the book the tabular example
gives 17h 25m after noon and its geometric reprise gives 7h 25m. The 39″
difference compares the printed longitudes, with the book’s clock wording
unresolved. An independent estimate of the 40′ 30″ maximum would
require observations across the lunar cycle and separate estimates of the
other terms. [*Opera Omnia* XI, p. 162, August 18](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/)

## Ten timed places in December 1594

Tycho collected the Moon’s longitude from observation beside the ephemerides
of Magini and Cyprian Leovitius. He asked how their differences changed over
the course of the series. He explicitly left out the equation of time and
the adjustment for the ephemerides’ meridians in this comparison. The table
below uses all ten rows with both predictions, taking the observed longitude
from the column headed “With respect to the ecliptic.” The additional row
for December 9 has an observation alone. [*Opera Omnia* XII, p. 330](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-tertius/)

| December day, Julian | Moon east of Sun | Variation at that angle | Magini less observation | Leovitius less observation | Observation less DE441 at Hven |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 98.2° | −11.5′ | +16.3′ | +42.3′ | −3.0′ |
| 11 | 109.8° | −25.8′ | +35.3′ | +74.3′ | −4.5′ |
| 14 | 146.2° | −37.4′ | +43.7′ | +56.7′ | −1.6′ |
| 15 | 159.3° | −26.8′ | +28.2′ | +39.2′ | −2.8′ |
| 20 | 215.5° | +38.3′ | −60.5′ | −64.5′ | +2.0′ |
| 21 | 230.3° | +39.8′ | −63.5′ | −44.5′ | +7.2′ |
| 22 | 244.0° | +31.9′ | −53.8′ | −14.8′ | −0.5′ |
| 23 | 257.9° | +16.6′ | −36.8′ | −0.8′ | +1.6′ |
| 26 | 297.5° | −33.2′ | +34.7′ | +10.7′ | −4.4′ |
| 27 | 310.1° | −39.9′ | +57.0′ | +20.0′ | −18.2′ |

On December 10–15 both ephemerides place the Moon farther east than the
observations do. On December 20–23 they place it farther west, and on
December 26–27 farther east again. The sign of Tycho’s variation term is
opposite to the printed ephemeris difference in all ten rows. The median
absolute differences are 40.3′ for Magini and 40.7′ for Leovitius. The
modern topocentric places differ from the observations by 2.9′ in median
absolute value. December 27 has the largest such difference. The collection
prints 25° 26′ Scorpio, while the detailed reduction at the same hour on
that page gives 25° 36′. The table retains the collection’s value.

### What the comparison measures

The second column uses the geocentric DE441 ecliptic longitudes of the Moon
and Sun, measured eastward from the Sun through 360°. The third column
evaluates Tycho’s variation alone at that modern angle. Using his
intermediate historical longitude instead would change its argument. Other
lunar inequalities, the ephemeris time conventions, and the observational
reductions also enter the printed differences. The ten rows span 98° to
310° in one lunation, leaving conjunction and much of the waxing Moon
unsampled. They constrain the sign changes over this interval without
determining a separate amplitude for variation.

For the modern comparison the clocks are taken as local apparent solar time.
The detailed observations call December 10, 11, 14 and 15 evening sessions.
The summary marks December 20 as morning and repeats that convention down
the column. The calculation converts those clocks to UT using Hven’s
longitude and the equation of time. It requests apparent, airless ecliptic
longitudes of date at Hven (55° 54′ 28.3″ N, 12.6967° E, zero elevation).
The catalog keeps the readings’ printed precision. Unknown clock errors,
refraction and how the log reduced each place limit an absolute comparison.
Moving a clock 15 minutes later changes the modern topocentric longitude by
6.0′ to 7.7′ over these ten rows. The script also gives the comparison from
the center of the Earth. [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)

## Inputs and reproduction

[Catalog release 1.4.7](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.7) supplies the reviewed historical inputs.

Among the [printed predictions selected from the logs](printed-predictions.md),
the timing review associated a clock with 70 of the 107 named lunar predictions
and 66 of the 85 reductions on their dates. Six further coordinates in the
reviewed passages also have clock associations. A reduced hour for an
ephemeris can count from noon on the preceding day or refer to another
meridian. For the December comparison the common hour is explicit in each
row. Other passages give relative hours, leave the hour of a calculation
open, or have readings whose existing source location does not support the
proposed link. The [comparison of all 107 lunar predictions](lunar-predictions.md) follows these passages through their observing and calculation hours.

The [worked example](../examples/lunar-inequalities-worked.csv) gives the
eight catalog readings from the *Progymnasmata* and the log that reproduce
the August calculation. The [timed positions](../examples/lunar-inequalities-places.csv) give the
catalog identifiers of each clock, reduction and prediction, with exact
longitudes in degrees. The [DE441 cache](../examples/lunar-inequalities-ephemeris.csv)
gives the three apparent longitudes at each UT Julian date and the Moon’s
topocentric longitude 15 minutes later. Run the
[analysis](../examples/lunar_inequalities.py) offline to reproduce the tables.
Its `--select PATH` option reads the reviewed time associations from the
SQLite catalog, and `--ephemeris` retrieves the corresponding positions from
Horizons.
