# Can Tycho’s meridian altitudes resolve annual stellar aberration?

Tycho gives 25°08′55″ as the meridian altitude of Spica near the beginning of 1586. His observing logs also give its altitude on other nights, often naming the quadrant. These repeated readings allow a further question. Could the observers have distinguished the small annual displacement in a star’s apparent direction caused by the changing velocity of the observer around the Sun? The expected change in altitude depends on the star and the dates. For the five series examined here, the range actually sampled is **5.7″ to 9.6″**. [Tycho’s Spica calculation, *Progymnasmata*, p. 218](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/) · [The meridian observations and instruments](meridian-stars.md)

**The answer depends on calibration.** With a constant offset for each star and instrument, 41 altitudes give a fitted aberration constant of **64″ ± 31″**. Allowing a common shift each year and a seasonal change in the altitude zero gives **8″ ± 51″**. Its approximate 95% interval runs from −96″ to +113″ and includes both zero and the modern 20.5″ reference. These readings alone cannot distinguish the expected annual displacement from a seasonal change in the measurements.

The first calculation uses modern stellar directions. [Repeat it with historical directions and a solar calendar](#what-could-tychos-own-tables-distinguish) to see why even a small daily change in the instrument could matter.

## Which observations span different seasons?

The meridian study reviewed 432 entries. Of these, 271 are comparable Hven altitudes with an identified star and a known or unique visible culmination. For this test 179 readings identify one qualified instrument, such as the steel quadrant or the new sextant. Generic labels such as “quadrant,” readings pooled across two instruments, and blank instrument fields cannot establish repeated use of one instrument. Each series keeps the same star, named instrument, and upper or lower crossing. [Reviewed entries](../examples/meridian-stars-reviewed.csv) · [The 179 source-linked readings and their seasonal coverage](figures/stellar-aberration-rows.csv)

A series enters the principal fit when at least two dates differ by **90° or more in the Sun’s annual longitude**, using the shorter arc around the year. This prevents dates in the same season of different years from masquerading as seasonal coverage. Every date of a qualifying series enters the fit, independent of its measured altitude. Multiple readings of the same star with the same instrument on one date would receive one combined weight. Here each of the 41 selected readings has its own such combination. They cover 25 distinct dates from 1586 to 1591.

| Star | Instrument | Dates | Largest separation in solar longitude | Range of predicted aberration in altitude |
| --- | --- | ---: | ---: | ---: |
| Regulus | Revolving quadrant | 7 | 138° | 6.1″ |
| Regulus | Mural quadrant | 3 | 129° | 5.9″ |
| Spica | Revolving quadrant | 14 | 138° | 9.6″ |
| Spica | Tychonic quadrant | 5 | 114° | 5.7″ |
| Spica | Steel quadrant | 12 | 132° | 9.6″ |

One example shows the scale. On January 15 and November 8, 1586, the revolving quadrant gives Regulus at 48°03′15″ and 48°04′15″, a rise of 60″. Between those two dates the computed airless altitude without annual aberration falls by 12.0″. Annual aberration at the reference amplitude adds 6.1″ to the change. A comparison of the two readings alone therefore leaves about 66″ unaccounted for. The fit uses all eligible readings and retains both dates. [Tycho’s second observing volume, pp. 94 and 96](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/)

## Separating the shift from the observations

The calculation starts with Hipparcos positions and proper motions, carries each star back to its date, and applies precession and the same four nutation terms used in the meridian study. This yields a reference altitude with annual aberration omitted. The angular change for the modern reference amplitude is then calculated independently by adding the annual observer velocity to the stellar direction before projecting it onto the meridian. Dividing the change in altitude by 20.49552″ gives the dimensionless factor for that star and date. The orbital velocity approximation uses the Sun’s longitude and the mean obliquity of date. A date is evaluated at local noon in the Julian calendar, following the reviewed meridian series. [Hipparcos positions and motions](../examples/stellar-catalog-hipparcos.csv) · [Direction and orbital velocity calculation](../examples/mars_parallax_1587.py)

The measured quantity is the altitude as recorded. We subtract Bennett refraction at that altitude for 10 °C and 1,010 hPa, then subtract the reference altitude without annual aberration. The model fits the resulting residual as a signed constant times the date’s factor, plus the chosen calibration terms. A free offset in each series absorbs a steady stellar position error, a steady error in refraction, or a constant instrument zero. No historical catalog mean or assumed value of the aberration constant is fitted as an observation.

![Fitted aberration constants and approximate date-jackknife intervals under six calibration assumptions](figures/stellar-aberration.png)

| Calibration allowed in addition to a constant for each series | Fitted constant | Approximate 95% interval |
| --- | ---: | ---: |
| None | +64″ | +1″ to +127″ |
| One common shift per year | +40″ | −11″ to +90″ |
| Common annual sine and cosine in altitude zero | −5″ | −111″ to +101″ |
| Year shifts and seasonal altitude zero | +8″ | −96″ to +113″ |
| Year shifts and seasonal fractional change in refraction | +32″ | −293″ to +357″ |
| Separate seasonal altitude zero for each instrument | −40″ | −234″ to +153″ |

Here “seasonal” means a sine and a cosine of solar longitude, with amplitudes estimated from the data. For seasonal refraction each term scales with the calculated refraction, so Spica, near 25° altitude, can move farther than Regulus, near 48°. The coefficients represent possible changes in air or instrument response. The logs supply no nightly pressure and temperature for this fit. Each uncertainty comes from omitting an entire date at a time, including every instrument used that night. The intervals use a Student multiplier on the date-jackknife standard error. Correlated shifts across different nights can still affect them. [Fits, conditional intervals, and results after omitting single dates](figures/stellar-aberration-fits.csv)

With both year shifts and seasonal zero included, only 11% of the original sum of squared within-series aberration factors remains available to measure the constant. Allowing each series its own yearly zero as well as the common seasonal term leaves **less than 1%**. Under that assumption the estimate reverses sign to −443″ ± 169″. A large coefficient in this nearly degenerate fit corresponds to very little change in the measured heights. The historical calibration records in this selection do not specify which of these corrections to apply.

## Checks on the calibration

- **Two instruments, one star, one night.** On November 8, 1586, Regulus stands 75″ lower on the mural quadrant than on the revolving quadrant. On February 25, 1588, the two agree. On March 15, 1589, the mural reading stands 30″ higher. Aberration has the same sign and size in both instruments on each of those nights. For Spica, the revolving-minus-steel differences on nine common dates run from −45″ to +30″. [All 15 instrument pairs](figures/stellar-aberration-instrument-pairs.csv)
- **Separate stars.** With constant offsets, Spica gives +46″ ± 25″ and Regulus +184″ ± 191″. Only seven dates contribute to the Regulus fit. Removing one Regulus date at a time gives values from −32″ to +201″.
- **Shorter seasonal coverage.** Reducing the required solar-longitude separation to 60° admits eight series and 61 readings on 34 dates. The constant-offset fit gives +67″ ± 27″. This checks how the choice of seasonal span affects that particular fit.

Run `python examples/stellar_aberration.py --figure` to regenerate the three numerical tables and figure offline. Add `--catalog downloads/tychonides.sqlite` to verify the 179 candidate readings, their roles, and their page locators against catalog 1.4.10. [Analysis script](../examples/stellar_aberration.py) · [Original observing volumes](sources.md)

The [Greenwich and Paris study for 1859](annual-motion-1859.md)
uses changes in stellar separations to cancel a shared instrument zero
and tests the result at a second observatory.

## What could Tycho’s own tables distinguish?

**A star crosses the meridian at almost the same height each night, but at a different hour.** Regulus crossed at about 1:15 a.m. on January 15 and 6:13 a.m. on November 8, 1586, in local solar time. A quadrant that changed slightly as it cooled overnight could therefore give a regular change *through the year*. These hours are calculated from the stars and Sun. The logs give us no temperature record to tell whether the instrument actually moved.

Take the [two revolving quadrant readings on pp. 94 and 96](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/). Their difference is +60″. With Tycho’s coordinates and precession the expected altitude falls 13.8″ between the dates. Try an annual displacement with a scale of 20″. The fractions that would show up in altitude are −0.318 and −0.017, so the second sight gains just **6.0″** relative to the first. The same air at both heights gives almost exactly the same correction, 53.66″ and 53.63″ by Bennett’s formula.

### Which 41 observations?

The [41 sights of rising Spica](refraction-parallax.md#six-mornings-with-spica) measure how rapidly refraction changes between 4° and 18°. The **41 meridian readings** here are a different set. Regulus stands near 48° and Spica near 25°. Both are above the 20° end of Tycho’s stellar correction. The rule based on his measured Spica bands reverts to his stellar table outside its range. These sights cannot test an extrapolation of those bands.

Across the actual heights recorded for each star, the standard Bennett correction varies by less than 0.08″ for Regulus and 0.24″ for Spica. An offset for each series absorbs almost the whole correction. With those offsets alone the fitted annual scale is +59.48″ with Tycho’s table, the measured bands or no correction, +59.60″ with Flamsteed’s table and +59.61″ with Bennett. The hundredths show the effect of switching tables. The uncertainty is about **29″**.

**Changing the air between dates is a different experiment.** Going from 1,000 hPa at 20 °C to 1,030 hPa at −10 °C adds about 7.6″ to the lift of Regulus and 17.8″ to that of Spica. These are illustrative weather conditions. We lack readings of the air at Hven on those dates.

### How easily could an error imitate an annual shift?

Set the observed heights aside for a moment. Put a 20″ annual pattern on the actual stars and dates. Fit each possible source of error to that pattern alone, always allowing the five series their own starting heights. The last column shows the typical difference left between the two explanations, measured as a root mean square over 41 sights.

| Additional change allowed | Swing from the mean needed for the closest match | Difference left |
| --- | ---: | ---: |
| None | — | 2.85″ |
| One shared seasonal change in the zero | 4.29″ | 1.17″ |
| Seasonal change in the strength of refraction | 5.80% | 0.60″ |
| One shared daily change in the zero | 7.10″ | 0.56″ |
| Daily and seasonal changes together | 8.72″ daily and 2.34″ seasonal | 0.07″ |

So a daily swing of 7.10″ could leave less than a second of arc to distinguish it from this annual pattern. The swings in the table are calculated imitations. They tell us how stable the calibration would have to be, without establishing a cause.

Return to the actual readings and let the annual scale vary freely. With Tycho’s table, a seasonal zero gives +14″ ± 53″, a daily zero gives −177″ ± 116″, and both together give +81″ ± 1,443″. The large swings and uncertainties arise because these possible changes look so much alike on the observed dates. With a shift each year and a seasonal zero, the historical calculation gives **+11″ ± 51″**. Adding the annual pattern changes the scatter only from 15.874″ to 15.865″. These records alone cannot tell which cause predominated. [Bradley’s near-zenith observations](bradley-refraction.md) and [measurements of crossing times as well as heights](annual-air.md) offer different tests.

### Repeat the historical calculation

Keep the same five series and check every identifier against the selection above. Use the [catalog identifications](../examples/stellar-catalog-identifications.csv) as labels, [Tycho’s stellar coordinates](../examples/stellar-catalog-places.csv) from the end of 1600, his 51″ per year in longitude and obliquity 23°31½′. Subtract the expected upper transit altitude (90° minus the adopted Hven pole height 55°54′28.3″ plus the star’s declination) and the chosen refraction from each log reading. The catalog can share observations with the logs. Each series gets a free constant. Errors in the assumed drift could still affect the fit.

Use [Longomontanus’s solar calculation](../examples/longomontanus_sun.py) at noon on each Julian date and the [tangent projected north](bradley-refraction.md#reproduction) as the annual pattern. Its sign and shape specify a hypothesis. No annual correction enters the catalog directions, and no distance or modern stellar position is required. Use sine and cosine of solar longitude for the seasonal terms. For the air trial multiply both by standard Bennett refraction at each star’s calculated transit height. For the daily terms use sine and cosine of the star’s right ascension minus the Sun’s, the approximate solar hour angle at transit. Fit by equal-weight least squares. The ± values are jackknife standard errors from omitting each of the 25 dates in turn.

Run `python examples/tycho_season.py docs/figures/optical` offline. [Calculation](../examples/tycho_season.py) · [41 readings with directions and corrections](figures/optical/tycho-season-rows.csv) · [63 fits with omission ranges and imitation tests](figures/optical/tycho-season-fits.csv)
