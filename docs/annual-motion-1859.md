# Could Greenwich and Paris recover annual aberration in 1859?

Robert Main wanted to understand why γ Draconis gave a smaller annual displacement than other determinations. His telescope at Greenwich placed the star close to the zenith, where refraction is small. Can its motion be recovered without first putting annual aberration into the reference stars used to set a clock or a circle?

**Both observatories recorded changes in stellar separations consistent with annual aberration.** A comparison that bypasses their adopted clock corrections and the Paris stellar collimations gives four estimates between **19.92″ and 21.98″**. Using the scale measured at one observatory reduces the median prediction error at the other in all four tests. Removing Spica leaves the result substantially intact.

**A fully independent determination remains inconclusive.** Spica was a reference star for both clocks and the Paris circle. Comparing changes in the separation of two stars cancels a common clock or circle offset. The records leave some uncertainty about which stars shared a clock correction and how the rate changed between transits. We also refined the comparison after large discrepancies drove the [first Paris circle estimate](#the-first-fit-and-why-it-needed-a-second-test) to 123.01″.

[Historical question and earlier work](aberration-1859.md) · [Inventory](observatories-1859.md) · [Monthly coverage](figures/annual-motion-1859-coverage.csv) · [Calculation](../examples/aberration_1859.py) · [Numerical results](figures/annual-motion-1859.csv)

## What Main's telescope measured

Only observations printed under **1859** enter the fits at either site. By then changes to the mercury support and ventilation had reduced the difficulties of earlier Greenwich years. Airy dates the move of the tube to November 1855 and Main gives 1856. Their descriptions agree about the disturbance and the suspension. The earlier instrument history matters for understanding the method. Main's eight-year solution shares these observations and adds no independent evidence here. [Airy, pp. xv–xvi](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=15) · [Main, pp. 169–172](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M)

The same star also passed low in the north. The [two Transit Circle passages of December 21](refraction-checks.md#one-star-seen-twice) give a separate check on refraction. Their angles from the zenith imply 250.79″ of combined lift. Greenwich’s reductions account for 248.60″. These circle readings are separate from Main’s zenith tube observations.

### Reversing the instrument

Airy calibrated the micrometers against timed passages across wires, converting time to angle using the star's polar distance. That introduces an angular scale and an adopted direction. A fixed scale error changes the inferred amplitude. It cannot, by itself, make a constant separation oscillate.

For each setting we reconstructed the sum of equivalents in arcseconds from the two screw readings and the level. With A and B in turns, the working expression is

> 16.78 × (A + B − 80) + 0.00646 × (level₁ + level₂) + the wire interval.

The interval is 217.738″ for wire 16 and zero for wire 15. The 80-turn origin cancels in differences. Airy determined an instrumental constant from half-sums of reversed settings. For the two orientations the apparent distances are the left sum minus the constant and the constant minus the right sum. **Half the difference of the sums eliminates the common instrumental constant** even if it changes between dates. A changing wire interval, a reversal-dependent error or a change of the local vertical can survive. We never use the last column reduced to mean place. [Airy, pp. lxxxviii–xc](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=88)

- The 162 settings give 78 pairs and six single settings. Only the pairs support this cancellation. Of the 162 reconstructed sums, 159 agree within 0.05″. The differences on May 5, left, and July 9, right, are about +167.80″ and +217.74″. The single setting on August 12 differs by −0.067″, almost all of it in the level term. These remain unresolved. We kept the printed results and ran a second calculation on the 76 pairs with both sums reproduced.
- On March 8 and June 16 the sums reproduce within 0.005″. The [differences between Main and the two published settings](observatories-1859.md#how-does-mains-table-relate-to-the-greenwich-settings) therefore survive this check.
- With a free parallax coefficient the 78 pair means give **20.027″**, as do the 76 independently reconstructed pairs to three decimals. We used the rounded 1859 Greenwich direction of 268.3° right ascension and +51.5° declination. The right-minus-left difference gives −0.270″ on the same projected pattern. This is a diagnostic of asymmetry. An error common to both apparent distances could still survive.

### Following the calculation through the tables

[Main's earlier memoir, pp. 152–153](https://articles.adsabs.harvard.edu/pdf/1856MmRAS..24..147M#page=6) explains his grouping, precession, proper motion, solar and lunar nutation, annual aberration and parallax. [His later calculation](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M#page=4) updates the mean distance for the site, uses 106.36″ at the start of 1859, adjusts the phase for precession and assumes a circular orbit for parallax. His starting scale of 20.4″ is adjustable.

For groups 89–106, solve the printed equations with weight equal to the number of observations. If the equation is *v + ax + by = d*, the absolute scale multiplies *a* and the right side becomes *d + 20.4a*. Re-expressing the same equations around 0″, 20.4″ or 40″ gives the same answer. This algebra checks the fit. The separate reconstruction from settings tests its inputs.

| 1859 calculation | Scale with parallax free | Parallax coefficient | Scale with parallax fixed at zero |
| --- | ---: | ---: | ---: |
| Main's printed Table IV, 18 equations | 19.993″ | +0.239″ | 20.007″ |
| Formula applied to Table II | 19.975″ | +0.366″ | 19.996″ |
| Formula applied to Table I means | 19.986″ | +0.257″ | 20.000″ |
| Formula applied to grouped Greenwich pairs | 19.987″ | +0.247″ | 20.001″ |
| Individual Greenwich pairs, modern geometry | 20.027″ | +0.241″ | 20.041″ |

The formula rows evaluate the trigonometric terms directly at Main's printed arguments. They approximate the table interpolation. We used his earlier factor 0.96588 with the revised phase of 1°23′ and the unadjusted nutation terms. The annual steps on p. 172 suggest about −0.64″ per year. The printed precession and proper motion there sum literally to −1.001″ per year. Taking that sum instead gives 20.096″ from the Table I means. We preserve the distinction. The fitted parallax coefficients absorb other seasonal effects and do not establish the distance to the star.

**Group 96 gives a check on which mean reached the equation.** The six daily figures average 102.0483″. Table II gives 102.85″. Table IV gives +1.34″ on the right. The reconstructed right side differs from this by +0.008″ using the daily figures and +0.809″ using Table II. Every other group's discrepancy using Table II is below 0.04″. This favors the daily mean as the basis of the equation. It does not establish where the discrepancy arose. Applying a further −0.80″ to Table IV would count it twice. [Table I, p. 177](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M#page=9) · [Table II, p. 182](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M#page=14) · [Table IV, p. 188](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M#page=20)

Allow a free sine and cosine of solar longitude alongside the offset and parallax in the daily fit. Only **0.039%** of the centered aberration factor's length survives. The fitted scale then moves to about −84″. This instability is the reason to look for the different motions of several stars. A one-star displacement alone leaves a seasonal ambiguity.

## Why Spica is a difficult test

The six overlapping months contain 121 entries in the four plain-name series. A transit and a circle reading can describe the same passage. The months do not identify simultaneous observations.

| 1859 | Greenwich transit | Greenwich circle | Paris transit | Paris circle |
| --- | ---: | ---: | ---: | ---: |
| May | 10 | 4 | 7 | 4 |
| June | 7 | 4 | 5 | 3 |
| July | 3 | 2 | 12 | 3 |
| August | 2 | 2 | 7 | 3 |
| November | 5 | 5 | 8 | 2 |
| December | 8 | 7 | 7 | 1 |
| Total | 35 | 24 | 46 | 16 |

### Greenwich transit clock

[Airy, pp. xxi–xxxiv](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=21), describes the galvanic wires, collimation with diurnal aberration, level, azimuth, observer differences and clock reduction. He used Nautical Almanac stars and 83 additional clock stars. The Greenwich 1850 catalog, supplements, precessions and proper motions supplied mean places. The reductions to the observing day used day and star constants. Polaris and other near-pole entries also served adjustment checks.

Spica appears in the clock-star table on p. xxxii. In all 42 plain-label transits the tabular seconds minus corrected transit reproduce its individual clock error modulo one minute. All 35 in the six months have this comparison. Only 27 of those rows supply an apparent right ascension. On the 36 dates in the year with nine usable wires, applying the signed intervals divided by cos δ reproduces the central time within 0.014 second of time.

Airy grouped clock stars by observer and bars across column 19, formed a mean error at the mean hour, allowed for personal equation relative to Dunkin, then used neighboring groups to guide the adopted rate. A rate applied back to sidereal zero gives an error shared by several transits. Thus dependence can cross an observing date. The catalog has 170 adopted zero-hour entries and 87 rates in that column. The May 4 editorial proposal stays separate.

On May 5 the printed Spica central time is 13h 17m 04.31s. The corrected seconds are 04.06s and Spica supplies 44.75s of clock error. The apparent place implies an applied correction of 44.72s, consistent with 44.50s at zero and about 0.40s per day. Dropping Spica from a simple average of seven same-date, same-observer comparisons changes it by −0.013s. That calculation illustrates leverage. The exact bars, neighboring rate choices and personal corrections cannot be uniquely reconstructed from the numerical fields alone.

### Greenwich circle

[Airy, pp. xlvii–lix](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=47), describes a different route. Direct and reflected observations at the same transit determine the zenith point together with the reflected horizontal wire at nadir. Each star determination has three times the weight of a nadir determination. Airy generally grouped up to about two weeks. The same star can therefore contribute to the zero, but its actual direction cancels in ideal reflection geometry. No tabular stellar distance is needed for this step.

For all 27 Spica dates we unwrapped the six microscope fractions about A, applied the printed run correction, the 29.602″ telescope screw, division and flexure at pointer 62°, wire inclination and curvature. The reconstructed seconds agree within **0.017″**. The dated zenith correction reproduces the apparent south zenith distance modulo 60″. Adding refraction and the assumed colatitude 38°31′22″ reproduces all 27 polar distances. The omitted pointer prevents a wholly independent reconstruction of the leading fields. Temperature, pressure, the modified Bessel refraction tables, flexure, changes in gravity direction and non-simultaneous settings remain possible errors.

### Paris meridian telescope

The [1859 introduction](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047) assigns the observations and instrumental constants to Villarceau and the reductions to Serret. It refers back to [Villarceau's method](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1109) and [Le Verrier's reduction](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1110). Those earlier volumes supply methods only.

- The axis levels, direct and reversed positions, fixed and movable wires, meridian mark, upper and lower Polaris transits, and an approximate clock from equatorial stars enter the instrumental solution. [Villarceau, p. 35](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1109?pageId=T1_35), explicitly describes the use of Struve's aberration coefficient for Polaris and expects small annual errors to average away. [Paris XV, pp. 3–5](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047?pageId=T1_3), starts from the Nautical Almanac position of Polaris.
- The [observed passage](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1052) is a mean in observatory clock time. The corrected passage includes instrumental, observer and **diurnal** terms. The personal equations themselves use clock-star comparisons. The calculated apparent positions use almanac places with constant amendments or daily formulas. [Paris XV, pp. 15–18](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047?pageId=T1_16), reports revisions to 55 right ascensions and no second iteration of the clock solution in 1859.
- Calculated minus corrected passage supplied individual clock corrections. Means for groups of a few hours and the rate between them supplied adopted corrections. With fewer than four fundamental stars, the authors withheld their resulting right ascensions. [Le Verrier, p. 103](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1110?pageId=T1_103) · [Paris XV, p. 17](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047?pageId=T1_17)

L’Épi supplied 58 individual corrections in 60 transits. All 58 reproduce from the printed seconds. The 36 adopted corrections reproduce all 36 corresponding right ascensions. The six months contain 45 individual and 26 adopted corrections. Spica's reduced coordinates cannot be treated as predictions made without Spica.

### Paris Gambey circle

[Paris XV, pp. 22–25](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047?pageId=T1_22), gives the temperature, microscope subset, time from transit, inclination and wire corrections and Caillet refraction. The observers calculated individual collimations using apparent polar distances of fundamental stars, including revisions to 65 adopted distances. They averaged upper passages over intervals chosen with the aid of nadir readings and temperature. Sparse groups could use the nadir and an assumed latitude of 48°50′11.8″. As with the clock, they withheld fundamental-star results for groups of fewer than four.

The [Gambey register](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054) gives apparent polar distance as mean collimation plus signed refraction minus corrected reading. All 20 Spica readings supply individual collimations and 16 have resulting polar distances. The six months contain 16 and 12 respectively. On May 13 the individual seconds are 52.0″. The published result implies a mean of 52.4″. Individual and adopted collimation are different quantities.

**Shared dependencies matter.** [Le Verrier, p. 91](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1110?pageId=T1_91), names Greenwich catalogs among the sources of the Paris provisional system. Both sites used the Nautical Almanac. At Greenwich the assumed Spica right ascension is 13h 17m 46.130s and at Paris 13h 17m 46.116s. The annual changes tabulated for its polar distance are both 18.95″. Similarity alone cannot establish a copy. The documented ancestry rules out counting the two published reference systems as independent confirmations.

### How much could Spica contribute to its own calibration?

For a limited check, average the individual clock errors or collimations for the same date, observer and position. Unwrap the seconds around Spica’s value. Compare the result with the average after removing Spica. Even the candidate lists overlap between sites. Arcturus appears among Spica’s possible clock companions eight times at Greenwich and thirteen at Paris in the six months.

| Six-month comparison | Dates with another candidate and a Spica value | Median absolute change | Largest absolute change |
| --- | ---: | ---: | ---: |
| Greenwich clock | 31 | 0.023 s | 0.212 s |
| Paris clock | 39 | 0.023 s | 0.178 s |
| Paris circle | 14 | 0.052″ | 0.650″ |

These are changes in simple candidate means. For example, on May 13 at Paris the four other candidates are δ Coupe, ε Corbeau, β Lion and ρ Bouvier. Removing Spica changes this mean by only 0.005″, yet the adopted value differs from Spica by 0.4″. The observatory could group across observers or dates, choose different stars or apply other corrections. The candidate means cannot stand in for the adopted calibration.

| Path from reading to result | Use in this experiment |
| --- | --- |
| Reversed tube settings → apparent north distance → Main's groups | Reversal cancels a common constant. Mean places and Main's residuals supply historical checks. |
| Wire times → passage → instrument and observer corrections → stellar clock → apparent right ascension | Compare passages before the last two stages. Check the corrected and published alternatives separately. |
| Greenwich microscopes → circle → geometric zero → refraction → polar distance | Compare the pre-mean distances and repeat with apparent zenith distance alone. |
| Paris microscopes → reading → corrected reading → fundamental-star collimation → polar distance | Compare the negative reading with signed refraction before adding collimation. Repeat without refraction. |
| Published apparent places → mean places → revised catalogs | Exclude from the measured changes. Only coarse fixed directions use polar distances, with a separate check that omits them. |

## What changes when several stars are observed together?

Suppose two stars, A and B, pass on one date and again on another. Measure their separation on each date, then take the change. A common clock error or a common circle zero drops out on each date. The constant positions of both stars drop out between dates. A fixed annual correction added to the zero by reference stars also drops out. A changing clock rate during the interval, an error that depends on direction or a change of observer between the stars can survive. Subtracting simultaneous positions of **one** star at Greenwich and Paris would cancel the astronomical effect itself.

### Selection and geometry

The [verified selection](catalog-record-audits.md#the-1859-registers) comes from the current Tychonides release. The audit of 65 flagged fields on 25 pages established a limited source check. The numerical experiment also requires dates, identity, observing mode and calibration history.

1. Start with the [16 plain labels](observatories-1859.md) and extend within each site to literal Greek-letter designations with a constellation name. Require corresponding transit and circle information for direction. No additional cross-site identities are inferred. Exclude decorated, reflected and lower passages, missing observers, mixed rows and unresolved required fields. Omit repeated entries for the same label, series and date rather than assign them extra weight. For example, β Verseau occurs twice on December 8 on [p. 282](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_282) and [p. 283](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_283). Neither entry is reassigned. Retain the Paris errata separately. The six numerical errata concern clock or right ascension fields outside the early readings and nadir entries. We use no adopted Paris stellar collimations.
2. Use a fixed rough direction from the median transit and polar distance, rounded to 0.1°. Restrict declination to −20° through +65° to limit low-altitude and polar geometry. Require at least 90° between solar longitudes along the shorter arc in each series. This leaves 13 of the original 16 in all four. Antares and Fomalhaut fall south of the declination limit. The Greenwich meridian observations of γ Draconis span only 55° in transit and 57° on the circle. The [coverage table](figures/annual-motion-1859-coverage.csv) gives monthly counts after the field and direction checks, the maximum span in degrees and the result of the 90° test. Additional labels rely on consistent use within a register and remain subject to identification errors.
3. Estimate the upper transit in the local astronomical day starting at mean noon, with Paris 2.337° east of Greenwich. Use local sidereal time, an approximate sidereal rate and the nearest hour for the velocity and rotation. These are reconstructed epochs. Shifting them all by ±12 hours changes the four pair estimates by at most 0.08″.
4. Rotate a fixed direction from the true equator and equinox at the start of 1859 to the observing date for precession and nutation. Separately project Earth's barycentric velocity on the tangent increasing in right ascension or polar distance. North zenith distance near the zenith uses the opposite sign to polar distance. Astronomy Engine supplies rotations and Earth states. No stellar apparent-place routine supplies the signal. No parallax, stellar proper motion or external polar-motion series is imposed. The first two have separate fitted sensitivity tests. Diurnal aberration at the same upper transit is effectively a constant per star and site.

### The first fit and why it needed a second test

We first fitted each passage once, with a free offset per star and per session. A session here means a printed date, observer and instrument position within a series. This is a reproducible proxy for short-term stability. It does not recover every historical calibration group. Clock offsets enter eastward angle with a factor of cos δ. The fit removes those offsets by linear projection and estimates a signed scale from the remaining variation.

| One reading per event | Rows | Stars | Independent linear contrasts | Free scale | With annual zero | With session drift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenwich transit | 1,528 | 143 | 872 | 18.68″ | 18.75″ | 19.40″ |
| Paris transit | 2,336 | 119 | 1,771 | 20.63″ | 20.59″ | 22.61″ |
| Greenwich circle | 732 | 107 | 354 | 20.67″ | 20.70″ | 20.43″ |
| Paris circle | 958 | 91 | 542 | 123.01″ | 136.43″ | 36.21″ |

The dimensions count linear constraints after removing nuisance terms. They do not measure independent errors. The standard fit retains 47%, 30%, 35% and 34% respectively of the length of the centered projected velocity. A free sine and cosine evaluated at the individual transit times add little to a separate zero for each session. For the Greenwich circle, fitting a separate motion per star gives 20.66″, fitting parallax gives 20.60″ and allowing a separate refraction coefficient per session gives 20.63″.

**Two failures limit this fit.** At Paris on March 5 the adopted clock correction changes from +6.84s to −53.16s between β Taureau and δ Orion. A single continuous clock offset cannot describe that group. Large whole-field discrepancies affect the Paris circle. For example, the printed ω Poissons reading on [November 12, p. 270](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_270) gives 342°16′17.9″, while the other columns imply a polar collimation about 10° from the heading. The original reading stays in the experiment. Its influence on an ordinary squared-error calculation is enormous.

### Comparing repeated pairs

We therefore also formed every two-date comparison of stars observed together within each session. We made this choice after examining the first fits. For transits, difference the times before converting to angular units and take the change modulo one minute, centered at zero. This assumes the change in separation is within half a minute of time and leaves a possible alias for a larger error. Multiply by 15 and the harmonic scaling factor √[2 / (sec² δ₁ + sec² δ₂)] to put both stars on a common angular scale. Apply the identical linear projection to the predicted changes. For circles, use angular differences directly.

Fit the signed slope with Huber loss, quadratic to 5″ and linear beyond. This limits the influence of large errors without replacing readings. A common zero, including a seasonal zero constant within each session, cancels exactly. Consequently the zero-signal and seasonal-zero predictions coincide here, as do the two free-scale predictions. Continuous changes within sessions are a separate limitation.

![Four 1859 estimates with resampling intervals and median absolute prediction errors using the other observatory's scale or zero.](figures/annual-motion-1859.png)

| Series | Stars contributing | Readings | Changes of separation | Slope in ″ per km/s | Scale and 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich transit | 137 | 1,202 | 1,490 | 0.738 | 21.98″ [19.78, 24.06] |
| Paris transit | 118 | 2,243 | 23,653 | 0.669 | 19.92″ [19.13, 21.00] |
| Greenwich circle | 95 | 484 | 423 | 0.670 | 19.97″ [18.48, 21.11] |
| Paris circle | 86 | 789 | 1,854 | 0.697 | 20.77″ [19.27, 22.49] |

The slope multiplied by 29.7889 km/s gives the reported angle. The [conventional 20.49552″](aberration-1859.md#how-large-a-shift-could-main-have-seen) is a comparison. Negative and zero slopes were allowed throughout.

Pairs reuse observations. The intervals use 999 resamples of 26 consecutive calendar blocks, each 14 days except for a final 15 days. Each draw keeps whole sessions, counts a link within a block once per copy and weights links between blocks by the product of their multiplicities. Drawing the same blocks at both sites gives Greenwich minus Paris of **+2.07″ [−0.26, +4.33]** in transit and **−0.80″ [−2.77, +1.01]** on the circles. These intervals describe calendar sampling under the chosen reduction. They do not cover every possible shared catalog, instrument or identification error.

| Change in selection or treatment | Greenwich transit | Paris transit | Greenwich circle | Paris circle |
| --- | ---: | ---: | ---: | ---: |
| Spica with other stars, both dates in the six months | 19.10″ | 21.10″ | 20.36″ | 26.56″ |
| Exclude Spica | 22.13″ | 19.81″ | 19.81″ | 20.33″ |
| Only the 13 common inventory stars | 18.25″ | 21.39″ | 19.74″ | 21.35″ |
| At most three hours apart on both dates | 21.68″ | 19.40″ | 19.98″ | 21.11″ |
| Equal total weight per distinct pair | 21.80″ | 19.99″ | 20.43″ | 20.68″ |
| 60° / 120° minimum span | 21.95 / 21.88″ | 19.91 / 19.91″ | 19.93 / 20.08″ | 20.82 / 21.19″ |
| Earlier directions and no refraction | 21.98″ | 19.91″ | 21.63″ | 21.37″ |
| Ordinary least squares on repeated pairs | 21.60″ | 20.42″ | 19.85″ | 186.07″ |

The Spica comparisons use 82, 546, 34 and 27 changes respectively. The 95% ranges are 16.37–22.25″, 15.04–32.73″, 16.66–24.20″ and 19.95–39.91″. Two Greenwich circle resamples and seven Paris circle resamples lack information for a slope. A month of common coverage does not ensure useful separation in projected velocity.

For the earlier-direction check we held the sample fixed, estimated declination from Greenwich apparent zenith distance or the Paris circle with a fixed 56°09′ origin modulo one turn, and omitted both refraction and stellar polar distances. Availability of published positions still affects the original selection. On the 691 Greenwich comparisons with all nine wires, recomputing central times changes 22.881″ to 22.875″. Using instrument-corrected transits instead of observed times shifts the full Greenwich result to 21.00″ and Paris to 20.47″. Observer and instrument terms can matter at the arcsecond level.

Changing the Huber transition from 2″ to 10″ gives 20.55″ to 21.42″ on the Paris circle. Omitting the entire ω Poissons series gives 20.73″. Varying the included refraction by 2% changes either circle estimate by under 0.03″. These are sensitivity checks, with no claim to have resolved individual printed discrepancies.

### How much changes during reduction?

Restrict each series to the same four readings at every stage of a comparison. Each column gives the fitted scale from those comparisons. The first stage uses the passage in clock time or the negative Paris reading with refraction. The next applies the printed instrument and observer terms where supplied. The final stage uses the published apparent coordinates.

| Series | Matched comparisons | Before correction | Corrected | Published |
| --- | ---: | ---: | ---: | ---: |
| Greenwich transit | 984 | 22.06″ | 21.08″ | 20.22″ |
| Paris transit | 21,420 | 19.67″ | 20.30″ | 20.15″ |
| Paris circle | 1,710 | 20.79″ | 20.35″ | 20.68″ |

At Greenwich the transit scale moves by 1.84″ from first to last. A clock correction identical for the two stars on each date would leave their separation unchanged. Rate, group boundaries and other star-dependent corrections can alter it. The Greenwich circle uses the same published polar distance throughout this comparison. Its separate check with the apparent zenith distance is shown above.

### What if the clock changes between the stars?

Three stars observed together on two dates allow a stronger test. Order the stars by name and call their estimated transit times *a*, *b* and *c*. Weight the three measurements in native units by *b − c*, *c − a* and *a − b*. The weights sum to zero and so does their product summed against transit time. A different offset and linear drift on each date therefore cancel. The same construction works for a circle zero drifting with time.

We required the same modeled time intervals on both dates, then took the change in this combination. For transits we first took the two changes relative to the first star modulo a minute. We normalized the weights to give the same variance as a two-star difference under equal angular reading errors. The fit and calendar resampling follow the repeated pairs.

| Series | Repeated triples | Scale and 95% interval |
| --- | ---: | ---: |
| Greenwich transit | 210 | 23.27″ [14.38, 32.24] |
| Paris transit | 15,221 | 22.16″ [18.31, 26.00] |
| Greenwich circle | 69 | 20.78″ [16.07, 29.95] |
| Paris circle | 696 | 22.49″ [17.60, 33.70] |

All four retain information about the scale, with appreciably wider intervals. The Greenwich circle interval uses 997 of 999 resamples because two lack a measurable slope. The triples reuse many of the same readings as the pairs. Changes of rate during a session, unrecorded clock adjustments and errors in the modeled time intervals remain possible.

## Could one observatory predict the other?

Transfer only the scale, keeping the receiving site's dates, stars and readings. No fitted position, clock, orientation or instrumental constant crosses sites. The table gives absolute median and root-mean-square errors of the changes of separation, in arcseconds.

| Receiving series | Median with zero | Median with other site | RMS with zero | RMS with other site |
| --- | ---: | ---: | ---: | ---: |
| Greenwich transit | 1.98 | 1.21 | 7.80 | 3.19 |
| Paris transit | 3.12 | 2.12 | 7.28 | 3.89 |
| Greenwich circle | 2.28 | 1.02 | 5.89 | 2.23 |
| Paris circle | 1.52 | 0.83 | 4,505.15 | 4,505.11 |

The Paris circle RMS change carries little information. Its typical error improves while a few readings dominate the squared error.

- **Seasons.** Fit on three quarters and test only comparisons wholly inside the withheld quarter. Median error falls in all 16 checks. RMS increases in three, Paris transit in the fourth quarter and both circles in the first. Short spans and a few large discrepancies matter.
- **Stars.** Remove every date containing the target from training. Predict changes involving that star. Median error falls for 115 of 137 Greenwich transit stars, 109 of 118 Paris transit stars, 85 of 95 Greenwich circle stars and 81 of 86 Paris circle stars. Spica improves in all four. The tests share dates and are correlated.
- **Timing.** Independently fit sine and cosine terms to pairs with at least six dates, a design condition number at most 10 and predicted unit amplitude at least 0.1. Median absolute phase differences are 3.5°, 13.8°, 6.8° and 9.8° respectively, from 9, 301, 3 and 15 pairs. The Greenwich circle timing sample is especially small.

### Can the calibration manufacture the effect?

A zero-signal exercise gives each session the mean of the assumed annual shifts of its stars, in clock or circle units. Fitting the resulting positions with a constant per star gives **14.54″, 18.90″, 15.85″ and 15.12″** in the same order. All four repeated-pair estimates of this artificial signal are zero to numerical precision. This demonstrates a route by which shared calibration can transmit much of an assumed signal. The exercise uses simplified session means. It does not measure the actual historical contamination.

For each series, 100 realizations at each of zero, +20.49552″ and −20.49552″ insert the amplitude before differencing. The simulation uses the observed schedule, 1″ independent Gaussian reading scatter, random star and session offsets, a 20″ seasonal zero and whole-minute changes for clocks. Mean recovery biases stay within 0.07″. A separate delete-one-block jackknife diagnostic gives zero-signal false exclusions of 0, 2, 3 and 6 per 100. Coverage across the nonzero trials ranges from 90% to 98%. These checks concern the differential estimator. The jackknife diagnostic differs from the percentile intervals above.

A fourth zero-signal experiment combines the inherited term with a seasonal within-session drift, refraction changes, a declination-dependent response and a 14-month term. The mean fitted scales are −1.18″, −0.41″, −0.87″ and −0.36″. This example illustrates remaining biases. The simulations do not reproduce every historical observation decision, temperature history, instrument fault or large printed discrepancy.

## What the year establishes

A [separate calendar test](annual-air.md) starts before the historical refraction corrections. It gives the atmosphere its own annual cycles in two functions of height, and allows seasonal instrument effects on the clocks. Adding a pattern that varies by stellar direction improves the median prediction on both sets of withheld dates in all four registers. The comparison uses the same 1859 records with a different selection and a uniform calendar phase. An independent year of observations would test whether these results carry over.

The records give **positive evidence for annual stellar aberration without requiring an assumed amplitude in the clock or circle zero**. Several stars move differently under the same calibration. The geographical comparison, the signs and timing, and the tests before and after historical corrections are stronger together than Main's single star or Spica alone. The amplitude agrees with the conventional reference within the conditional intervals. The evidence leaves room for differences of several arcseconds between sites.

Under the [original decision rule](aberration-1859.md#what-would-count-as-a-result), a fully independent determination remains **inconclusive**. The calendar blocks approximate shared calibrations. Some historical groups could cross block and quarter boundaries. We cannot reconstruct every adopted rate, repeat the authors’ entire reduction under each trial amplitude or propagate all shared reference errors. The changes in selection and estimation after inspecting the first fits also make the prediction checks exploratory.

The best next check is to recover the exact clock-group boundaries and changes of minute, then repeat the prediction using documented clock rates. The Paris circle also needs a source-by-source explanation of the large discrepancies before its equal-weight estimate can carry similar weight. A year alone gives limited separation of annual and longer-period latitude changes. The test concerns a predicted pattern in the observations and does not establish a unique dynamical explanation.

## Reproduction

Install the [analysis dependencies](../pyproject.toml) and use the [SQLite download of the current release](../resources/catalog/README.md). The [offline script](../examples/aberration_1859.py) verifies the database checksum, opens it read-only and writes detailed working tables. The optional figure switch regenerates the [chart](figures/annual-motion-1859.png), [numerical summary](figures/annual-motion-1859.csv) and [monthly coverage](figures/annual-motion-1859-coverage.csv).

```sh
python examples/aberration_1859.py downloads/tychonides.sqlite --figure
python -m unittest tests.test_aberration_1859
```

In the numerical tables G and P identify Greenwich and Paris. T and C identify transit and circle. In the summary, `K`, `low` and `high` give the fitted constant and its 95% interval in arcseconds. The `transfer_K` column gives the constant borrowed from the other observatory. Compare the median and RMS errors in arcseconds under that prediction and under zero. In the coverage table, `span` gives the maximum separation in solar longitude in degrees. A star can pass the 90° threshold and still lack a repeated pair.

Follow a comparison’s four identifiers in `contrasts.csv` through `observations.csv` to the catalog quantities. The settings, daily and group tables link the two witnesses for γ Draconis. The Spica, clock and dependency tables distinguish individual determinations, possible contributors and adopted results. Candidate groups share the printed date, observer and position. They do not assert the precise membership of an author’s group. The projection, pair, prediction, harmonic and simulation tables retain the alternatives, including unsuccessful ones.
