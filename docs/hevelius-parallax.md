# Can Hevelius repeat Tycho’s tests of planetary parallax?

Tycho asked whether Mars changed its distance from the same stars between evening and dawn, after allowing for Mars’s daily motion. For Venus he asked whether observations low in the west gave a different declination from observations near the meridian. **Hevelius recorded enough to repeat both kinds of measurement at Danzig. Neither series gives a reliable independent distance to the planet.**

For Mars, almost all the information about parallax comes from one cloudy evening. Its two comparison stars give opposite answers. For Venus, changing the evening clock by one minute changes the inferred horizontal parallax by about 1,300″. The two Venus meridian readings used a different quadrant from the identified evening readings. The result supports Tycho’s caution about what an observer could discern. It leaves both the physical parallax and the choice of distance scale open.

[The measurements](#what-the-journals-preserve) · [Mars](#mars-on-november-27-1672) · [Venus](#venus-in-1660-and-1662) · [Detection limits](#what-could-each-campaign-detect) · [Other claims](#which-claims-to-test-next) · [Tables and reproduction](#tables-and-reproduction)

![On November 27 both measured Mars distances fall below the predicted change, while parallax would act in opposite directions. Venus altitude residuals change sign. Detection curves compare the two observers.](figures/hevelius-parallax.png)

The upper panels subtract calculated motion and refraction. Points show observations, dotted lines the expected shift from the modern distance and dashed lines the effect of adopting 180″ of solar parallax at the same relative distances. Mars starts at zero for each star. Each Venus evening shares one meridian measurement. Lines join the sampled epochs. Below, dots mark 80% positive detection under the same assumed reading and setup errors. The horizontal scale is logarithmic. [Full figure](figures/hevelius-parallax.png) · [Values for each reading](figures/hevelius-parallax-design.csv) · [Venus differences](figures/hevelius-parallax-venus.csv)

## What the journals preserve

Tycho’s log states the Mars test explicitly in *Opera Omnia* X, pp. 243–244. The calculation on p. 200 assumes 721 Earth radii, about 286″ at the horizon. In 1587 the adopted shift was about 302″. For Venus, *Opera Omnia* XII, pp. 52, 60 and 69, compares two declination methods and reports no perceptible parallax where about 4′ was expected under one hypothesis. These are separate questions about an adopted correction and a measured shift. [Mars in 1582–83](mars-parallax-1583.md) · [Mars in 1587](mars-parallax-1587.md) · [Venus in 1590](mercury-venus-parallax.md#the-march-1590-venus-test)

Hevelius explains the arrangement of [*Machina Coelestis* II](https://arsastronomica.com/works/johannes-hevelius-machina-coelestis-pars-posterior/) in his [preface, PDF pp. 34–37](https://books.arsastronomica.com/Johannes_Hevelius_Machina_Coelestis_Pars_Posterior.pdf#page=34). He sought a long series of Mars oppositions, stations and retrogradations. Venus’s daylight distances from the Sun and nighttime distances from stars helped him investigate the origin of Aries. He moved the rule between readings and sometimes changed assistants. He recorded the repeats and acknowledged errors in hurried work. The parallax experiment here applies Tycho’s question to those records. No corresponding parallax solution by Hevelius appears in the passages used.

**Selection.** In the [Hevelius selection](catalog-record-audits.md#historical-selections-in-1412) of the current catalog, 5,017 journal angles mention Mars or Venus in a subject or reference. In 223 the planet occurs only as the reference, paired with another moving body. Of 4,794 target angles, 2,274 belong to Book II and 2,520 to Book III. These counts include repeats, other observables and alternative reports of the same sight.

| Book III screen | Mars | Venus |
| --- | ---: | ---: |
| Target angles | 1,211 | 1,309 |
| Numeric angle, reference and portable clock on a dated row | 676 | 642 |
| Distinct days with those rows | 252 | 192 |
| Same date and reference label spanning at least 15 minutes | 11 | 22 |
| Identified stellar groups, including doubtful weather | 11 | 9 |
| Timed readings in these groups | 27 | 37 |

The 15-minute screen separates sustained comparisons from most immediate repeats. Eleven Venus groups involve the Sun or other planets, one a lunar limb and one the hips of Cassiopeia, whose identity is unresolved here. Each timed repeat retains its own epoch. An untimed repeat supplies no extra hour angle. The [20 stellar intervals](figures/hevelius-parallax-intervals.csv) use new-style dates and morning or evening from the headings on the 19 selected dates. The screen does not join doubtful aliases, bridge a change of civil date or assign missing clocks. The tests below vary the minimum span and the treatment of repeats.

Book II checks dates, warnings and alternatives. The cross-check finds 317 Mars and 239 Venus rows in Book III with at least one possible Book II counterpart by date, target, reference and portable time, allowing the explicit doubtful suffix. These are candidate links. The measured value never decides identity. Only Book III enters the fit. There are 527 Book II target angles without a usable catalog date. Further observations could survive under different names, across headings or among the untimed entries.

**One date conflict matters.** Book II, pp. 275 and 277, prints 1660, while 53 Venus angles in the two passages inherit 1659 in the catalog. Book III, pp. 196–198, gives 1660. Wednesday November 10 and Saturday November 13 also agree with 1660. The comparison uses those dates for the two Book II passages only. This is an inherited catalog context issue. The observations in the fit already carry 1660. No catalog record was changed.

## Mars on November 27, 1672

Book III, p. 183, gives the longest two intervals. Book II, p. 618, calls the early distances doubtful and extends a cloud warning through 7:56 p.m. The great brass octant is named. The first Markab distance is 21°09′45″ in III and 21°09′25″ in II. Both give 21°04′55″ at 9:47. An immediate 21°04′25″ has no independent clock. The other star is the second of Aries, provisionally β Arietis.

| Last minus first, in arcseconds except for the factor | Markab | Proposed β Arietis |
| --- | ---: | ---: |
| Portable hours | 7:09 to 9:47 | 7:21 to 9:41 |
| Recorded distance change | −290 | −475 |
| Predicted change at zero parallax | +44.9 | −189.8 |
| Refraction included in that prediction | +6.2 | −30.7 |
| Remainder | −334.9 | −285.2 |
| Change per arcsecond of horizontal parallax | −0.249 | +0.253 |
| Predicted parallax contribution at the modern distance | −2.8 | +2.8 |
| Predicted contribution with the 180″ solar scale | −56.5 | +57.0 |

Dividing each remainder by its factor gives about **+1,344″ and −1,128″**. A positive parallax moves Mars toward the horizon. That shortens one of these distances and lengthens the other relative to the prediction. Both remainders here are negative. The second Aries distance at 7:56 already accounts for much of the discrepancy. Substituting Book II’s Markab reading changes the fit over all 27 distances from +168″ to +132″. Removing the three readings through the cloud warning leaves one timed reading per star that night.

The other nine groups span just 15 to 33 minutes. Their 22 readings give +847″. The result falls to +319″ with both bodies above 20°, +172″ with the less secure stellar names removed, and +343″ without differential refraction. At a 20-minute cut it becomes +1,395″ from nine readings. At 30 minutes only two readings survive, giving −322″. These changes are large compared with the expected signal. Restoring the cloudy evening supplies about 96% of the total squared variation in the parallax factor after the nightly star means are removed.

Flamsteed gives a [separate comparison of the 1672 reference stars](flamsteed-parallax.md#towneley-and-derby-in-1672) and reports Hevelius’s times for the [occultation of Mars in 1676](flamsteed-parallax.md#the-occultation-of-mars). Neither report extends the November 27 series. His [Greenwich measurements in 1679](flamsteed-parallax.md) span both sides of midnight and allow a comparison of two scales at the same settings.

For comparison, with the motion of Mars also taken from DE441, the [101 distances in Tycho’s first analysis](mars-parallax-1583.md#beside-a-modern-ephemeris) give −12″ ± 16″ and his [48 distances of 1587](mars-parallax-1587.md#beside-a-modern-ephemeris) give −13″ ± 33″. With the motion taken from the log itself, [the readings of 1582 and 1583](mars-parallax-1583.md#from-the-log-alone) give −37″ with a session error of 48″. The same formal errors from residual scatter are 276″ for Hevelius without the warning and 319″ with it. These errors assume independent readings of equal precision. Tycho’s 1587 pairs also disagree by much more than the formal error. The longer spans are what give his design greater sensitivity.

## Venus in 1660 and 1662

**Distances from Regulus.** Eleven observations on November 10, 1660 and eight on November 13 span 55½ and 47¼ minutes. The expected parallax contribution changes by only 1.51″ and 1.28″ at the modern distance. The ranges left after ordinary motion and refraction are 72″ and 51″. The two mornings yield −488″ together. Seven distances from Aldebaran on March 21–23, 1662 yield +1,302″. Across all nine dates the estimate is −514″. At cuts of 20 and 30 minutes it is −522″ and −537″. Keeping only the rows classified as first readings gives −444″. A negative estimate describes the direction of the residuals.

**High and low altitudes.** In Book III, pp. 202–204, and Book II, pp. 405 and 407, the azimuthal quadrant gives 55°53′15″ and 56°01′20″ at the meridian on March 21 and 22, 1662. Eight and six timed evening altitudes follow. Identified evening settings use the small brass quadrant. Five readings are approximate. Blank instrument cells have no independent identification. The November 1660 morning observations do not supply an equivalent explicit meridian pair here. Azimuths alongside some altitudes cannot serve as corrected clocks.

| Evening minus meridian | March 21 | March 22 |
| --- | ---: | ---: |
| Hours after transit | 3.61–5.81 | 3.74–5.82 |
| Altitude after subtracting motion and refraction | −502″ to +301″ | −489″ to +661″ |
| Expected parallax contribution in altitude, modern distance | −8.1″ to −5.0″ | −8.3″ to −5.3″ |
| Expected contribution in altitude, 180″ solar scale | −166″ to −102″ | −170″ to −109″ |
| Expected contribution in declination, modern distance | −4.0″ to −1.8″ | −4.2″ to −1.9″ |

The [declination comparison](figures/hevelius-parallax-venus.csv) holds the calculated azimuth fixed and uses the observed altitude corrected for refraction. Its residual changes span −437″ to +552″. This adds a directional assumption. Hevelius’s two meridian heights and fourteen evening heights supply no independent second series of armillary declinations like Tycho’s. The primary fit uses the 16 heights once each so that eight evening comparisons do not count the first meridian reading eight times.

| Assumption for the altitude series | Signed horizontal estimate |
| --- | ---: |
| One zero per date, same for both quadrants | −71″ |
| March 21 and March 22 separately | +65″ and −216″ |
| Omit approximate heights | +131″ |
| Use the uncorrected portable times | +1,080″ |
| Interpolate between stellar clock estimates | +107″ |
| Move each evening time one minute later | −1,379″ |
| Allow a constant difference between the two quadrants | −1,998″ |

The last fit still leaves 267″ root mean square per reading. Its formal standard error from that scatter is 1,597″, even before allowing for shared clock errors. The apparent precision of a fit assuming 60″ readings is untenable for these heights.

## What could each campaign detect?

The experiment repeats [Tycho’s recovery calculation](planetary-parallax-recovery.md) and uses the same assumed independent 60″ reading error and 30″ shared setup error, both standard deviations. Each row gives the horizontal parallax needed for a positive lower limit in 80% or 95% of experiments. A successful detection requires the lower end of a two-sided 95% interval to exceed zero. Each detection percentage uses 10,000 trials. Differences from the earlier 8,192-trial percentages reflect resampling.

| Design | 80% | 95% | Detected at modern distances | Detected at fixed historical scale |
| --- | ---: | ---: | ---: | ---: |
| Tycho, Mars 1582–83, 117 distances | 65″ | 84″ | 7.8% | 100% |
| Tycho, Mars 1587, 48 distances | 119″ | 153″ | 5.0% | 100% |
| Hevelius, Mars with November 27 | 719″ | 925″ | 2.7% | 19.9% |
| Hevelius, Mars excluding the warning | 3,422″ | 4,403″ | 2.4% | 3.9% |
| Tycho, Venus 1590, seven declination pairs, known zero | 666″ | 857″ | 3.4% | 17.5% |
| Tycho, Venus, free difference of zeros | 12,518″ | 16,107″ | 2.5% | 2.8% |
| Hevelius, Venus altitudes, common zero | 392″ | 504″ | 3.4% | 41.1% |
| Hevelius, Venus altitudes, separate zeros | 1,031″ | 1,327″ | 2.8% | 9.5% |
| Hevelius, Venus distances from stars | 1,452″ | 1,869″ | 2.7% | 6.8% |

The fixed scales are 286″ for Mars (302″ for Tycho’s 1587 campaign) and approximately 243″ for Venus from Longomontanus’s 850 Earth radii. As a separate experiment, scale the modern relative Earth–planet distances by [Tycho’s solar distance](distance-scale.md#tychos-distance-of-the-sun), using 180″ divided by distance in astronomical units. For the Venus heights this gives 87% detection with a common zero and 21% with a free difference. Both experiments are counterfactual. Neither supplies a historical prediction for the Danzig dates.

**How large is the uncertainty?** Under the common error assumptions the 95% intervals are −1,547″ to +3,241″ for Mars excluding the warning, −335″ to +672″ including it, −1,531″ to +502″ for Venus against stars and −345″ to +203″ for Venus heights with a common zero. These conditional intervals describe the specified errors. They are poor physical upper bounds when the errors exceed the assumptions.

The setup for Danzig groups the same target and reference within each quarter hour of UT on a date. This approximates correlated settings, since the exact resets are unknown. Tycho’s designs retain the original session groups and both errors in each Venus pair. The Gaussian thresholds use the exact standard deviation of the fitted slope. Large thresholds extrapolate the linear response and describe sensitivity only. In the main table the two-sided zero-signal false positive rates range from 4.9% to 5.6%, with corresponding coverage of 94.4% to 95.1%. Positive detections at zero run near 2.5%.

### What if the errors follow the observing records?

Book IV distinguishes Hevelius’s own measurements from computed and borrowed distances. Pair the first reading with the immediately adjacent one for the same endpoints and date when the second instrument agrees or is blank. The median absolute difference is 5″ both for 4,743 great brass sextant pairs and 427 great brass octant pairs. The 95th percentiles are 50″ and 10″. Two sextant differences exceed a degree. They are retained. Close repeats test short-term agreement. They cannot measure a persistent error in pointing, division, alignment, refraction or time.

A second experiment uses randomly signed differences divided by √2 as illustrative errors for individual distances, with the octant sample for November 27 and the sextant sample elsewhere. This pools instruments where identification is incomplete. Heights retain 60″ error. Each date draws a fresh median from centered stellar clock residuals, with random signs and the observed number of anchors. Dates without anchors use 10 minutes standard deviation. The drift experiment adds a random rate of 60 seconds per hour about each date’s mean epoch and a shared 10% refraction uncertainty, both standard deviations. Clock effects use the one-minute change in the background prediction. The setup error remains 30″. These are sensitivity tests. The repeat distribution does not model clouds or a wrong identification.

| Horizontal parallax for 80% detection | Repeats and clocks | Also drift and refraction |
| --- | ---: | ---: |
| Mars excluding the warning | 1,854″ | 1,847″ |
| Mars including November 27 | 331″ | 337″ |
| Venus distances | 925″ | 928″ |
| Venus heights, common zero | 1,009″ | 4,177″ |
| Venus heights, separate zeros | 1,045″ | 15,202″ |

For each alternative, 10,000 independent calibration draws set interval quantiles before a further 10,000 evaluation draws. If the drift experiment generated the Venus heights but the reduction retained the original narrow intervals, **85%** of common-zero fits and **90%** of separate-zero fits would exclude zero even with no parallax. With recalibrated intervals the corresponding rates are 5.1% and 4.9%. A result that sensitive to the clock cannot establish a distance.

## Which assumptions supply the result?

### From portable time to an observing epoch

Hevelius separates portable time in column 2 from time computed from altitudes in column 6. [*Machina Coelestis* I](https://arsastronomica.com/works/johannes-hevelius-machina-coelestis-pars-prior/) describes the quadrants (ch. 8), octant divisions (pp. 284 and 309) and adjustment of clocks by the Sun and stars. A fine scale division, even 2½″ on the octant, sets no guarantee about alignment or the center of a planetary disk. The books do not establish a complete series of independent instrument zeros, assistant identities, pressure readings or clock rates for these sights.

1. Take the portable hours as local apparent solar time, with noon or midnight supplied by the heading. Apply east longitude and the equation of time for [Hevelius’s observatory](https://web.astronomicalheritage.net/index.php/show-entity?identity=101&idsubentity=1) at 54°21′15″ N, 18°38′54″ E. For the two explicitly meridian Venus heights solve for transit from the geocentric right ascension. The meridian epoch is a calculation.
2. Solve for a time shift from each identified fixed-star altitude with a rate of at least 2″ per second in absolute value. Of 54 solutions on 17 dates, discard the explicitly doubtful Castor on November 27. Take each date’s median. Leave July 28, 1670 and March 30, 1670 at portable time for lack of an anchor. Removing those dates gives +580″ for Mars excluding the warning and −528″ for Venus distances.
3. Compare the resulting times with the printed corrections. For the 53 retained star clocks the median absolute difference is 32.5 seconds and the largest about 20 minutes. On November 27 Capella gives +697 seconds against +687 printed. Doubtful Castor gives +1,257. The two March 1662 evenings give +51 and +54 seconds from six and five stars. The interpolation test uses the nearest estimate outside the anchors.
4. The printed clock scenario uses the portable time wherever a numerical correction is absent. Only two of the fourteen Venus evening heights have a printed correction. The journal explicitly uses a Venus altitude for time correction on November 13, 1660, Book III, p. 197. A correction based on an assumed planetary place could remove some of the very shift being sought. The adopted stellar clocks avoid this route but still depend on the stellar places, the quadrant, refraction and the assumed site. In some cases the clock star is also a distance reference.

### From a distance to parallax

Use the astrometric direction and range from [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) DE441, centered on Earth, without observer displacement. Interpolate Cartesian positions at six-hour spacing. Advance [Hipparcos positions](../examples/stellar-catalog-hipparcos.csv) by proper motion. Apply precession and approximate annual aberration to both directions as in the [1587 calculation](mars-parallax-1587.md#the-fit). Use a spherical Earth, mean sidereal time and Bennett refraction at 1010 hPa and 10 °C. Refraction acts on each endpoint separately. The stellar identifications precede the residual comparison. The sensitivity cut removes proposed figure identifications including β Arietis, the shoulder of Auriga, Aquila, the foot of Gemini and two Pegasus labels.

Let `u` be the direction of the planet and `z` the local zenith. For horizontal parallax `K` in arcseconds, normalize `u − z K/206264.806` before refraction. Compute either its angular distance to the star or its altitude. The difference between predictions for +30″ and −30″ divided by 60 gives the factor `x`. In particular, altitude has a negative factor close to minus the cosine of the height. Subtract the prediction at zero parallax from the recorded angle to form `y`. Fit

```text
y = offset for the star and date + K x + error
```

by equal-weight least squares with either sign allowed. For heights use a date offset and test an additional meridian offset. This absorbs a constant error in a distance or a nightly height zero, leaving changes within a session. A common K across apparitions is a sensitivity measure. Fitting a solar scale instead, replacing `x` by `x / distance in AU`, gives +525″ for Mars excluding the warning, +139″ including it, −268″ for Venus distances and −31″ for common-zero Venus heights. The dated distance ratios already come from DE441.

| Root mean square after fitting the offsets | Zero parallax | Modern range | 180″ solar scale | Free K |
| --- | ---: | ---: | ---: | ---: |
| Mars without the warned observations | 15.1″ | 15.0″ | 13.2″ | 11.3″ |
| Mars including November 27 | 62.8″ | 62.7″ | 62.2″ | 62.2″ |
| Venus distances | 25.8″ | 25.9″ | 29.4″ | 22.9″ |
| Venus heights, common zero | 285.5″ | 285.6″ | 291.9″ | 285.4″ |

**Correction tests.** Replace just the background refraction by Tycho’s stellar table, extended by zero above 20°, retaining the nominal clock and factors. This gives +840″ for Mars without the warned observations, +94″ with them, −786″ for Venus distances and −323″ for the Venus heights with a common zero. This tests transferring a table to both endpoints. It does not establish which correction Hevelius applied. As an illustrative centering error, shifting angles below 30° altitude by plus or minus one apparent planetary radius (4.68″ for Mars or 8.35″ for Venus at one AU) moves the common-zero Venus result by about 63″. A phase-dependent displacement in the measured direction remains unknown.

**Ordinary motion.** No independent historical table calculation for these exact intervals appears in the selected passages. Where surrounding observations permit a check, take the same-star rate between the two outside dates, excluding the test date. For Mars against Hamal on November 14, 1657, November 9 and 22 give +205″ in place of +185″. For Mars against Aquila on July 28, 1670, July 26 and 30 give +1,535″ in place of +1,544″. For Venus against Aldebaran on March 22, 1662, March 21 and 23 give +2,357″ in place of +2,309″. Each estimate uses just two sights on the test day. The outside rates can contain parallax, weather, instrument differences, curvature and timing errors. The projection factors and atmospheric geometry still use modern positions.

Giving each star on each date its own free linear motion removes almost all information. For Mars excluding the warning, the length of the remaining factor vector falls from 0.055 to 0.00020. For Venus distances it falls from 0.140 to 0.0047. A star measured twice supplies no curvature at all. Assuming a well-known rate is therefore consequential.

**Other stars and withheld data.** Fit an east and north displacement per date from two or more directions, retaining the modeled motion during the interval. Seven Mars distances in three directions on March 22, 1666 give +29″ east and −73″ north with 17″ root mean square. A two-direction solution with only two readings has no internal check. Across the eligible Mars dates excluding the warnings, solving for parallax alongside these displacements gives −810″, or −353″ with a separate angular zero per date. Venus gives −476″ and −544″. The sign change from the same-star Mars result shows the cost of changing the calibration model.

Withhold each date in turn, fit K elsewhere and compare the changes on the withheld date after removing its own star means. Relative to zero, the transferred K reduces root mean square error on four of nine Mars dates and four of nine Venus dates. With November 27 included it improves six of ten Mars dates. Withholding a reference star instead gives four of eight, three of four and five of ten respectively. These checks predict within-date differences. They share the motion and clock assumptions and do not predict absolute places.

## Which claims to test next?

| Rank | Question and available evidence | First test, likely limit and effort |
| --- | --- | --- |
| 1 | **How closely did Tycho’s principal stellar distances agree with the sky?** Hevelius announces this comparison in the title of Book IV and explains the marks for each source in the preface to the Second Part. It contains 16,257 Hevelius readings and 6,435 comparison entries. | The [comparison by heading](hevelius-angles.md) separates reported and calculated distances. Trace further named pairs to Tycho’s original sightings. Compare observed and computed distances separately, allowing for epoch, proper motion, instrument and low altitude. Plot differences by pair with repeated settings shown together. Moderate effort. |
| 2 | **Do Tycho’s solstice heights and solar corrections transfer to Danzig?** Hevelius has 1,458 [meridian heights](solstice-altitudes.md) of the Sun. | Pair opposing seasons within each instrument and year. Test the tilt and refraction assumptions with separate pole height, limb and solar semidiameter. The zero and solar parallax remain coupled. Moderate effort. |
| 3 | **Can the stellar refraction table be checked at low altitude?** [Four Arcturus–Regulus readings](hevelius-angles.md#did-the-angle-change-as-regulus-set) on June 12, 1674 change by 35″ while Regulus descends from 17° to 15°20′. Tycho’s table predicts 40″. | Repeat the projection on independently timed arcs. Later readings on that page lack exact clocks. A series of such arcs could also calibrate the planetary test. Moderate effort. |
| 4 | **Do the changes in direction near a Mars station follow the historical motion?** Book III includes repeated fields and dated sequences around stations. | Apply [published parameters](longomontanus-mars.md), withhold an apparition and compare star distances and turning times. First establish the historical tables’ epochs, fitted inputs and drift across decades. Substantial effort. |
| 5 | **Can the same instruments resolve the Moon’s much larger parallax?** Book III distinguishes upper and lower limb observations. | Reconstruct the center and test [Tycho’s lunar distance](moon-parallax.md) with independent stellar clocks. Rapid lunar motion, semidiameter and limb conventions have to be controlled together. Substantial effort. |

**What the stellar comparison found.** Normalizing periods and spaces alone gives 402 T.O. and 72 O. entries from Tycho’s observations and 83 T.E. from his letters. Of these 557, 550 have partially labeled endpoints, and 549 of those share a catalog endpoint group with a numeric Hevelius reading. These entries occupy [446 headings with a median absolute difference of 70″](hevelius-angles.md#what-happens-across-the-book). The same comparison on 406 headings with a calculated distance gives 66.25″ for the observations and letters and 78.75″ for the calculations. Identities and original passages still need checking before counting independent pairs. The 4,490 plain C. entries were calculated from Tycho’s coordinates. Treating them as additional sightings would build his catalog into the test. The same preface also distinguishes Hevelius’s own calculated N. entries. For Regulus and Spica we can compare [actual settings at Uraniborg](march-refraction.md) with the Danzig measurements. The next step is to repeat that check for other named pairs.

For planetary parallax the most useful new evidence would be an independently timed long interval to the same star, or stellar altitude and quadrant checks spanning both the meridian and evening settings. A future explorer could show how the two Mars distances respond in opposite directions as the parallax changes, using the individual factors below.

## Tables and reproduction

The [analysis](../examples/hevelius_parallax.py) checks the SHA-256 digest of the [verified SQLite catalog of the current release](data-workflow.md#installation-and-verification) and opens it read-only. With the project’s analysis dependencies installed, run from the repository root.

```sh
python examples/hevelius_parallax.py downloads/tychonides.sqlite --figure
TYCHONIDES_CATALOG=downloads/tychonides.sqlite python -m unittest tests.test_hevelius_parallax tests.test_planetary_parallax_recovery
```

The default calculation is offline. The [cache](../examples/hevelius-positions.csv) contains 127 distinct geocentric astrometric positions for Horizons targets 4 and 2 from 500@399 in UT, quantities 1 and 20. Each of the 19 dates uses seven samples, with some shared between consecutive dates. The optional `--refresh` replaces those samples. A check withholding each central sample gives an interpolation discrepancy below 0.01″. The calculation also uses the [original Tycho designs](figures/planetary-parallax-design.csv) through their study functions. The first command regenerates the figure and the following tables.

- [Observation design](figures/hevelius-parallax-design.csv) gives Book III printed pages, catalog IDs, HIP numbers (0 for heights), clock seconds, flags, predicted and recorded angles, residuals, factors and assumed motion references. Angles are arcseconds except planet and star heights in degrees. Epochs are Julian dates in UT. Blank clocks and missing rates remain blank.
- [Stellar intervals](figures/hevelius-parallax-intervals.csv) give last minus first, the estimate from those endpoints and the estimate using every timed reading in the group. The sum of squared deviations of the factors from their group mean (`factor_ss`) gives each group’s weight in the combined estimate.
- [Stellar clock solutions](figures/hevelius-parallax-clocks.csv) give shifts in seconds. [Venus pairs](figures/hevelius-parallax-venus.csv) link each low reading to its shared high reading. All paired terms are differences.
- [Fitted values](figures/hevelius-parallax-fits.csv) include formal errors from residual scatter under independent equal errors, the remaining factor length and the separate solar scale. [Field displacements](figures/hevelius-parallax-fields.csv) give the condition number and the two fitted components. [Withheld comparisons](figures/hevelius-parallax-holdout.csv) give the training estimate and both withheld root mean square errors.
- [Recovery trials](figures/hevelius-parallax-recovery.csv) report signed estimates, interval endpoints, mean and median error, coverage, two-sided false positives, positive detection and thresholds in arcseconds. The trial counts, seeds and group definitions are in the script. Rates are fractions. A probability near one half has Monte Carlo standard error about 0.005.
