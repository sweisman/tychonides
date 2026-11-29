# The Sun’s size and the Earth’s shadow in Tycho’s tables

**In plain terms.** Tycho printed a table of how large the Sun, the full Moon,
and the Earth’s shadow appear. Two pieces of geometry can be checked against
it. The Sun should look larger when it is nearer, by an amount its orbit fixes.
The Earth’s shadow should be as wide as the Moon’s and the Sun’s distances
require. This study makes both checks. The Sun in his table swells twice as
much through the year as the real Sun does, and the appendix of the same book
says so. His shadow is 4′ narrower than his own Moon and his own 3′ solar
parallax require. The [plain-language guide](plain-language.md) explains the
terms.

No observation enters this study. It compares printed values with one another
and with geometry. What an observation would need is set out
[below](#what-a-measurement-would-need).

The values come from the *Progymnasmata*: the table of semidiameters, the
table of the Moon’s distances, and the appendix that Tycho’s heirs added.
[*Progymnasmata*, pp. 119, 135, and 821–822](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

## Main results

- **The Sun’s printed size swings 6.7% through the year.** The table gives a
  semidiameter of 15′ 0″ at apogee and 16′ 0″ at perigee. The Sun in 1590
  ranged from 15′ 44″ to 16′ 16″, which is 3.4%.
- **The swing follows his eccentricity, which is twice that of the Sun’s
  distance.** An eccentric circle with his eccentricity of 0.03584 gives 7.4%.
  The eccentricity of the Earth’s orbit in 1590 was 0.01688.
- **The appendix of the same book halves it.** Tycho’s heirs report that the
  old eccentricity is exactly double the eccentricity of the eccentric, and
  that the Sun’s diameter varies by no more than one minute and is no greater
  than 31′ at perigee. That is a swing of 3.3%.
- **The printed shadow is not the cone his own numbers give.** With his Moon
  and his 3′ solar parallax the shadow should be 47′ 08″ to 50′ 40″ in radius.
  He prints 43′ 0″ to 47′ 0″, about 4′ less.
- **Read backward, his numbers give a negative solar parallax.** His shadow,
  his solar semidiameter, and his lunar parallax give −1′ 08″ with the Moon
  most remote and −40″ with it nearest.
- **The modern Moon and the real shadow give about 1′.** The shadow the Moon
  crosses is about 2% wider than the cone, because the Earth’s atmosphere
  widens it. Read through the same relation, that is a solar parallax of 58″.
  The true 8.8″ lies below what the method can show without an allowance for
  the air.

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
| Modern Sun in 1590 | 15′ 44″ | 16′ 16″ | 1.034 | 0.0169 |

The Sun’s apparent size is inversely proportional to its distance, so the
ratio of its sizes at perigee and apogee measures the eccentricity of its
distance directly. The second row starts from the table’s apogee value. The
third takes the appendix’s 31′ at perigee and its one minute of variation.

Tycho found his eccentricity from the Sun’s unequal motion through the
seasons, as the [solar-theory study](solar-theory.md) repeats. On a simple
eccentric circle that motion needs twice the eccentricity that the distance
has. The appendix states the consequence: the solar equations change by less
than ⅙ of a minute, while the Sun’s distances and its diameter are to be taken
from the halved value.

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
| Modern mean Moon, shadow with atmosphere | 57′ 03″ | 16′ 0″ | 42′ 01″ | 41′ 12″ | +0′ 49″ | +0′ 58″ |
| Tycho’s mean shadow, modern Moon and Sun | 57′ 03″ | 16′ 0″ | 44′ 43″ | 44′ 03″ | +0′ 40″ | +3′ 40″ |

The cone in each of Tycho’s rows uses his 3′ solar parallax, and so does the
last row. The modern row uses 8.8″.

The last two rows show how the relation behaves. Tycho’s mean shadow is 2′ 42″
wider than the shadow the Moon really crosses. Set against the modern Moon it
implies a solar parallax of 3′ 40″. Set against his own Moon, whose parallax
at the mean is 3′ 48″ larger than the modern one, it implies −1′ 08″. The
result follows the Moon’s parallax arcminute for arcminute.

The table of the Moon’s distances also carries a column for Copernicus. His
distances give lunar parallaxes of 52′ 29″, 56′ 50″, and 62′ 21″. The
[Moon table](figures/semidiameters-moon.csv) has all seven values.

## What a measurement would need

The relation can test the Sun’s parallax only if three things are measured on
the same occasion, each to a small part of 3′:

- the radius of the shadow, from the curve of its edge on the Moon or from
  the times of an eclipse;
- the Moon’s horizontal parallax, from two stations or from its distance;
- the Sun’s semidiameter.

The Earth’s atmosphere must then be allowed for. It widens the shadow by
about 49″ at the Moon’s mean distance, which the relation would otherwise read
as solar parallax. An eclipse in which the Moon misses the dark shadow shows
no edge and cannot serve.

Tycho’s logs record lunar eclipses. The catalog does not yet type their
phases, so they are not used here.

## Limits

- **Printed values only.** The study does not show how wide the shadow was in
  any eclipse Tycho saw. It shows what his tables assume.
- **The Moon’s parallaxes are computed from the printed distances.** The same
  table prints parallaxes, which the catalog holds without a unit. They agree
  with the computed ones at the most remote and mean distances. At the nearest
  the print reads 61 39 where the distance gives 62′ 40″.
- **One cell of the shadow column is queried in the edition.** The row at 48°
  has no value in the catalog. It is left blank and enters no result.
- **The mean distance is paired with 90° of anomaly.** The table of distances
  names three dispositions and not their anomalies. The full Moon’s
  semidiameter at 90° is the mean of its extremes, as the mean distance is.
- **The modern row is a mean.** It uses the Moon’s mean parallax of 57′ 02.6″,
  the Sun’s semidiameter of 15′ 59.6″ at its mean distance, and an enlargement
  of the shadow by one fiftieth. The enlargement varies from one eclipse to
  another by a few tenths of a percent.
- **Other authors are not covered.** Longomontanus and Riccioli print the same
  kinds of table. Copernicus’s shadow is not in the catalog.

## Inputs and reproduction

The [selection script](../examples/semidiameters_select.py) reads
[Tychonides 1.4.3](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.3)
and writes the [printed values](../examples/semidiameters-inputs.csv) with
their catalog identities: each cell of the table by the meaning the catalog
records for it, the six distances of the Moon by their column and row labels,
and two statements of the appendix. Tycho’s eccentricity and solar parallax
come from the [solar-theory inputs](../examples/solar-theory-inputs.csv). The
[analysis script](../examples/semidiameters.py) runs offline and writes the
table file, the [Sun’s sizes](figures/semidiameters-sun.csv), the Moon table,
and the [shadow table](figures/semidiameters-shadow.csv).

```sh
python examples/semidiameters_select.py downloads/tychonides.sqlite
python examples/semidiameters.py --output docs/figures
```

The eccentricity of the Earth’s orbit follows Meeus, *Astronomical Algorithms*
(1998), chapter 25. The enlargement of the shadow by one fiftieth is
Chauvenet’s rule. Tests regenerate the tables from the committed inputs and
check the selection against the catalog.
