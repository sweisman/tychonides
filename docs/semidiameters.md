# The Sun’s size and the Earth’s shadow in Tycho’s tables

**In plain terms.** Tycho printed a table of how large the Sun, the full Moon,
and the Earth’s shadow appear. Two pieces of geometry can be checked against
it. The Sun looks larger when it is nearer, by an amount its distance fixes.
The Earth’s shadow is as wide as the Moon’s and the Sun’s distances require.
This study makes both checks. The Sun in his table swells twice as much
through the year as the modern Sun does, and the appendix of the same book
gives half of his swing. His shadow is 4′ narrower than his own Moon and his
own 3′ solar parallax require. Longomontanus reprinted both columns in the
*Astronomia Danica*, worked out the wider shadow himself, and ascribed the difference
to the air. By 1665 the Sun in Riccioli’s table changes size as the modern
Sun does. The
[plain-language guide](plain-language.md) explains the terms.

No observation enters this study. It compares printed values with one another
and with geometry. What an observation would need is set out
[below](#what-a-measurement-would-need).

Tycho’s values come from the *Progymnasmata*: the table of semidiameters, the
table of the Moon’s distances, and the appendix, which speaks for Tycho’s
heirs. The edition’s introduction attributes the appendix to Kepler, who saw
the book through the press.
Longomontanus’s come from his chapter on the shadow and its table of
semidiameters in eclipses, and Riccioli’s from his table of distances,
parallaxes, and semidiameters.
[*Progymnasmata*, pp. 119, 135, and 821–822](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/) · [*Astronomia Danica*, pp. 294 and 297–299](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [*Astronomia Reformata*, p. 47](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## Main results

- **The Sun’s printed size swings 6.7% through the year.** The table gives a
  semidiameter of 15′ 0″ at apogee and 16′ 0″ at perigee. The modern Sun of
  1590 ranges from 15′ 44″ to 16′ 16″, which is 3.4%.
- **The change in apparent size depends on the change in distance.** An eccentric circle with Tycho’s offset of 0.03584 gives a 7.4% increase in angular size from apogee to perigee. For 1590 the modern orbital eccentricity is 0.01688 (1.688%). The corresponding size increase is about 3.4%, from the distance ratio `(1 + e)/(1 − e)`. [Source of the modern eccentricity](longomontanus-sun.md#elements)
- **The appendix of the same book halves it.** The appendix, written in the
  name of Tycho’s heirs, reports that the
  old eccentricity is exactly double the eccentricity of the eccentric, and
  that the Sun’s diameter varies by no more than one minute and is no greater
  than 31′ at perigee. That is a swing of 3.3%.
- **The printed shadow is not the cone his own numbers give.** With his Moon
  and his 3′ solar parallax the shadow should be 47′ 08″ to 50′ 40″ in radius.
  He prints 43′ 0″ to 47′ 0″, about 4′ less.
- **Read backward, his numbers give a negative solar parallax.** His shadow,
  his solar semidiameter, and his lunar parallax give −1′ 08″ with the Moon
  most remote and −40″ with it nearest.
- **Copernicus’s shadow stays within 1½′ of his own cone.** In *De
  revolutionibus* the shadow of his demonstration is 4″ from the cone of his
  distances, and his shadows for the most remote and the nearest Moon are 48″
  over it and 1′ 30″ under it. Tycho’s gap of 4′ is not in Copernicus.
- **The modern Moon and the modern shadow give about 1′.** In the modern
  account the shadow the Moon crosses is about 2% wider than the cone, because
  the Earth’s atmosphere widens it. Read through the same relation, that is a
  solar parallax of 58″. The modern 8.8″ lies below what the method can show
  without an allowance for the air.
- **Longomontanus reprints Tycho’s Sun and shadow.** In his table, read here
  in the edition of 1640, the
  Sun’s column agrees with Tycho’s in all 31 rows, and the shadow’s in the 30
  rows that have a value in both.
- **Longomontanus computes the cone and finds the same gap.** From his own
  distances he makes the shadow 46′ 49″ to 50′ 24″, and his table 3½′ to 4′
  less. He takes the wider figure for the true shadow and ascribes the
  difference to the thick air near the horizon.
- **By 1665 the Sun’s printed size follows its distance.** Riccioli’s Sun runs
  from 15′ 30″ to 16′ 02″, a swing of 3.4%, which is the modern amount.
- **Riccioli’s shadow is not the cone of his own table either.** It is 17″
  under the cone with the Moon most remote and 5′ over it with the Moon
  nearest.

## The printed table

The table runs from apogee to perigee in steps of six degrees of anomaly.
The Sun’s column is entered with the Sun’s anomaly and the others with the
Moon’s.

| Anomaly | Sun | Full Moon | Shadow | Variation of the shadow | Shadow to Moon |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0° | 15′ 0″ | 16′ 0″ | 43′ 0″ | 0″ | 2.69 |
| 90° | 15′ 29″ | 17′ 0″ | 44′ 43″ | 34″ | 2.63 |
| 180° | 16′ 0″ | 18′ 0″ | 47′ 0″ | 56″ | 2.61 |

The variation is taken from the shadow by the Sun’s anomaly. It removes 56″
as the Sun’s semidiameter grows by 60″, which is the rule of the cone: a
larger Sun casts a narrower shadow. The shadow itself keeps close to a fixed
multiple of the full Moon, 2.61 to 2.69 times its radius.
[All 31 rows](figures/semidiameters-table.csv) are in the table file.

## The Sun’s size through the year

| Basis | At apogee | At perigee | Perigee to apogee | Eccentricity of distance |
| --- | ---: | ---: | ---: | ---: |
| Tycho’s table of semidiameters | 15′ 0″ | 16′ 0″ | 1.067 | 0.0323 |
| Eccentric circle with his eccentricity | 15′ 0″ | 16′ 07″ | 1.074 | 0.0358 |
| Appendix of the *Progymnasmata* | 15′ 0″ | 15′ 30″ | 1.033 | 0.0164 |
| Longomontanus’s table of semidiameters, 1622 | 15′ 0″ | 16′ 0″ | 1.067 | 0.0323 |
| Riccioli’s table of semidiameters, 1665 | 15′ 30″ | 16′ 02″ | 1.034 | 0.0169 |
| Modern Sun in 1590 | 15′ 44″ | 16′ 16″ | 1.034 | 0.0169 |

The Sun’s apparent size is inversely proportional to its distance, so the
ratio of its sizes at perigee and apogee measures the eccentricity of its
distance directly. The second row starts from the table’s apogee value. The
third takes the appendix’s 31′ at perigee and its one minute of variation.

Longomontanus kept Tycho’s column unchanged, twenty years after the appendix.
Riccioli’s column has the modern swing, and each of its values is about 14″
smaller than the modern one. The [study of the Sun’s diameter](sun-diameter.md)
follows the Sun’s size through the 28 rows of Riccioli’s table and through
his own measurements.

Tycho found his eccentricity from the Sun’s unequal motion through the
seasons, as the [solar-theory study](solar-theory.md) repeats. On a simple
eccentric circle the motion and the distance share one eccentricity. The
appendix separates them: the solar equations change by less than ⅙ of a
minute, while the Sun’s distances and its diameter are to be taken from the
halved value.

## The Earth’s shadow

Seen from the Earth, the radius of the shadow where the Moon crosses it is the
Moon’s horizontal parallax, plus the Sun’s, less the Sun’s semidiameter. The
Sun’s parallax enters once and directly. A 3′ parallax makes the shadow 2′ 51″
wider than a parallax of 8.8″ does.

Tycho gives the Moon’s distance at conjunction and opposition as 58 8/60
Earth radii when most remote, 56½ at the mean, and 54 52/60 when nearest.
Those distances give the parallaxes below. The Sun is taken at apogee, where
the table’s variation is zero.

| Case | Moon’s parallax | Sun’s semidiameter | Shadow | Cone | Shadow less cone | Solar parallax implied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tycho, Moon most remote | 59′ 08″ | 15′ 0″ | 43′ 0″ | 47′ 08″ | −4′ 08″ | −1′ 08″ |
| Tycho, Moon at the mean | 60′ 51″ | 15′ 0″ | 44′ 43″ | 48′ 51″ | −4′ 08″ | −1′ 08″ |
| Tycho, Moon nearest | 62′ 40″ | 15′ 0″ | 47′ 0″ | 50′ 40″ | −3′ 40″ | −0′ 40″ |
| Riccioli, Moon most remote | 54′ 02″ | 15′ 30″ | 38′ 42″ | 38′ 59″ | −0′ 17″ | +0′ 10″ |
| Riccioli, Moon at the mean | 56′ 14″ | 15′ 30″ | 43′ 09″ | 41′ 11″ | +1′ 58″ | +2′ 25″ |
| Riccioli, Moon nearest | 58′ 58″ | 15′ 30″ | 48′ 55″ | 43′ 55″ | +5′ 00″ | +5′ 27″ |
| Copernicus, Moon most remote | 52′ 29″ | 15′ 54″ | 40′ 18″ | 39′ 30″ | +0′ 48″ | +3′ 43″ |
| Copernicus, Moon at 62 radii | 55′ 27″ | 15′ 54″ | 42′ 32″ | 42′ 28″ | +0′ 04″ | +2′ 59″ |
| Copernicus, Moon nearest | 62′ 21″ | 15′ 54″ | 47′ 52″ | 49′ 22″ | −1′ 30″ | +1′ 25″ |
| Modern mean Moon, shadow with atmosphere | 57′ 03″ | 16′ 0″ | 42′ 01″ | 41′ 12″ | +0′ 49″ | +0′ 58″ |
| Tycho’s mean shadow, modern Moon and Sun | 57′ 03″ | 16′ 0″ | 44′ 43″ | 44′ 03″ | +0′ 40″ | +3′ 40″ |

The cone in each of Tycho’s rows uses his 3′ solar parallax, and so does the
last row. Riccioli’s rows use the parallaxes of the Moon and the Sun that his
own table prints, the Sun’s at 27″. Copernicus’s rows use the 2′ 55″ that he
gives for the Sun at apogee. The modern row uses 8.8″.

The last two rows show how the relation behaves. Tycho’s mean shadow is 2′ 42″
wider than the modern shadow with the atmosphere. Set against the modern Moon it
implies a solar parallax of 3′ 40″. Set against his own Moon, whose parallax
at the mean is 3′ 48″ larger than the modern one, it implies −1′ 08″. The
result follows the Moon’s parallax arcminute for arcminute.

The table of the Moon’s distances also carries a column for Copernicus. His
distances give lunar parallaxes of 52′ 29″, 56′ 50″, and 62′ 21″. The first
and the last are the 65½ and 55 8/60 radii of his own book. The
[Moon table](figures/semidiameters-moon.csv) has all seven values.

### Copernicus’s own shadow

Copernicus’s rows come from *De revolutionibus*, Book IV, chapters 19 and 21
to 23. He builds the shadow from the same cone. With the Sun at 1,179 radii
and the Moon at 62, his demonstration in chapter 19 gives a shadow of 42′ 32″, and the relation
above gives 42′ 28″. For the Moon’s other distances he takes the shadow in a
fixed ratio to the Moon’s diameter, 403 to 150. That gives 40′ 18″ when the
Moon is most remote and 47′ 52″ when it is nearest. The cone does not keep a
fixed ratio to the Moon, so those two depart from it by +48″ and −1′ 30″.

His shadow therefore stays within 1½′ of the cone of his own distances, and
read backward it gives solar parallaxes from 1′ 25″ to 3′ 43″ around his own
2′ 55″. Tycho’s shadow lies about 4′ inside the cone of his distances at
every position of the Moon. Tycho kept nearly the same solar parallax and
placed the most remote Moon at 58 8/60 radii, where Copernicus has 65½. That
widens the cone by 7′ 38″, and his printed shadow is 2′ 42″ wider than that
of Copernicus.

## How sensitively does the shadow measure solar distance?

Take Longomontanus’s 44′10″ radius reported from Denmark and a solar semidiameter of 15′30″. The angular cone approximation gives solar parallax = shadow radius + solar semidiameter − lunar horizontal parallax. Try both the 56 Earth radii he uses for the Moon and a 60-radius sensitivity trial. The latter illustrates the leverage of a lunar distance. It need not describe this eclipse.

| Assumed Moon | Implied solar parallax | Shadow excess at a Sun of 1,150 | At 1,288 | At 23,000 |
| --- | ---: | ---: | ---: | ---: |
| 56 | −103.5″ | +282.9″ | +263.6″ | +112.5″ |
| 60 | +142.1″ | +37.3″ | +18.1″ | −133.1″ |

The first line has no positive solution with the stated inputs. Even moving the solar limb and shadow edge together by 30″ each changes the implied value by only 60″. Changing the assumed lunar distance by four radii changes it by **246″**. The apparent shadow can absorb errors in the lunar distance, limb definition and atmosphere. These are trials on a reported radius. An independent calculation from contacts would need measured lunar motion and an eclipse-specific distance. [All 54 combinations](figures/optical/shadow-limits.csv) · [Reproduce](march-refraction.md#reproduction)

## Longomontanus on the same shadow

Longomontanus was Tycho’s assistant. His *Astronomia Danica*, first published
in 1622 and read here in the edition of 1640,
carries a table of semidiameters in eclipses. Its columns for the Sun and the
shadow are Tycho’s: all 31 values of the Sun agree, and so do the 30 values of
the shadow that both tables give. His chapter also does what this study does.
It computes the shadow from the cone, with his own distances of the Sun and
the Moon.

| Moon | The cone, as he computes it | His table | Table less cone |
| --- | ---: | ---: | ---: |
| Most remote | 46′ 49″ | 43′ 0″ | −3′ 49″ |
| At the mean | 48′ 36″ | 44′ 43″ | −3′ 53″ |
| Nearest | 50′ 24″ | 47′ 0″ | −3′ 24″ |

His cone is within 20″ of the one computed above from Tycho’s numbers. He
calls it the true shadow and says it must be reduced to the apparent shadow
by experience. He attributes the reduction to the thick air near the horizon,
which in his account thins the shadow. For the size of the apparent shadow he
says that he and Tycho rely on experience alone. He gives the diameter of the
shadow observed in Denmark as about 1° 29½′. Half of that is 44′ 45″, and his
table has 44′ 43″ at the mean. He also draws the conclusion for the method. In
his words the ancients supposed in vain that eclipses could give the distances
of the Sun, the Moon, and the Earth, because the thinning of the shadow
disturbs the reckoning.

So the printed shadow comes from eclipses and not from the distances, and the
gap of about 4′ was known to Longomontanus, who reprinted the table. The modern account
differs from his explanation. In it the atmosphere widens the shadow, by
about 49″ at the mean, and the gap lies in the distances. Between the cone
from Tycho’s numbers at the mean, 48′ 51″, and the modern shadow with the
atmosphere, 42′ 01″, lie 6′ 50″. His parallax of the Moon is larger than the
modern one by 3′ 48″ and his parallax of the Sun by 2′ 51″, and each widens
the cone by its own amount. His semidiameter of the Sun is smaller than the
modern one by 1′, which widens it by 1′ more. The atmosphere takes 49″ back.

The same chapter lists the semidiameter of the shadow at the mean distances
for five authorities.

| Authority | Shadow | Less the modern shadow |
| --- | ---: | ---: |
| Ptolemy | 44′ 50″ | +2′ 49″ |
| The Alphonsines | 41′ 0″ | −1′ 01″ |
| Copernicus | 43′ 30″ | +1′ 29″ |
| Reinhold | 43′ 45″ | +1′ 44″ |
| Tycho | 44′ 10″ | +2′ 09″ |

The modern shadow here is the mean one with the atmosphere, 42′ 01″. The
value for Tycho is 33″ smaller than the 44′ 43″ of his table at the mean.

## Riccioli’s table

Riccioli’s table of 1665 gives, for every 5° of anomaly, the distances and
horizontal parallaxes of the Sun and the Moon, their semidiameters, and the
semidiameter of the shadow with the Sun at apogee. His Sun stands 27″ to 29″
in parallax, a sixth of Tycho’s 3′.

With the Moon most remote his shadow is the cone of his own row within 17″.
From there it grows about twice as fast as the cone does, and with the Moon
nearest it is 5′ wider. Read backward, the three rows imply a solar parallax
of 10″, 2′ 25″, and 5′ 27″. His precepts for the table call the column the
apparent semidiameter of the shadow where the Moon crosses it, on the
assumption that the Sun is at apogee. The study does not trace how he built it.
It records that his shadow, like Tycho’s, is not the cone that his own
distances give.

## What a measurement would need

The relation can test the Sun’s parallax only if three things are measured on
the same occasion, each to a small part of 3′:

- the radius of the shadow, from the curve of its edge on the Moon or from
  the times of an eclipse;
- the Moon’s horizontal parallax, from two stations or from its distance;
- the Sun’s semidiameter.

The Earth’s atmosphere must then be allowed for. In the modern account it
widens the shadow by about 49″ at the Moon’s mean distance, which the relation
would otherwise read as solar parallax. An eclipse in which the Moon misses the dark shadow shows
no edge and cannot serve.

The [study of the shadow in observed eclipses](eclipse-shadow.md) measures
the radius from the digits Tycho lists, from the phases timed in his logs,
and from the observations Riccioli collected for 1642. The [contact-time
study](eclipse-contact-times.md) holds each lunar track fixed to show how
many seconds of the passage depend on the adopted solar parallax.

## Limits

- **Printed values only.** This study shows what the tables assume. The
  [study of observed eclipses](eclipse-shadow.md) measures the shadow from
  historical magnitudes and timings.
- **The Moon’s parallaxes are computed from the printed distances.** The same
  table prints parallaxes, which the catalog holds without a unit. They agree
  with the computed ones at the most remote and mean distances. At the nearest
  the print reads 61 39 where the distance gives 62′ 40″.
- **One cell of the shadow column is queried in the edition.** The row at 48°
  has no value in the catalog. It is left blank and enters no result.
  Longomontanus’s table prints 43′ 33″ in that row.
- **Longomontanus’s cells take their rows from their order.** The catalog does
  not record the row of a cell of his table. Each column increases from
  apogee to perigee, so the script takes its values in increasing order.
- **Riccioli’s shadow column is not explained.** The study compares it with
  the cone of the same row and does not follow his own account of it.
- **The mean distance is paired with 90° of anomaly.** The table of distances
  names three dispositions and not their anomalies. The full Moon’s
  semidiameter at 90° is the mean of its extremes, as the mean distance is.
- **The modern row is a mean.** It uses the Moon’s mean parallax of 57′ 02.6″,
  the Sun’s semidiameter of 15′ 59.6″ at its mean distance, and an enlargement
  of the shadow by one fiftieth. The enlargement varies from one eclipse to
  another by a few tenths of a percent.
- **Earlier authors enter only through Longomontanus’s list.** The tables of
  Ptolemy, the Alphonsines, and Reinhold are not in the catalog.
- **Copernicus’s numbers are not in the catalog.** They are constants of the
  script, read from the first edition of 1543 and checked against a scan of
  leaves 122 verso to 123 verso. He prints the parallax of the new and full
  Moon when most remote as 51′ 24″, where his distance of 65½ radii gives
  52′ 29″. The study uses the distance.

## Inputs and reproduction

The [selection script](../examples/semidiameters_select.py) reads
[Tychonides 1.4.6](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.6)
and writes the 456 [printed values](../examples/semidiameters-inputs.csv) with
their catalog identities. From the *Progymnasmata* it takes each cell of the
table by the meaning the catalog records for it, the six distances of the
Moon by their column and row labels, and two statements of the appendix. From
the *Astronomia Danica* it takes the three columns of the table, the three
computed shadows, the observed diameter of the shadow, and the five rows of
the list of authorities. From the
*Astronomia Reformata* it takes six columns of the table by the anomaly of
each row. Tycho’s eccentricity and solar parallax come from the
[solar-theory inputs](../examples/solar-theory-inputs.csv). Copernicus’s
distances, sizes, and shadows are constants of the analysis script, from
[*De revolutionibus* (Nuremberg, 1543)](https://commons.wikimedia.org/wiki/File:Nicolai_Copernici_torinensis_De_revolutionibus_orbium_coelestium.djvu),
Book IV, chapters 19 and 21 to 23. The
[analysis script](../examples/semidiameters.py) runs offline and writes the
table file, the [Sun’s sizes](figures/semidiameters-sun.csv), the Moon table,
the [shadow table](figures/semidiameters-shadow.csv),
[Longomontanus’s cone](figures/semidiameters-longomontanus.csv), the
[authorities](figures/semidiameters-authorities.csv), and the
[comparison of columns](figures/semidiameters-columns.csv).

```sh
python examples/semidiameters_select.py downloads/tychonides.sqlite
python examples/semidiameters.py --output docs/figures
```

The eccentricity of the Earth’s orbit follows Meeus, *Astronomical Algorithms*
(1998), chapter 25. The enlargement of the shadow by one fiftieth is
Chauvenet’s rule. Tests regenerate the tables from the committed inputs and
check the selection against the catalog.
