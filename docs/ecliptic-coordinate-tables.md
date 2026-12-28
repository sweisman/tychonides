# The ecliptic coordinate tables of Tycho and Longomontanus

Tycho explains how the obliquity of the ecliptic determines the declination
and right ascension of each of its points. Longomontanus gives corresponding
tables. He also prints a table of the point of the equator that rises or sets
with each point of the ecliptic at a pole elevation of 56°. He says that
Regiomontanus constructed that table and that he rearranged it. The comparison below
recomputes the angles at the printed row arguments. The entries are historical
calculations. [*Progymnasmata*, pp. 81–90](sources.md) ·
[*Astronomia Danica*, pp. 55–72](sources.md)

**For both authors, the typical declination difference is half an arcsecond or less.** The angles for rising and setting show a wider spread. In the table, the median describes the middle of the absolute differences. The last column shows how far a single cell can lie from the calculation.

## Differences at the printed arguments

| Author and angle | Cells with values / printed cells | Median absolute difference | Largest absolute difference |
| --- | ---: | ---: | ---: |
| Tycho, declination | 558 / 558 | 0.5″ | 2.3″ |
| Tycho, right ascension | 371 / 372 | 0.9″ | 4.3″ |
| Longomontanus, declination | 93 / 93 | 0.4″ | 2.0″ |
| Longomontanus, right ascension | 372 / 372 | 13.2″ | 60.0″ |
| Regiomontanus in Longomontanus, oblique ascension | 372 / 372 | 2′ 23″ | 12′ 06″ |
| Regiomontanus in Longomontanus, oblique descension | 369 / 372 | 2′ 25″ | 100° 04′ 55″ |

Tycho divides a degree into six rows for declination, marking the whole degree
when it changes. The calculation carries that degree through the following
minutes within the same panel. Each declination stands for several symmetric
places. The comparison uses the positive magnitude for the first sign
at the head. It counts repeated boundary cells as printed. Tycho’s ascensions
are given to seconds. Longomontanus tabulates his ascensions to minutes.

At longitude λ and obliquity ε, a point on the ecliptic has
sin δ = sin ε sin λ and right ascension α = atan2(cos ε sin λ, cos λ).
The declination tables use 23° 31′ 30″, as does Tycho’s right ascension.

At the March equinox the two grids share their origin. At the June solstice a solar longitude of 90° gives a declination of +23°31′30″. The same conversion gives −23°31′30″ at 270°. The chart follows these directions through the year as seen from Earth. Reproduce it with `python examples/recomputed_tables.py --plot-ecliptic docs/figures/ecliptic-equator.png`. [Chart of the ecliptic and equator](plain-language.md#two-ways-to-give-a-position)

For the ascensions that Longomontanus prints from Regiomontanus, the
calculation takes 23° 32′ from Longomontanus’s right-ascension example. At latitude φ the oblique ascension is
α − arcsin(tan φ tan δ), and the descension uses the sum. Angular differences
are taken across the shortest arc. No parameter is fitted to the cells.

The two cells for 270° illustrate how a single printed digit can change the
largest difference. [Page 72](https://archive.org/details/astronomiadanica00long/page/n87/mode/1up)
gives 329°52′ at 30° Sagittarius and 229°52′ at 0° Capricorn. The revised
edition proposes the second reading for both. The comparison keeps both
printed cells. They differ from the calculation by +100°04′55″ and +4′55″.
Using 229°52′ twice would reduce the largest absolute difference to 1°40′13″
without changing the median to the nearest second.

At longitude 172°, Tycho’s p. 88 gives 172° 39′ 25″. An earlier edition marked
the seconds uncertain and proposed 25″. At longitude 356°, Longomontanus’s
p. 72 prints 353° 69′ and the edition proposes 353° 59′. The earlier edition
marked 69′ uncertain. The catalog uses 59′, giving a signed difference of
+68.8″. Reading the printed 69′ as a numerical angle gives +668.8″.
One right ascension of Tycho and three oblique descensions of Longomontanus
have unresolved expressions. Their rows and arguments remain in the input.
The table measures the reconstruction of the published calculations.
Instrument scatter and uncertainties of observing time do not enter it.

## Reproduce the comparison

[Source-linked cells](../examples/ecliptic-coordinate-cells.csv) ·
[Reproducible calculation](../examples/recomputed_tables.py)

Run `python examples/recomputed_tables.py --catalog downloads/tychonides.sqlite`.
With `--rows` the calculation prints each signed difference and its catalog
ID. The catalog check accepts the [documented earlier or revised reading](../examples/danica-edition-readings.csv) for the Sagittarius cell. It uses the revised reading for the calculation and checks the argument, obliquity and site latitude where study contexts are available.
