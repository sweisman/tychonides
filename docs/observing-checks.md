# What could the observers check for themselves?

Snellius asks why the Landgrave’s value for the tilt of the ecliptic differs from Tycho’s by a minute and a half. The two solstice heights make the calculation especially revealing. **Applying the corrections Snellius attributes to Tycho changes the inferred tilt by 1′36″, bringing it within 6″ of Tycho’s value.** The same changes move the inferred height of the pole by 2′48″.

[Kassel](#the-two-solstices) · [Augsburg](#the-augsburg-instrument) · [Saturn](#how-repeatable-were-bürgis-saturn-sights) · [Refraction](#seven-minutes-near-the-horizon) · [Clocks](#how-long-did-a-clock-correction-last)

![Four checks. Six years have both seasonal samples at Kassel. The Augsburg table changes at 51 degrees. Most repeated Saturn distances have small ranges. Mercury and Arcturus overlap in altitude only in part.](figures/observing-checks.png)

## The two solstices

At noon, take half the difference of the Sun’s summer and winter heights to obtain the tilt. Their mean gives the height of the equator. Its complement gives the height of the pole. Here we use the two heights as Snellius presents them in his address to the reader about the 1566 determination. [*Observationes Hassiacae*, pp. 86–88](https://arsastronomica.com/works/willebrord-snellius-observationes-hassiacae/)

| Treatment | Summer | Winter | Tilt | Equator | Pole |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reported heights | 62°12′ | 15°12′ | 23°30′ | 38°42′ | 51°18′ |
| Snellius’s conditional calculation | 62°10′48″ | 15°07′36″ | 23°31′36″ | 38°39′12″ | 51°20′48″ |

The summer height falls by 72″ and the winter height by 264″. Half the difference of those changes is 96″. Snellius also reports a concern about the plumb line. A constant offset applied to both heights would cancel from the tilt while changing the inferred pole height. He doubts that even a finely divided instrument could establish the corrected height to half a minute. The 6″ agreement with Tycho’s 23°31′30″ therefore describes two calculated values. [Arithmetic and catalog identifiers](figures/kassel-solstices.csv) · [Other determinations of the tilt](obliquity-history.md)

### Do the other years give the same result?

Of 397 solar altitudes cataloged as readings in the book, 292 belong to the series explicitly described as midday observations. We kept the stated dates and took June 5–17 and December 5–17 as matching windows around the solstice dates used in this series. For each year with both windows we used the highest June and lowest December reading. This gives the largest half-range supported by those samples. It assumes neither a modern date conversion nor a limb correction. Repeated instruments can contribute to the extrema.

| Year | Half-range | With the same two offsets as above |
| --- | ---: | ---: |
| 1561 | 23°32′ | 23°33′36″ |
| 1572 | 23°25′30″ | 23°27′06″ |
| 1573 | 23°28′ | 23°29′36″ |
| 1578 | 23°26′ | 23°27′36″ |
| 1579 | 23°25′30″ | 23°27′06″ |
| 1581 | 23°25′ | 23°26′36″ |

Only six years supply both windows. The discussion dates the two observations behind the 1566 determination to summer 1564 and winter 1565. The noon series ends the year 1565 in August. The same winter height appears in December 1566. The constant correction shifts every estimate equally and leaves the 7′ spread unchanged. Different sampling of the solstices, instruments and atmospheric conditions remain entangled. The series includes early attempts that Snellius expressly qualifies. [All midday heights](figures/kassel-noons.csv) · [Years including missing seasons](figures/kassel-seasons.csv) · [Seasonal arcs and quadrant pairs](instrument-runs.md#kassel-before-and-after-1566)

## The Augsburg instrument

In [*Opera Omnia* X, pp. 19–20](sources.md#thesaurus-observationum), a note on the observations of November 11, 1569 compares distances measured with the instrument with distances on a globe. The edition records that the note and its table were written in the hand of Christianus Severini (Longomontanus). The three excesses follow directly from the printed pairs.

| Pair | Instrument | Globe | Subtract |
| --- | ---: | ---: | ---: |
| Arcturus and Saturn | 29°50′ | 28°37′ | 1°13′ |
| Spica and Arcturus | 34°20′ | 33°02′ | 1°18′ |
| Venus and Mars | 48°10′ | 46°26′ | 1°44′ |

The note adopts 1°50′ at 48° as the basis for a proportional table. For an argument of *a* degrees this gives 6,600 × *a* / 48 arcseconds. Entries 1–50 agree exactly or fall half a second below the rule. Entries 51–60 fall 10″ or 10½″ below it. We retain the printed column. [All 60 arguments and corrections](figures/augsburg-scale.csv)

For small distances the note reports a reversal. At 5°, about 10° and about 20° it calls for **adding** 5′, 4′ and 1′ respectively. The table would **subtract** 11′27″, 22′55″ and 45′50″. [Compare the signed corrections](worksheet-figures.md). The author says the deviations vary even at similar distances. These examples cannot establish a universal switch at 20° or tell us which individual observations already include a correction. The manuscript history also distinguishes a crossed-out predecessor from the surviving table. [Source discussion](historical-findings.md#november-1569-instrument-corrections)

## How repeatable were Bürgi’s Saturn sights?

Snellius identifies Jost Bürgi’s sextant work at Kassel. Of 435 Saturn distances labeled readings or repeats, 407 have that site and instrument. Grouping by the same observing event and named reference star leaves **79 groups with multiple readings**. In 59 groups every entry has an exact value. The median range from lowest to highest is **15″**, with ranges from 0 to 150″. For Regulus alone 12 of 15 groups are complete and their median range is 7½″.

A group can contain repeated reports of a setting. We cannot count independent resets without a statement by the observer. Requiring two numerical cells excludes four complete groups with a statement of equality. The median range then rises to 30″ overall and 15″ for Regulus. Neither the range nor a repeated value establishes the scale of the sextant. [Paired and repeated sights](figures/burgi-saturn.csv) · [Numerical repeats and a check using Mars](instrument-runs.md#which-sextant-readings-were-repeated) · [Mars from two sites](mars-kassel.md)

## Seven minutes near the horizon

Tycho attributes a rapid change in Saturn’s distance from Aldebaran to refraction. The log gives three different quantities at each clock reading. The column heading establishes the distance even though its catalog type is a general angle. [XI, p. 50, November 11, 1586](sources.md#thesaurus-observationum) · [Three groups](figures/saturn-setting.csv)

| Morning clock | Approximate height | Declination | Distance from Aldebaran |
| --- | ---: | ---: | ---: |
| 4h39m | 1° | 8°09′30″ | 36°52′45″ |
| 4h42m | 30′ | 8°09′45″ | 36°50′ |
| 4h46m | 15′ | 8°10′ | 36°47′ |

The distance decreases by 345″ while the declination rises by 30″. If the geometric separation were constant, a refraction explanation would have to supply that entire 345″ change along the line between the two objects. The recorded approximate heights alone cannot separate the contributions of the two directions and the instrument. Compare [Venus and Jupiter at dawn](venus-jupiter-dawn-1590.md).

### Could Arcturus calibrate Mercury?

On February 18, 1591 the observers explicitly turn to Arcturus to investigate Mercury’s refraction. In XII, p. 157, six of seven rows carry heights from 3°20′ through 7°12′. The declination falls from 21°31′30″ to 21°28′ between those endpoints. The adjacent column, which has no separate heading, falls by 4′30″. Across all seven rows the first minus the second ranges from −90″ to +120″.

Nine of the 17 cataloged Mercury heights on that page fall inside the measured range. The edition supplies minutes for four heights given in whole degrees in the catalog. With those minutes, eight fall inside. A note on the lesser quadrant also interrupts the column. [Compare the two readings and the instrument assumptions](worksheet-figures.md). Even in the overlap, assigning one common instrument offset would require identifying the second column and establishing which settings carried over. The separate Regulus check at greater altitude cannot supply the missing low-altitude calibration. [Arcturus columns](figures/arcturus-check.csv) · [Mercury coverage](figures/mercury-heights.csv)

## How long did a clock correction last?

In the lunar work in XI the observers prefer a check at the following noon to a Jupiter sight taken with unsecured armillary rings. They also describe resetting a clock against Regulus. These are reasons to require continuity before extrapolating an offset.

The 19 clock-drift quantities in X and 33 in XI do not carry individual clock identifiers in their instrument fields. On December 2, 1586, XI, pp. 16–17, six reductions of one solar transit give the clock as 180–183 seconds slow. Withhold each reduction and estimate it from the median of the other five. The largest absolute difference is 2 seconds. This tests agreement at one transit. [Clock entries and withheld differences](figures/clock-comparisons.csv) · [Independent crossings](azimuth-clocks.md)

Other headings and instructions identify clocks over elapsed intervals. At Wandsbek in 1598 the observers specify a solar reset and a proportional correction. In 1581 the paired clock columns allow 106 forecasts of the next difference. [Elapsed-time comparisons and the limits of each run](instrument-runs.md)

## Reproduction

Run `python examples/observing_checks.py downloads/tychonides.sqlite --plot` with the [catalog](../resources/catalog/README.md). The [study](../examples/observing_checks.py) uses the [shared record reader](../examples/reading_series.py). The exports retain source IDs, numerical fractions, and blank results where the comparison is incomplete.
