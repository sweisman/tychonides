# The Sun at noon on the solstices

**In plain terms.** Near midsummer and midwinter Tycho’s observers measured how
high the Sun stood at noon. Those heights give the tilt of the Sun’s yearly
path, called the obliquity. Given a pole height and a refraction estimate,
we can also ask what solar parallax would make summer and winter give the same tilt. This study
takes 212 of the readings from the logs. It finds that they agree with a modern
ephemeris within a few arcseconds on average. It also finds that the 2′ between
Tycho’s obliquity and the modern one lies in the corrections he applied to the
readings, not in the readings. The
[plain-language guide](plain-language.md) explains the terms.

The noon altitudes are the reference here. The modern JPL DE441 ephemeris and
Tycho’s own printed constants are each measured from them. The
[solar-theory study](solar-theory.md) reached the corrections from the printed
equinoxes. This one starts from the instruments.

![The obliquity each noon altitude gives under two sets of corrections](figures/solstice-altitudes.png)

Each point is one day. The same altitudes are reduced twice: with Tycho’s
3′ solar parallax and his solar refraction table, and with modern refraction
and a parallax of 8.8″.

## Main results

- **The altitudes agree with DE441.** On 81 days from 1586 to 1595, the DE441
  Sun seen through modern refraction and parallax stands 1″ from the logged
  altitude on average: 2.5″ above it in summer and 0.8″ below it in winter.
  The days scatter by 25″ in summer and 62″ in winter.
- **Tycho’s printed constants fit the same altitudes less closely.** His
  obliquity, pole altitude, parallax, and solar refraction put the noon Sun 22″
  below the log in summer and 29″ below it in winter.
- **With his corrections the altitudes give his obliquity.** The summer days
  give 23° 31′ 52″ and the winter days 23° 31′ 00″. Their mean is 23° 31′ 26″.
  He prints 23° 31½′.
- **With modern corrections they give the modern obliquity.** The summer days
  give 23° 29′ 42″ and the winter days 23° 29′ 12″. Their mean is 23° 29′ 27″.
  DE441 has 23° 29′ 29″ on the same days.
- **The Sun’s parallax comes out near zero.** Across the stellar-table and Bennett scenarios, the two solstices agree when the Sun’s
  horizontal parallax is between −32″ and +31″. The modern 8.8″ lies inside
  that range. Tycho’s 3′ lies 2½′ outside it.
- **The solar table gives a larger fitted parallax.** At the winter
  altitude Tycho’s solar table gives 9′ 35″ of refraction and his own table
  for the fixed stars 5′ 05″. Only the solar table brings the solstices
  together at a large parallax, and it does so at 2′ 26″.

## The readings

The logs head these readings as the meridian altitude of the Sun. A day
usually has two to four of them, from different instruments. The study takes
the median of each day.

| Season | Days | Readings | Mean noon altitude |
| --- | ---: | ---: | ---: |
| Summer, June 2 to 22 | 51 | 138 | 57° 29′ |
| Winter, December 2 to 22 | 30 | 74 | 10° 49′ |

The dates are in the Julian calendar, in which the solstices of these years
fell on June 11 or 12 and December 11 or 12. Where a day has several
readings they span a median of 30″. The
[readings](../examples/solstice-altitudes.csv) carry their catalog identities,
and the [days](figures/solstice-altitudes-days.csv) give each median with
every figure derived from it.

## Two accounts of the Sun against the log

The table gives each account’s noon altitude less the logged one.

| Account | Season | Mean | Median | Scatter |
| --- | --- | ---: | ---: | ---: |
| DE441, modern refraction and parallax | Summer | +2.5″ | −3.1″ | 24.8″ |
| DE441, modern refraction and parallax | Winter | −0.8″ | +2.3″ | 61.6″ |
| Tycho’s printed constants | Summer | −22.3″ | −28.4″ | 24.3″ |
| Tycho’s printed constants | Winter | −29.4″ | −30.2″ | 61.7″ |

DE441 is placed at the modern latitude of Uraniborg, 55° 54′ 28″. Tycho’s
constants are his obliquity of 23° 31½′, his pole altitude of 55° 54′ 45″, his
3′ parallax, and his solar refraction table, with the Sun at the DE441
longitude. The [summary](figures/solstice-altitudes-summary.csv) has both
seasons together, and the
[instrument table](figures/solstice-altitudes-instruments.csv) gives the same
measure for each instrument a label names.

## The obliquity under four sets of corrections

Each altitude becomes a declination by adding the parallax, removing the
refraction, and subtracting the altitude of the equator. The declination and
the Sun’s longitude on that day then give the obliquity. The first four rows
use Tycho’s pole altitude.

| Corrections | Summer | Winter | Mean of both | Pole altitude both solstices imply |
| --- | ---: | ---: | ---: | ---: |
| None, as read | 23° 30′ 15″ | 23° 24′ 19″ | 23° 27′ 17″ | 55° 51′ 48″ |
| Tycho’s: 3′ parallax, his solar refraction | 23° 31′ 52″ | 23° 31′ 00″ | 23° 31′ 26″ | 55° 54′ 19″ |
| His stellar refraction, no parallax | 23° 30′ 15″ | 23° 29′ 26″ | 23° 29′ 51″ | 55° 54′ 21″ |
| Modern: Bennett’s refraction, 8.8″ parallax | 23° 29′ 42″ | 23° 29′ 12″ | 23° 29′ 27″ | 55° 54′ 30″ |
| DE441 on the same days | 23° 29′ 27″ | 23° 29′ 30″ | 23° 29′ 29″ | |

The mean of both solstices does not depend on the pole altitude. The last
column is the pole altitude at which summer and winter would give the same
obliquity. Under the modern corrections it is 2″ from the modern latitude.

The two sets of corrections differ most where the result is most sensitive.

| At the mean noon altitude | Tycho adds | Modern values add |
| --- | ---: | ---: |
| Summer, 57° 29′ | +97″ (parallax, no refraction) | −33″ |
| Winter, 10° 49′ | −399″ (parallax 177″, refraction 575″) | −292″ |

Tycho raises the summer Sun 2.2′ more than the modern values do and lowers
the winter Sun 1.8′ more. Both changes widen the obliquity, by 2′.

The [obliquity study](obliquity-history.md) sets Tycho’s printed value and
the modern reduction beside the values that other astronomers reported from
antiquity to 1650.

## The Sun’s parallax from the two solstices

A larger downward parallax can offset a larger upward refraction in the same solar altitude. The circumpolar stars supply a separate pole estimate. Spica’s rising observations provide a stellar check at the height of the winter Sun. The historical comparison below uses the published stellar table. Tycho says he constructed it by subtracting 4½′ from his solar entries. The printed values follow that rule at 1° through 20°, including the winter noon Sun’s altitude. [Tycho’s explanation](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=449) · [Spica series](refraction-logs.md) · [Comparison of the tables](refraction-tables.md)

Fix a pole height and a refraction prescription. Only one
parallax makes the summer and the winter solstice give one obliquity.

| Refraction | Pole altitude | Parallax | Obliquity there |
| --- | --- | ---: | ---: |
| Tycho’s table for the fixed stars | Tycho’s, 55° 54′ 45″ | −32″ | 23° 29′ 58″ |
| Tycho’s table for the fixed stars | His earlier 55° 54½′ | −12″ | 23° 29′ 54″ |
| Bennett, standard air | Tycho’s, 55° 54′ 45″ | −10″ | 23° 29′ 31″ |
| Bennett, standard air | Modern, 55° 54′ 28″ | +12″ | 23° 29′ 26″ |
| Bennett, cold winter air | Modern, 55° 54′ 28″ | +31″ | 23° 29′ 37″ |
| Tycho’s table for the Sun | Tycho’s, 55° 54′ 45″ | +146″ | 23° 31′ 34″ |

The +146″ solution uses the solar table that Tycho derived with an adopted horizontal parallax of about 3′. Its agreement with a large solar parallax is therefore conditional on the table. [Derivation at 7°](refraction-solstice.md)

The first row uses Tycho’s printed choices for stellar refraction and pole altitude. As in the other rows, the reduction to the solstice uses DE441 solar longitudes for the observing dates. The negative fitted value corresponds to a shift opposite the geometric parallax of a finite positive distance. Across the stellar-table and Bennett cases the fitted values span −32″ to +31″. That spread includes 8.8″ and stays about 2½′ or more from 3′.

Taken year by year with Bennett’s refraction and Tycho’s pole altitude, six of
the seven years with both solstices give −37″ to +33″. The seventh, 1593,
gives −144″ from its single winter day, which is discussed below. The
[parallax table](figures/solstice-altitudes-parallax.csv) and the
[yearly table](figures/solstice-altitudes-years.csv) have the figures.

## Limits

- **The Sun’s longitude on each day is DE441’s.** Tycho’s solar tables are not
  used. Within ten days of a solstice a difference of 1′ in longitude moves the
  obliquity by less than 5″.
- **One winter day stands 3.7′ from DE441.** The log dates three readings near
  10° 57′ to December 4, 1593. Three instruments agree within 30″, so no
  single reading has slipped. The noon Sun of the day before stood 3.7′ higher
  than that of December 4, as these readings do. The scan of the page reads
  as the edition does, and the day is kept as printed. Without it the winter
  mean is
  +7″ and the winter scatter 46″.
- **The air is standard.** Refraction at the winter altitude is 5′ 00″ in
  standard air and 5′ 29″ in cold, dense air, which moves the parallax by 19″.
  No weather is recorded with the readings.
- **The scatter of the days understates the uncertainty.** It is 8″ in the
  parallax. The pole altitude and the refraction move the result by more, as
  the rows show.
- **The day’s value mixes instruments.** A label names the instrument for 115
  of the 212 readings. In summer the named instruments differ from one another
  by up to 32″ in the mean.
- **Only labeled meridian readings are taken.** Another 438 dated altitudes of
  the Sun in the same windows carry no label that names the meridian. Most
  belong to timed series. They are
  [listed with the reason](../examples/solstice-altitudes-excluded.csv), with
  eight values that are not instrument readings and four with no single label.
- **Tycho’s constants are one printed set.** The obliquity, parallax, and
  refraction come from the *Progymnasmata*. Values he used in other years are
  not traced.

## Inputs and reproduction

The [selection script](../examples/solstice_select.py) reads
[Tychonides 1.4.6](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.6)
and writes the readings by a rule that consults no value: an exact altitude of
the Sun in the logs, dated within ten days of June 12 or December 12, whose
label names the meridian. Tycho’s constants come from the
[solar-theory inputs](../examples/solar-theory-inputs.csv) and his refraction
tables from the [refraction study](refraction-tables.md). The
[ephemeris script](../examples/solstice_ephemeris.py) caches the
[JPL Horizons positions](../examples/solstice-ephemeris.csv): the apparent
geocentric longitude and declination of date for the Sun at apparent noon at
Uraniborg on each day. The [analysis script](../examples/solstice_altitudes.py)
then runs offline and writes the tables and the figure, including the [obliquity estimates](figures/solstice-altitudes-obliquity.csv).

```sh
python examples/solstice_select.py downloads/tychonides.sqlite
python examples/solstice_ephemeris.py
python examples/solstice_altitudes.py --output docs/figures
```

Modern refraction is Bennett’s formula at 10 °C and 1010 hPa, with −10 °C and
1030 hPa for cold air, as in the refraction study. The equation of time
follows Meeus, *Astronomical Algorithms* (1998), chapter 28. Tests regenerate
the tables from the committed inputs, check the selection against the catalog,
and recover a known obliquity and a known parallax from made-up altitudes.
