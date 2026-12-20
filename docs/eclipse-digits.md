# How much of an eclipse did a digit describe?

Riccioli wanted observers to specify how they found the magnitude of an eclipse. In [*Almagestum Novum* I](https://arsastronomica.com/works/giovanni-battista-riccioli-almagestum-novum-tomus-primus-pars-prior/), book V, chapter XV, problem I, he distinguishes an estimate of width from a measurement of the chord between the horns. **A sixth of the Moon’s rim can correspond to just over one digit of width and less than 4% of its area.** That result uses Kepler’s example of a shadow three times the Moon’s diameter.

[See the disk diagram and the twelve-point report for Rome](sky-research.md#a-digit-measures-a-diameter) · [Check the 13 summaries in Tycho’s table and Riccioli’s report for Rome](figures/eclipse-digits-reports.csv)

## From a missing arc to a width

Kepler’s example, as given by Riccioli in §V, starts from a missing arc of 60° and a lunar radius of 16′. Draw the common chord and drop perpendiculars from both centers. In units of the Moon’s radius the half chord is sin 30° = ½. The two small heights between the chord and the circular edges add up to the obscured width.

```text
width = (1 − cos 30°) + (3 − √(3² − sin² 30°))
digits = 6 × width
```

| How the calculation is carried through | Width |
| --- | ---: |
| Printed components (26,795 + 8,764) × 960″ / 200,000 | 170.68″ |
| Printed result | 2′51″ |
| Carry both square roots without rounding | 168.90″ |

With a half chord of 100,000, the perpendicular in the shadow is √(600,000² − 100,000²) = 591,608 to the nearest part. The printed value is 591,236. This accounts for almost all the difference between the first and third rows. There is no need to replace the reading to see the effect.

The geometric width is **1.056 digits**. Changing the estimated arc by one degree either way gives 163.52″ or 174.35″. Riccioli points out that Kepler does not specify how he estimated the arc. This trial measures the sensitivity to such an estimate, with the shadow size held fixed. [Arc and radius trials](figures/eclipse-digits-cases.csv)

![An arc can grow and then shrink as the covering disk passes inside the larger one. The two dots in each panel mark Kepler’s arc example and Arzet’s diameter report.](figures/eclipse-digits.png)

## When the covering disk is smaller

For April 8, 1633, Riccioli gives Andreas Arzet’s Regensburg estimate of 6 digits 44′ and his measured solar to lunar diameter ratio of 100 to 97 in the bright image. The minutes here subdivide a digit. Compare the implied coverage with Riccioli’s semidiameters, Sun 15′49″ and Moon 14′54″. Treat the digits as a linear width in all three trials.

| Lunar radius / solar radius | Obscured arc | Obscured area |
| --- | ---: | ---: |
| 97 / 100, Arzet | 125.39° | 45.54% |
| 894 / 949, Riccioli | 122.82° | 45.10% |
| Equal radii for comparison | 127.93° | 45.97% |

These arcs and areas are conditional calculations. Arzet reports the size ratio. The passage does not specify the detailed procedure for obtaining the 6 digits 44′. The same account gives five digits on a sundial at Bologna at a different time. The two sites remain separate.

With the covered radius set to one, let *r* be the other radius, *d* = 1 + *r* − digits / 6 the center distance, *x* = (*d*² + 1 − *r*²) / (2*d*) and *h* = √(1 − *x*²). The two half-angles are atan2(*h*, *x*) and atan2(*h*, *d* − *x*). The first gives half the obscured arc. Add the areas of the two sectors and subtract *d h* for the triangles to find the overlap. [Curves for five radius ratios](figures/eclipse-digits-scales.csv)

When a smaller disk passes fully inside a larger one, the obscured arc drops to zero even though the area has reached its maximum. An arc alone may admit two widths. The example with the Moon in the shadow uses centers on opposite sides of the chord.

## What the logs add to Tycho’s table

The [*Progymnasmata*](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/) summarizes 21 lunar and nine solar eclipses. The page marked with separated digits 0 and 2 appears in sequence at 114. Of these rows, four lunar and nine solar entries give numbers in the digits column. The heading leaves the phase of the clock reading unspecified. The [record comparison](figures/eclipse-digits-reports.csv) links them by body and date and keeps the [four lunar shadow estimates](eclipse-shadow.md#tychos-four-partial-eclipses) separate. The fourteenth record is the disputed report for Rome in Riccioli. Catalog roles alone cannot establish the observing method.

| Solar date | Summary | Evidence in the [observing volumes](sources.md#thesaurus-observationum) |
| --- | ---: | --- |
| February 25, 1579 | 5 + 50/60 | X distinguishes an estimate by eye at 5h27m from an instrumental reading of the bright part. Neither alone fixes the maximum. |
| July 21, 1590 | 5 | XII concludes at most four digits and distinguishes a separate measurement on paper by Pegel. |
| July 10, 1591 | 2½ | XII describes slits and direct estimates, including about a fifth of the Sun. A fifth of the diameter would be 2.4 digits. |
| February 24, 1598 | 9 + 20/60 | XIII infers 11 or more in uncertain weather. Longomontanus’s separate Rostock report gives nine to ten. Numerical agreement alone cannot identify the source of the summary. |
| July 11, 1599 | 3 | XIII gives circumstances of the end. A separate Rostock letter estimates about three digits near the horizon. |
| June 30, 1600 | 5 | XIII records five at corrected 1h38m06s, and the same extent at 1h42m15s. The summary’s 1h44m occurs in the log’s final choice of middle, with 1h46m also allowed. |

The last example shows how a magnitude can agree while its printed hour belongs to a reduction. None of these entries is assigned an area from the number of digits alone.

## Reproduction

The [calculation](../examples/eclipse_digits.py) reads the current release, keeps each summary’s identifier and evaluates the two cases above. The [tests](../tests/test_eclipse_digits.py) check the inverse geometry, containment, and the released dates.

```sh
python examples/eclipse_digits.py downloads/tychonides.sqlite --plot
```
