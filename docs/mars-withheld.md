# Predicting Mars with one opposition withheld

Longomontanus sets fourteen oppositions beside his theory of Mars and reports that the greatest difference stays almost everywhere within 3′. Could the starting positions inferred from the other campaigns predict the longitudes in a campaign set aside? The first ten oppositions in his table, from 1580 to 1600, overlap Tycho’s observing logs. They supply **65 timed reductions on 55 dates** for this test. At each turn we set aside a whole campaign, fit two starting angles using the other nine, and run the theory at the hours recorded for the missing campaign. [*Astronomia Danica*, Theorics II, pp. 341–363](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [Tycho’s four observing volumes](sources.md#thesaurus-observationum)

Giving each campaign equal weight, the root mean square (RMS) difference in longitude is **9.32′ with the printed starting angles and 9.02′ with the refitted angles**. The signed mean moves from **−3.30′ to −0.29′**. The fixed modern reference gives **2.43′ RMS** at the same hours. Positive differences place the calculated Mars east of the recorded longitude. The small change in the pooled RMS conceals changes of several arcminutes in individual campaigns. [Every withheld prediction and source identifier](figures/mars-withheld-predictions.csv)

## What happened in each campaign?

[Choose an opposition](mars-explorer.html?view=oppositions&model=withheld&quantity=difference) to compare the three predictions at each recorded hour and follow the longitude back to the printed log. The root mean square (RMS) gives a single measure of the size of the differences, giving larger differences more weight.

The observations give ecliptic longitude as seen from Earth. The three rightmost columns compare predictions with the withheld log. The training column gives the RMS after fitting the two angles on the other nine campaigns. All differences are in arcminutes.

| Withheld opposition | Rows | Dates | Training, refitted | Withheld, printed | Withheld, refitted | Withheld, DE441 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1580 | 2 | 2 | 8.31 | 11.85 | 10.01 | 2.86 |
| 1582 | 3 | 3 | 8.25 | 11.88 | 9.92 | 1.76 |
| 1585 | 15 | 9 | 8.65 | 9.36 | 6.14 | 3.27 |
| 1587 | 3 | 3 | 8.76 | 5.19 | 4.29 | 1.67 |
| 1589 | 11 | 9 | 7.97 | 8.32 | 12.34 | 4.28 |
| 1591 | 4 | 4 | 7.69 | 12.92 | 13.98 | 1.89 |
| 1593 | 11 | 9 | 8.85 | 3.59 | 2.36 | 2.04 |
| 1595 | 9 | 9 | 7.77 | 13.26 | 13.19 | 1.00 |
| 1597 | 1 | 1 | 8.81 | 1.51 | 3.62 | 0.31 |
| 1600 | 6 | 6 | 8.76 | 6.69 | 4.34 | 2.69 |

![RMS longitude differences for each withheld campaign, using the printed epochs, refitted epochs, and DE441](figures/mars-withheld-rms.png)

In 1585 the withheld difference falls from 9.36′ to 6.14′. In 1589 it rises from 8.32′ to 12.34′. The 1597 result measures a single date. As a check on how much one campaign contributes, averaging just nine of the ten **already scored** campaigns gives a refitted-minus-printed RMS change from −0.85′ when 1589 is omitted to −0.02′ when 1585 is omitted. This range describes the sensitivity to campaign coverage. The logs provide no independent measurement uncertainty for every reduced longitude. [Fits, training scores, withheld scores, and signed means](figures/mars-withheld-folds.csv)

## Which angles were fitted?

The book starts Mars at mean longitude **39°39′14″** and its apogee at **115°25′20″** at the epoch of Christ. The mean longitude sets Mars’s phase in its orbit. The apogee orients the part of the orbit where its distance from the center is greatest. The study adds one constant correction to each of those two angles and then advances them by the book’s published rates. The two epicycle radii, the solar theory, the equinox correction, and the directed least semidiameter of the annual orb (631,000 parts) retain their printed values. Each longitude is computed through the complete historical construction at its own epoch. [Printed parameters and catalog IDs](../examples/longomontanus-mars-inputs.csv) · [Reconstruction of the theory and its worked examples](longomontanus-mars.md)

The fit minimizes squared differences between calculated and recorded longitude, taking the shorter signed angular difference across 0°. Each training campaign weighs one. Within a campaign, the selected dates share that weight equally, and reductions on the same date share its weight. This keeps alternatives, rounded repetitions, and shared observations together. The RMS for a withheld campaign uses the same rule. The pooled RMS is the square root of the mean of the ten **squared** campaign RMS values.

The adjustment to mean longitude ranges from **+0.56′ to +1.39′** across the ten fits. The apogee adjustment ranges from **+8.08′ to +12.35′**. Both parameters start at their printed values, with an allowed correction of five degrees either way. All ten solutions lie inside those bounds. The two corresponding directions in the weighted fit have full numerical rank in every training set. The ratio of their largest to smallest singular values ranges from 7.6 to 10.1 with both angles in degrees. [Fitted corrections for each campaign](figures/mars-withheld-folds.csv) · [The same fits under each parallax correction](mars-scale-geometry.md#the-fit-under-each-correction)

Longomontanus had already compared his printed construction with oppositions from these years. Historical information from a withheld campaign may therefore enter through the fixed geometry and rates. This experiment measures how two newly fitted angles transfer between campaigns **conditional on that inherited construction**. Most fits use campaigns on both sides of the withheld year. In the 1600 row, the refitted angles come entirely from earlier campaigns. His comparison of about 3′ at opposition concerns the place on the eccentric. The observable here is the nightly longitude from Earth. [Longomontanus’s comparison on the eccentric](longomontanus-mars.md#his-table-of-oppositions)

## Which readings enter?

The starting selection is the 149 reduced or adopted longitudes in the published ±60-day opposition windows. The longitude and instant printed in Longomontanus’s opposition table supply no target value or longitude anchor in a fit. Its dates identify the windows. The final selection uses the following source rules. [Original opposition selection](mars-oppositions.md#inputs-and-reproduction) · [All 84 excluded rows with reasons](figures/mars-withheld-exclusions.csv)

- **1580–1597.** A reduction needs a printed hour that the existing clock rule can interpret. We use the log’s hour of reduction and the Uraniborg meridian convention of the original study. A reduction can combine several sightings. Its calculation epoch can differ from the instrument’s observing time. Clocks, refraction, reference-star positions, and parallax corrections can contribute to the differences. [Dated longitudes and hours](../examples/longomontanus-mars-observations.csv)
- **Calculated oppositions.** Tycho’s logs carry Mars to the instant when its longitude is opposite the mean Sun. For the first nine campaigns we omit every selected row on a date identified as such a calculated crossing in the prior reconstruction. This conservative rule also sets aside observations sharing that date. [Dated opposition calculations](../examples/mars-opposition-reduction-epochs.csv)
- **1593 and 1595.** The collected 1593 positions on vol. XII, p. 291 preserve date and clock conventions that differ from the preceding journal. We omit that page and keep eligible journal reductions. On October 27, 1595, the worksheet prints an apparent longitude and then adds 1′ for parallax. We keep the corrected longitude once. [1593 collected positions, p. 291](https://archive.org/details/operaomniaedidit12brahuoft/page/n304/mode/1up) · [1595 measurements and corrections](mars-1595-measurements.md)
- **1600.** We use the six individual reductions for which the calendar study identified a single printed hour. That study accounts for Bohemian and Frisian calendars, local meridians, a calculated opposition, and four repeated March positions. Four of the retained nights inherit the Gregorian convention of the adjacent Benátky series. The modern reference uses the same six UT instants. [Dates, alternative calendars, and primary readings](mars-1600.md)

The selection applies no cut on the size of a difference from a model. Modern apparent geocentric longitudes come from the existing DE441 caches. The modern values enter only after selection and supply a separate comparison at the stated epochs. [1580–1597 ephemeris](../examples/longomontanus-mars-ephemeris.csv) · [1600 ephemeris](../examples/mars-1600-ephemeris.csv)

## Reproduce the study

From the repository root, the following command verifies the selected and excluded source rows against the released catalog and regenerates the three tables and the plot offline. The data files include the Julian dates, UT instants, exact logged longitudes, catalog identifiers, weights, and individual differences. [Study code](../examples/mars_withheld.py) · [Catalog download](../resources/catalog/README.md#download)

```sh
python examples/mars_withheld.py --catalog downloads/tychonides.sqlite --output docs/figures --figure
```
