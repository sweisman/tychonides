# The stars on the meridian in Tycho’s logs

**In plain terms.** Every star crosses the north–south line of the sky, the
meridian, once a day at its greatest height. That height depends on two things
only: where the star is on the sky and how far north the observer stands. No
clock is needed. Tycho’s observers read these heights night after night, and
he used them to place the stars and to fix the latitude of his island. This
study sets each reading beside the height at which a modern star catalog puts
the same star on the same night. It then asks whether the differences are the
ones that Tycho’s noon heights of the Sun show, and what they do to his
latitude and to his place for Spica. The
[plain-language guide](plain-language.md) explains the terms.

The [annual aberration study](stellar-aberration.md) follows the same stars on
the same instruments across seasons and tests how a change in the instrument
zero affects the inferred shift.

The study starts from the altitudes of fixed stars in the logs, volumes X to
XIII of the *Opera Omnia*. Of 1,509 exact altitudes under fixed-star subjects,
428 stand under a heading that puts the star on the meridian. The Hven sample
contains 178 readings of 25 stars named in full on 68 dates through 1596. All are in volumes
[XI](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/)
and
[XII](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-tertius/).
Modern places come from the Hipparcos catalog. Tycho’s own statement of the
meridian altitude of Spica, of its declination, and of the altitude of the
pole is in the
[*Progymnasmata*, p. 218](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/).

![Meridian altitudes of stars in Tycho’s logs beside their modern values, with the Sun’s noon altitudes](figures/meridian-stars.png)

In the left panel each circle is one star on one night: the mean of its
readings less the altitude that its modern place gives at Uraniborg through
modern refraction. Squares are crossings north of the zenith or below the
pole. The line with diamonds is the same difference for the Sun at noon, from
the study of the [Sun’s year](sun-year.md). In the right panel the two are set
side by side by year.

## Main results

- **The stars stand 17″ below their modern altitudes.** Over 178 altitudes of
  25 stars, with a star on a night counted once, the 95 values have a mean of
  −17″ ± 3″ and a median of −16″. They scatter by 32″, and 61 of the 95 stand
  within 30″ of the modern altitude. The readings of one star on one night
  scatter by 27″ among themselves.
- **The difference changes with altitude, and the Sun shows the same change.**
  Between 25° and 45° the stars stand 31″ ± 6″ low and the Sun at noon 35″ ± 2″
  low. Between 45° and 60° the stars stand 11″ ± 4″ low and the Sun 7″ ± 2″.
  Above 60°, where the Sun never stands at Uraniborg, the stars stand 0″ ± 5″
  from their modern altitudes.
- **The stars do not share the Sun’s shifts from year to year.** The Sun’s
  noon altitudes stand 14″ low in 1587, 39″ low in 1588, and 7″ low in 1589.
  The stars stand 11″, 14″, and 19″ low in those years. Stars seen in both
  1587 and 1588 move by +1″ ± 5″ where the Sun moves by −24″ ± 5″.
- **Tycho’s altitude of Spica is the one in his log.** He prints 25° 8′ 55″,
  found “around the beginning of the year 1586” with three or four
  instruments. The six readings of January 15 and 24, 1586 in the log, by four
  named instruments, average 25° 8′ 50″. The modern altitude on those nights
  is 25° 9′ 13″.
- **His declination of Spica differs from the modern one by the refraction.**
  He prints 8° 56′ 20″ south, and the modern place gives 8° 58′ 25″ south. The
  difference of 2′ 5″ has three parts: 2′ 6″ of refraction, which his table
  for the stars does not hold at that altitude, less 18″ in the altitude, plus
  17″ in the altitude of the pole.
- **With modern star places, the stars south of the zenith give his
  latitude.** They put the pole at 55° 54′ 45″ ± 3″. Tycho gives 55° 54′ 45″
  from the stars about the pole, and the modern latitude of Uraniborg is
  55° 54′ 28″. The pole star’s two crossings of 1589 give 55° 54′ 12″ read as
  his table reads them and 55° 53′ 31″ through modern refraction.

## What the logs record

A meridian altitude in the logs is a line of a small table: the star, often
the instrument, and the reading. The entries for Spica of January 15 and 24,
1586 are an example (XI, p. 97).

| Date | Instrument | Meridian altitude of Spica |
| --- | --- | --- |
| January 15, 1586 | revolving quadrant | 25° 8¾′ |
| | sextant | 25° 9¼′ |
| January 24, 1586 | old sextant | 25° 9′ |
| | new sextant | 25° 8⅚′ |
| | Tychonic quadrant | 25° 8⅔′ |
| | the same, with the other pinnule | 25° 8½′ |

The same tables give the declination of Spica by the armillae: 8° 55¾′ and
8° 56′ on January 15, and 8° 56½′ on January 24.

The readings are as the instruments gave them. Nothing has been taken off for
refraction, so the modern altitude beside each one includes the refraction of
the air.

Each star is known by the name the log gives it. The names are those of the
old catalogs: the heart of the Lion is Regulus, the eye of the Bull is
Aldebaran, the lower head of the Twins is Pollux, and the Vulture is Altair.
The [selection script](../examples/meridian_stars_select.py) lists the 25 stars
with their Hipparcos numbers. A star is never chosen by the size of its
reading.

The nine stars with three or more nights south of the zenith, in order of
altitude:

| Star | Name in the logs | Nights | Readings | Altitude | Log less modern |
| --- | --- | ---: | ---: | ---: | ---: |
| Antares | heart of Scorpio | 3 | 4 | 8.8° | 0″ ± 34″ |
| Spica | Spica | 19 | 53 | 25.1° | −28″ ± 4″ |
| Bellatrix | left shoulder of Orion | 3 | 7 | 40.0° | −23″ ± 7″ |
| Regulus | heart of Leo | 11 | 24 | 48.0° | −8″ ± 6″ |
| Aldebaran | eye of Taurus, Aldebaran | 16 | 28 | 49.7° | −24″ ± 6″ |
| Arcturus | Arcturus | 6 | 10 | 55.5° | −4″ ± 8″ |
| Alpheratz | head of Andromeda | 3 | 4 | 60.9° | +11″ ± 18″ |
| Pollux | lower head of Gemini | 6 | 11 | 63.0° | −3″ ± 5″ |
| Capella | Capella | 4 | 6 | 79.6° | +18″ ± 17″ |

Each value is the mean of the star’s nights with its standard error.

The [table of stars](figures/meridian-stars-stars.csv) gives all 25.

Readings were left out for these reasons:

| Reason | Readings |
| --- | ---: |
| The heading gives a shortened name, such as “the bright” or “the second” | 200 |
| The star is not on the list | 23 |
| Values used as inputs in the refraction calculation | 9 |
| No single complete date | 8 |
| Dated after 1596 | 5 |
| The heading times one star by another | 4 |
| The log quotes Copernicus’s 1525 observation at Frombork | 1 |

Sirius, Procyon, and Castor are not on the list. Each moves in an orbit about
a companion, so a present-day proper motion does not carry its place back
four centuries. The other stars left off have names that fit more than one
star, such as the feet of Erichthonius and the bend of Cassiopeia.

## How the modern altitude is found

1. The place of each star is its Hipparcos place, carried back to the night by
   its proper motion and turned to the equator of that date by precession,
   nutation, and annual aberration.
2. The star crosses the meridian south of the zenith when its declination is
   less than the latitude, and north of it otherwise. A heading that says
   “minimum” is the crossing below the pole.
3. The modern altitude is that of the crossing at the modern latitude of
   Uraniborg, 55° 54′ 28″, raised by Bennett’s refraction for air at 10 °C and
   1,010 hPa.
4. Each selected Hven altitude enters the comparison. The readings of a star
   on one night count as one value, their mean.

The first run showed rows far from the modern altitude, and three rules were
added to the selection after it. Each reads a heading and none reads a value.
A heading that says “about the meridian” is not on it (four readings of
Antares, XII, p. 214). A heading that gives one star’s altitude in the east or
west beside the meridian altitude of another belongs to the second star (four
readings, XI, pp. 219–224). A heading that names another star of the same
figure, the northern eye of Taurus or the lowest of three in the Vulture, is
not the catalog’s star (two readings).

The instrument columns identify seven entries formerly typed as altitudes
as declinations. They comprise two of Spica (XI, p. 97), three of the left
shoulder of Aquarius (p. 99), and two of Capella (p. 301). A separate row
records a meridian altitude of Spica of 27° 0′ and explicitly credits it to
Copernicus at Frombork in 1525. The log reduces it with a pole height of
54° 22¼′. November 8,
1586, dates the log entry quoting this observation (XI, p. 125). The
quotation supplies only the year for the observation itself.

The 178-reading calculation assumes upper culmination where the heading
leaves it open. For nine readings of four circumpolar stars, both crossings
are geometrically visible and the review found no direction in the source.
Using only the 169 readings with a stated or unique visible crossing gives
88 star-nights, with mean observed minus modern altitude −19″ ± 3″ and
median −18″. [Sensitivity to the crossing](figures/meridian-stars-summary.csv)

## The stars and the Sun

The study of the [Sun’s year](sun-year.md) sets Tycho’s noon altitudes of the
Sun beside the JPL DE441 ephemeris in the same way. The two samples can be
compared at the same altitude.

| Altitude | Star nights | Stars | Stars, log less modern | Days of the Sun | Sun, log less DE441 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Below 25° | 3 | 1 | −28″ ± 14″ | 200 | −33″ ± 4″ |
| 25° to 45° | 30 | 8 | −31″ ± 6″ | 208 | −35″ ± 2″ |
| 45° to 60° | 41 | 7 | −11″ ± 4″ | 266 | −7″ ± 2″ |
| Above 60° | 16 | 6 | 0″ ± 5″ | 0 | |

Each value is a median with its standard error. The stars are those south of
the zenith.

Two things bound what the common pattern can be. A different latitude would
move every altitude south of the zenith by the same amount, at 30° as at 70°.
Colder or denser air would raise the modern altitudes: at −10 °C and 1,030 hPa
refraction is a tenth larger, which is 12″ at 25° and 2″ at 70°, and the
differences in the table would grow by those amounts.

By year the two samples part.

| Year | Star nights | Stars, log less modern | Days of the Sun | Sun, log less DE441 |
| --- | ---: | ---: | ---: | ---: |
| 1586 | 25 | −11″ ± 14″ | 91 | −29″ ± 5″ |
| 1587 | 20 | −11″ ± 6″ | 90 | −14″ ± 4″ |
| 1588 | 12 | −14″ ± 4″ | 84 | −39″ ± 3″ |
| 1589 | 22 | −19″ ± 3″ | 90 | −7″ ± 4″ |
| 1590 | 5 | −28″ ± 17″ | 105 | −30″ ± 4″ |
| 1591 | 4 | −26″ ± 23″ | 64 | −6″ ± 5″ |

The stars of one year are not the stars of the next, so the change is also
taken star by star, over the stars seen in both years.

| Years | Stars in both | Change of the stars | Change of the Sun |
| --- | ---: | ---: | ---: |
| 1586 to 1587 | 7 | −8″ ± 13″ | +14″ ± 7″ |
| 1587 to 1588 | 4 | +1″ ± 5″ | −24″ ± 5″ |
| 1588 to 1589 | 5 | +11″ ± 12″ | +32″ ± 5″ |
| 1589 to 1590 | 3 | −10″ ± 16″ | −23″ ± 5″ |
| 1590 to 1591 | 2 | +37″ ± 59″ | +24″ ± 6″ |

In the three pairs of years with four or more stars, the change of the stars
differs from the change of the Sun by 22″ ± 14″, 25″ ± 7″, and 21″ ± 13″, and
each time it is the stars that stay nearer to no change.

The Sun’s study finds its largest shift on one instrument: the revolving
quadrant reads the Sun 43″ below DE441 in 1590 and 1″ below it in 1591. The
star readings that name the revolving quadrant stand 28″ ± 7″ low in 1590, on
three nights, and 37″ ± 6″ low in 1591, on four. Those by the steel instrument
stand 36″ ± 9″ low in 1589, 35″ ± 23″ in 1590, and 34″ ± 17″ in 1591. Most of
these are readings of Spica, with Aldebaran, Antares, Deneb, and the pole
star.

## Tycho’s Spica

Tycho fixes the place of Spica from its meridian altitude and the altitude of
the pole (*Progymnasmata*, p. 218). He writes that the altitude was found
“around the beginning of the year 1586” with “three or four large and
skillfully made instruments”, and that the pole’s altitude was “deduced from
the circumpolar stars (and especially from the Pole star itself, very
carefully observed here many times)”.

| Quantity | Tycho | The log, January 1586 | Modern | Tycho less modern |
| --- | ---: | ---: | ---: | ---: |
| Meridian altitude of Spica | 25° 8′ 55″ | 25° 8′ 50″ | 25° 9′ 13″ | −18″ |
| Altitude of the pole | 55° 54′ 45″ | | 55° 54′ 28″ | +17″ |
| Refraction taken off | 0″ | | 2′ 6″ | −2′ 6″ |
| Declination of Spica | 8° 56′ 20″ S | | 8° 58′ 25″ S | 2′ 5″ north |

The log’s value is the mean of the six readings in the table above. A
declination is the altitude, less the refraction, less the height of the
equator, which is 90° less the altitude of the pole. Tycho’s table of
refraction for the fixed stars
([*Progymnasmata*, p. 280](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/))
ends at 20°, so at 25° he takes nothing off. The three differences together
make the 2′ 5″ between the two declinations.

The 18″ of the altitude and the 17″ of the pole are close to equal and enter
with opposite signs. The same holds for the sample as a whole, as the next
section shows.

## The latitude

Each reading gives a latitude, when the modern declination of the star and a
table of refraction are taken as known.

| Readings | Nights | With modern refraction | Read as Tycho’s table reads them |
| --- | ---: | ---: | ---: |
| Stars south of the zenith | 90 | 55° 54′ 45″ ± 3″ | |
| Pole star, greatest altitude, September 23, 1586, by the quadrant | 1 | 55° 54′ 23″ | 55° 54′ 59″ |
| Pole star, least altitude, March 28, 1589, by the steel instrument | 1 | 55° 53′ 29″ | 55° 54′ 14″ |
| Pole star, greatest altitude, December 13, 1589, by the steel instrument | 1 | 55° 53′ 34″ | 55° 54′ 10″ |
| Pole star, both crossings of 1589 | 2 | 55° 53′ 31″ | 55° 54′ 12″ |

Tycho’s table has no refraction above 20°, so the last column takes the
altitudes of the pole star as they stand. The two crossings of a star above
and below the pole give the latitude without its declination: only the change
of its distance from the pole between the two dates is taken from the modern
place. Tycho’s 55° 54′ 45″ lies between the two values of that column, 14″
below the reading by the quadrant and 33″ above the pair by the steel
instrument. The modern latitude is 55° 54′ 28″. Tycho describes the difference
between pole heights from stars and solstice observations as his reason for
commissioning the ten-foot armillary. [Tycho’s account and the surviving solar readings](refraction-solstice.md)

A reading south of the zenith that stands 17″ low puts the pole 17″ high. That
is the whole of the first line: the stars south of the zenith give
55° 54′ 45″ because they stand 17″ below their modern altitudes.

## Refraction below 20°

Seven readings stand below 20°, where Tycho’s table for the stars has a
refraction. The refraction that a reading shows is the reading less the
altitude of the modern place without air.

| Date | Star | Instrument | Altitude | Shown | Tycho’s table | Bennett, 10 °C | Bennett, −10 °C |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| February 18, 1591 | Vega, below the pole | | 4° 32½′ | 11′ 0″ | 10′ 28″ | 10′ 40″ | 11′ 42″ |
| March 31, 1589 | Antares | revolving quadrant | 8° 45′ | 5′ 25″ | 6′ 11″ | 6′ 6″ | 6′ 42″ |
| February 6, 1590 | Antares | steel instrument | 8° 45′ 5″ | 5′ 35″ | 6′ 11″ | 6′ 6″ | 6′ 42″ |
| February 6, 1590 | Antares | revolving quadrant | 8° 45′ 10″ | 5′ 40″ | 6′ 11″ | 6′ 6″ | 6′ 42″ |
| February 19, 1591 | Antares | | 8° 46½′ | 7′ 13″ | 6′ 10″ | 6′ 6″ | 6′ 41″ |
| February 18, 1591 | Deneb, below the pole | steel instrument | 9° 50⅔′ | 4′ 55″ | 5′ 35″ | 5′ 28″ | 6′ 0″ |
| February 18, 1591 | Deneb, below the pole | revolving quadrant | 9° 50⅚′ | 5′ 5″ | 5′ 35″ | 5′ 28″ | 6′ 0″ |

Tycho’s table stands within 13″ of Bennett’s at 10 °C on all seven lines. Five
of the seven readings show 23″ to 41″ less refraction than Bennett’s at 10 °C,
which is about the amount by which the stars between 25° and 45° stand low.

## The instrument columns and the armillae

The log frequently gives the star in the first column, the instrument in the
second, and the angle in the third. The second column can also change the
quantity being measured. In XI, p. 97, two meridian altitudes of Spica are
followed by a declination with the armillae and a second declination taken
with the other sight. Carrying the original heading through both lines
would turn the declinations into altitudes.

The extension reviews 409 candidate readings from the earlier catalog,
including the 200 under shortened names and 23 under other names left out
of the original selection.
It follows explicit declination labels to adjacent rows as well. Of 432
distinct quantities in the resulting table, 271 Hven meridian altitudes have
an identified star, suitable motion and a usable culmination. Of these 102
come from the earlier exclusions. A star that never comes above the horizon
at lower culmination has only one visible meridian crossing. A circumpolar
star can cross twice, so an unqualified “meridian altitude” remains open
when the text leaves the crossing unspecified. [Reviewed quantities and instrument assignments](../examples/meridian-stars-reviewed.csv)

| Instrument | Altitudes compared | Median observed less modern, after refraction |
| --- | ---: | ---: |
| Revolving quadrant | 70 | −0.43′ |
| Steel quadrant | 54 | −0.21′ |
| Mural quadrant | 15 | −0.14′ |
| Sextant | 14 | −0.47′ |
| Tychonic quadrant | 12 | −0.55′ |
| New sextant | 11 | −0.15′ |

These are medians by reading, including repetitions. The median for all
271 altitudes is −0.25′. By year the medians are −0.11′ (47 readings, 1586),
−0.21′ (64, 1587), −0.15′ (36, 1588) and −0.30′ (103, 1589). No year
after 1589 contributes more than ten. Instrument names are retained when
supplied by a heading or the corresponding instrument cell.

Thirty declinations can be compared as angular distances from the equator,
including 22 explicitly attributed to armillae. The latter have a median
observed minus modern difference of +0.29′. On 12 dates the same star has
both an armillary reading and a usable altitude. Taking the median of each
method for each star and date, the armillae give an absolute declination
0.34′ greater in the median. This uses the same site latitude and standard
air as the altitude comparison. The log does not supply atmospheric
conditions for these pairs. [Reproduce the comparisons by reading, instrument and year](../examples/star_log_extensions.py)

```sh
python examples/star_log_extensions.py --catalog downloads/tychonides.sqlite --output results
```

## Limits of the original selection
- The stars are winter nights: 159 of the 178 readings fall between December
  and April. The Sun stands above 45° at noon only from spring to autumn, so
  the stars and the Sun of one band of altitude are of different seasons.
- The years after 1589 hold few stars: nine nights in 1590 and 1591 together
  south of the zenith.
- One modern latitude serves every instrument. A hundred meters north or south
  on the ground is 3″ of latitude.
- The modern refraction is for one state of the air. The section on the stars
  and the Sun gives the size of that choice.
- The latitude from the pole star rests on three readings. Tycho writes that
  he observed it many times, and the catalog holds three such readings under a
  heading that names the meridian.
- The study does not say what in the instruments or their use makes the
  difference change with altitude.

## Inputs and reproduction

The [selection script](../examples/meridian_stars_select.py) reads
[Tychonides 1.4.10](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.10)
and writes the [178 readings](../examples/meridian-stars-altitudes.csv), the
[readings left out](../examples/meridian-stars-excluded.csv) with the reason
for each, and
[Tycho’s three values for Spica and the pole](../examples/meridian-stars-inputs.csv)
with their catalog identities. The
[catalog script](../examples/meridian_stars_catalog.py) caches the
[places and proper motions of the 25 stars](../examples/meridian-stars-catalog.csv)
from the Hipparcos new reduction (van Leeuwen 2007) at VizieR, by Hipparcos
number. The [analysis script](../examples/meridian_stars.py) then runs offline
and writes the [rows](figures/meridian-stars-rows.csv), the
[summary](figures/meridian-stars-summary.csv), the
[table of stars](figures/meridian-stars-stars.csv), the
[comparison with the Sun](figures/meridian-stars-sun.csv), the
[changes from year to year](figures/meridian-stars-shifts.csv), the
[table for Spica](figures/meridian-stars-spica.csv), the
[latitudes](figures/meridian-stars-latitude.csv), the
[readings below 20°](figures/meridian-stars-low.csv), and the figure. The Sun’s
noon altitudes come from the inputs of the study of the
[Sun’s year](sun-year.md).

```sh
python examples/meridian_stars_select.py downloads/tychonides.sqlite
python examples/meridian_stars_catalog.py
python examples/meridian_stars.py --output docs/figures
```
