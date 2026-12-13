# How long did a clock correction hold?

At Wandsbek on August 6, 1598, Tycho’s observers set their clocks by the Sun, timed a lunar eclipse and checked the clocks again the next afternoon. The log asks the reader to distribute the error proportionally from the evening setting. **Three stellar checks at one instant imply gains of 30, 126 or 270 seconds.** A proportional allowance comes within 11 seconds of one of them. The choice of star matters more here than the choice of clock.

[The solar reset](#the-solar-reset) · [Withholding the next reading](#withholding-the-next-reading) · [Kassel before and after 1566](#kassel-before-and-after-1566) · [Sextant readings](#which-sextant-readings-were-repeated)

![Three stellar time estimates span four minutes at Wandsbek. The tower clock trails the middle clock. In September 1581 the recorded differences sometimes evolve smoothly, but errors in forecasting the next difference vary considerably with the gap.](figures/instrument-runs-clocks.png)

## The solar reset

The clocks had been checked at noon and were corrected again around six in the evening. Near one the following afternoon the middle clock was fast by **11m40s**, the largest by **12m25s**. This gives a nominal interval of 19 hours. The account also specifies a 40′ correction on the iron rings, equivalent to 2m40s of time. That belongs to the meridian reference. Applying it again to the clocks would count it twice. [*Opera Omnia* XIII, pp. 129–130](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-quartus/)

Let *G* be the total gain, *T* the interval from the reset to the next solar check, and *C* the elapsed time **shown on the clock** since six, all in seconds. If the clock was set exactly and gained evenly, the allowance to subtract is *CG / (T + G)*. Both lower clocks showed 9h09m30s at the three stellar observations. The allowances are 115.2 seconds on the middle clock and 122.5 seconds on the largest. The three corresponding times in the log give the following test. Positive differences mean the clock still reads late in the sequence of hours, ahead of the stellar time.

| Stellar reference | Time from the star | With no gain after setting | After proportional correction, middle | After proportional correction, largest |
| --- | ---: | ---: | ---: | ---: |
| Root of the tail of Ursa Major | 9h05m00s | +270 s | +154.8 s | +147.5 s |
| Vulture | 9h07m24s | +126 s | +10.8 s | +3.5 s |
| Elbow of Antinous | 9h09m00s | +30 s | −85.2 s | −92.5 s |

None of these stellar times entered the solar interpolation. Their 240-second spread reflects the disagreement of the three reductions. They share an epoch and the stellar methods do not all use the same instrument. The solar endpoints are approximate and the iron rings also served in checks of time. This comparison cannot distinguish a change in clock rate from error in the stellar reductions. [All six comparisons](figures/instrument-runs-stars.csv)

At five successive comparisons the largest clock was 20, 5, 60, 0 and 55 seconds ahead of the middle one. The small clock in the tower was **350 to 570 seconds behind** the middle clock. It lacks a separate gain at the next solar check. The table begins at the reported emergence sight, keeping it separate from the adopted contact. At sunset the three clocks below had timed different parts of the Sun. Those contacts cannot serve as simultaneous comparisons. [Three clocks and five checks](figures/instrument-runs-wandsbek.csv)

## Withholding the next reading

In September 1581 the observers entered two clock readings beside individual star sights. The headings identify the greatest and middle clocks or the middle and iron clocks. In a single row, subtract the second clock from the first. This removes the need for a computed stellar time but leaves open which clock contributed the change. [*Opera Omnia* X, pp. 110–115](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-primus/)

The selection covers the fully expressed pairs from September 6 through 26. On September 6 the greatest clock started **17 seconds ahead** of the middle clock and finished **210 seconds behind** it over 4h31m12s on the middle clock. The next noon’s reported errors belong to a separate check. We never carry an evening trend through a noon or across dates.

Within a continuous pair of columns we treat the settings as unchanged until a break. This assumption is weaker than the explicit instruction at Wandsbek. We split the sequence when a clock changes, a day figure is missing or the order reverses on September 7. We preserve the September 20 observations separately because the observer cautions against relying on them. Of 150 paired rows, 14 segments support a test after two earlier readings. For each successive check we hide the new **difference** and use the second clock to measure the elapsed time.

* **Constant offset** carries the last measured difference forward.
* **Changing offset** fits a straight line through the last check, minimizing the sum of squared differences at all earlier checks in that segment. It projects the change over the gap to the withheld reading.

| Gap on the second clock | Checks | Median absolute error, constant | Median absolute error, changing | Changing closer |
| --- | ---: | ---: | ---: | ---: |
| Under 10 minutes | 34 | 9.0 s | 8.9 s | 14 |
| 10 to under 20 minutes | 42 | 17.5 s | 12.2 s | 23 |
| At least 20 minutes | 30 | 17.0 s | 18.5 s | 12 |
| All | 106 | 15.0 s | 12.5 s | 49 |

The changing estimate has a smaller overall median error, yet it comes closer on only 49 checks. Its largest miss is 101.9 seconds, compared with 82 for carrying the last difference. Consecutive forecasts share earlier checks. The gap groups describe this sample and give no universal expiry time for a correction. [Individual forecasts](figures/instrument-runs-clocks.csv) · [Segments, gaps and exclusions](figures/instrument-runs-segments.csv)

### When a rate cannot be recovered

In XI, p. 252, the greater clock reads 12h42⅓m at noon. The accompanying statement gives a gain of 42½ minutes, ten seconds more. From a setting at 9½ to noon one would count 2½ hours, while the text gives an interval of 3½ without a unit. In XII, p. 48, the clock is four minutes fast and the observers take out two small balls without moving the hands. A continuous dial reading can conceal a change to the mechanism. The [boundary cases](figures/instrument-runs-boundaries.csv) also retain a later addition in X with missing hours. [The observing volumes](sources.md#thesaurus-observationum) · [Agreement at one noon](observing-checks.md#how-long-did-a-clock-correction-last)

## Kassel before and after 1566

Snellius attributes the 23°30′ determination reported for 1566 to a 62°12′ summer height in **1564** and a 15°12′ winter height in **1565**. The midday series includes June 11, 1564 at 62°12′. Its 1565 entries end in August. A 15°12′ reading appears on December 13, **1566**. Agreement in the angle alone cannot establish that this is the winter observation cited in the discussion. [*Observationes Hassiacae*, pp. 2–3 and 86–88](https://arsastronomica.com/works/willebrord-snellius-observationes-hassiacae/)

![Seasonal heights at Kassel around 1566. Only 1561 supplies both seasons before the report. The prose pair appears as open diamonds. Five days allow instrument comparisons, and repeated numerical Saturn readings span zero to 150 arcseconds.](figures/instrument-runs-kassel.png)

Keep the [same June and December windows](observing-checks.md#the-two-solstices), days 5–17 inclusive. Subtract the lowest December reading from the highest June reading in each year. Applying Snellius’s two fixed offsets subtracts 72″ from summer and 264″ from winter, adding 3′12″ to each arc. The inferred tilt changes by half that amount.

| Relation to the report | Year or source | Seasonal arc | With fixed offsets |
| --- | --- | ---: | ---: |
| Before | 1561 | 47°04′ | 47°07′12″ |
| Reported in 1566 | 1564–65 pair in the discussion | 47°00′ | 47°03′12″ |
| After | 1572 | 46°51′ | 46°54′12″ |
| After | 1573 | 46°56′ | 46°59′12″ |
| After | 1578 | 46°52′ | 46°55′12″ |
| After | 1579 | 46°51′ | 46°54′12″ |
| After | 1581 | 46°50′ | 46°53′12″ |

There is just one earlier paired year, and the five later arcs fall 8′ to 14′ below it. The same offsets preserve those differences. The midday series gives 62°11′ as the June high in 1567, 1570 and 1579, the three years Snellius singles out in discussing a plumb-line error. Sparse dates, weather and changes of instrument prevent assigning the differences to a single cause. [All years and the separate prose comparison](figures/instrument-runs-seasons.csv)

The [inventory of solar heights](figures/instrument-runs-solar.csv) keeps 397 readings apart from 204 historical inputs. Of the readings, 292 belong to the early midday series, 18 to a later selection of Bürgi’s meridian heights on pp. 112–113 and 87 to other material. Of the inputs, 186 belong to the lookup table on p. 49. No early noon pair is identified as upper and lower limbs. The repeated readings below compare **quadrants**. Headings about instrument adjustments are retained separately from corrections to a numerical value.

* On June 11 and 12, 1569 the larger quadrant exceeds the smaller by 2′ both times.
* On January 2, 1573 the larger gives 1′ less. On June 12, 1574 it gives 1′ more.
* On December 14, 1581 the unnamed instrument gives 1′ more than the smaller quadrant. Assigning that first value to the larger instrument would go beyond the entry.

[Five pairs with their catalog identifiers](figures/instrument-runs-quadrants.csv) · [Quadrant labels on pp. 5, 8, 9 and 13](https://books.arsastronomica.com/Willebrord_Snellius_Observationes_Hassiacae.pdf)

## Which sextant readings were repeated?

The [first comparison](observing-checks.md#how-repeatable-were-bürgis-saturn-sights) included reports of equality when their numerical value was established. Of 435 Saturn entries, 407 belong to Bürgi’s Kassel sextant series. Five express equality with a previous value, four with an exact numerical antecedent. Another entry on p. 46 reports two further equal readings without supplying two additional numbers. No separate setting is inferred from an equality.

Requiring at least two numerical cells and complete values leaves **55 groups** with the same event and reference star. Their median range is **30″**. Of these groups 22 give zero range, even with the equality reports removed. For Regulus, 11 such groups have a median range of 15″. Repeated numbers may come from readings of the same setting. The entries do not document enough independent resets to estimate the scatter of resetting the sextant. [All Saturn groups and exclusions](figures/instrument-runs-saturn.csv)

A separate check on August 22, 1593 explicitly asks about the sextant. With Mars between a star in Cetus and one in Aquarius, the two distances add to 19°43′ + 22°52′ = 42°35′. The direct distance between the stars is 42°36¼′. The sum falls short by **75″**. For simultaneous directions an exact sum would require Mars on the shorter arc. The shortfall conflicts even with the triangle inequality under that assumption. A common multiplicative scale factor would preserve an exact sum and cannot be estimated from this comparison. [Three distances, p. 35](figures/instrument-runs-closure.csv) · [Bürgi’s account](https://arsastronomica.com/works/willebrord-snellius-observationes-hassiacae/)

## Reproduction

Run `python examples/instrument_runs.py downloads/tychonides.sqlite --plot` with the [catalog](../resources/catalog/README.md). The [calculation](../examples/instrument_runs.py) uses [ordered clock identifiers](../examples/instrument_runs_pairs.csv) to recover the column order and verifies that each pair belongs to one sight. The Wandsbek rows use the headings to supply time units for bare figures. The next solar check contains two occurrences of 40, one angular and one temporal. Its full set of identifiers accompanies both clock gains. Decimal places describe the arithmetic precision only.
