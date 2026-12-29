# Can Greenwich and Paris measure annual stellar aberration independently?

**The first comparison uses the 1859 observing books.** The [inventory of common stars and instrument settings](observatories-1859.md) connects Robert Main’s published calculation to the Greenwich observations. The [1859 results](annual-motion-1859.md) trace the calibrations and test whether a scale measured at one site predicts changes in stellar separations at the other.

Main wanted to know why observations of γ Draconis gave a smaller annual displacement than other astronomers found. The star passes almost overhead at Greenwich. By measuring its distance north of the zenith throughout the year, he could look for a small change without looking through much atmosphere. A difficulty remains even with an excellent instrument. A seasonal change in its zero point can trace almost exactly the same curve for one star.

Why observe several stars? A change in the zero of a circle shifts readings made with the same setting together. Aberration can shift one star’s measured coordinate more than another’s, or even in the opposite direction. Can an estimate from one set of stars predict **which way other stars move, when they move and by how much**?

[Observing books and additional years](data-sources.md#greenwich-and-paris-stellar-observations-for-1859) · [Why 1859?](historical-findings.md#stellar-observations-and-annual-aberration) · [Test plan](#the-two-observatory-test) · [Reproduce the calculations](#reproduce-the-calculations)

## How large a shift could Main have seen?

As an observer’s velocity changes direction during the year, the apparent direction of incoming starlight changes. The component across the line of sight matters. A star’s position on the sky and the coordinate being measured determine how much of the effect appears in a reading.

For scale, the conventional aberration constant of **20.49552″** is about **2.33 times** the Sun’s mean horizontal parallax of **8.794″**. Solar parallax measures the angle subtended by Earth’s equatorial radius at one astronomical unit. Aberration depends on velocity. A suitably oriented coordinate can swing nearly **41″** between opposite seasons. [Astronomical constants](https://www.iau.org/static/resolutions/IAU1976_French.pdf#page=10) · [US Naval Observatory definitions](https://aa.usno.navy.mil/faq/asa_glossary)

In [Main’s memoir, Tables II–IV](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M), the 1859 portion comprises **78 observations in 18 groups**. Each group has a factor that converts one arcsecond of aberration into a signed change in north zenith distance. On March 11 the factor is −0.956. On September 21 it is +0.966. At the reference scale the predicted change between those group dates is **39.39″**.

![At Main’s 18 group dates, the predicted change runs from about −20 to +20 arcseconds. A fitted annual change of the instrument zero follows the same curve to within 0.025 arcsecond.](figures/main-1859.png)

The dots are predictions. The dashed line joins the values of a hypothetical instrument zero allowed to vary with the seasons. We fitted a constant plus a sine and cosine of the Sun’s longitude to the dots, weighting each group by its observation count. The two curves differ by only **0.0076″** on a weighted root-mean-square basis. Even that small difference depends on the precision of the printed factors.

This calculation uses **no measured zenith distances**. It shows why one star cannot distinguish those two shapes without independent limits on instrument drift. To imitate the whole signal the instrument would need a seasonal swing of almost 40″. A much smaller drift could still bias the estimated constant by a fraction of an arcsecond. The calibration records can tell us which sizes of drift are plausible.

## What did Main actually measure?

Main started with 20.4″ and solved for a correction alongside an offset in the star’s mean position and its annual parallax. He rejected group 17, a single observation. That left 105 equations representing 486 observations over **1852–59**. The following checks use the full eight years.

| Calculation | Aberration constant | Fitted parallax |
| --- | ---: | ---: |
| Main’s published solution | 20.335″ | −0.242″ |
| Solving his printed final equations | 20.3346″ | −0.2420″ |
| Summing the retained equations in Table IV | 20.3369″ | −0.2420″ |
| Solving the printed final equations with parallax fixed at zero | 20.3419″ | Fixed at 0″ |

The final equations reproduce Main’s constant at his printed precision. Rebuilding them from Table IV changes it by about 0.0024″ before rounding. For example, the weighted sum of the aberration factors is 113.430 in our sum and 113.510 in the final equations. The cause remains open. Both calculations rely on Main’s earlier reductions of the instrument readings.

**Group 96 in 1859.** The six readings in Table I for June 16 through July 1 total 612.29″ and average 102.05″ to the nearest hundredth. Table II gives 102.85″. We traced all six dates to the [Greenwich settings](observatories-1859.md#how-does-mains-table-relate-to-the-greenwich-settings). On June 16 the settings average 99.245″, below Main’s 99.63″. This difference goes in the wrong direction to explain the higher Table II mean. We retain both figures and leave the published equations unchanged.

Main recognized the negative parallax as a warning. [Downing](https://academic.oup.com/mnras/article/42/7/325/989211) revisited 1857–75, and [Poor](https://articles.adsabs.harvard.edu/pdf/1890AJ......9..153P) regrouped observations from 1857–82. [Chandler](https://articles.adsabs.harvard.edu/pdf/1901AJ.....22...57C) used the series to study changes in latitude as Earth’s rotation pole moves. He adopted an aberration constant for that purpose. The three analyses share Greenwich observations with Main.

Other instruments and sites supplied separate determinations. [Böhme and Fricke, Table IX](https://doi.org/10.1017/S0074180900105017), list 20.489″ from Greenwich in 1911–36 and 20.511″ from Paris in 1956–61. Our question concerns what the two sites could establish **in the same year**, with the instruments and reference stars they used then.

[Giving Main a stationary star](calibration-1859.md) tests the role of his starting value. The same equations return 0.001″ for zero input and 20.585″ for a daily error placed at the most misleading hour. The latter is a deliberate experiment.

## The two-observatory test

This is the original design. The [first fits and the repeated-pair comparison](annual-motion-1859.md#the-first-fit-and-why-it-needed-a-second-test) describe where the observations required changes and which uncertainties remain.

### Start from what each instrument recorded

The principal comparison pairs **Greenwich Transit Circle** observations with the **Paris meridian telescope** for transit times and the **Paris Gambey mural circle** for north polar distances. The [first 16 common stars](observatories-1859.md#a-first-check-of-common-stars) include γ Draconis, but the four series overlap for it only in February under the initial name selection. Analyze the Greenwich Reflex Zenith Tube separately.

| Evidence | What could carry an assumed annual displacement into the answer? |
| --- | --- |
| Transit clocks and wire crossings | A clock set by comparing measured transits with calculated places of reference stars can inherit their assumed aberration. Recover the clock readings, wire counts, observer terms and reference-star contributions. |
| Circle readings and levels | A zero point derived from fundamental stars can inherit the same correction. Preserve microscope readings, orientation, collimation, pressure, temperature and the refraction rule. |
| Zenith distances | Changes of the local vertical, instrument reversal or the mercury support can move the measured zero. Keep the time and orientation of each setting where available. |

The Paris instructions make the problem concrete. The [meridian telescope](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1052) distinguishes a clock reading from a passage already corrected for **diurnal** aberration, which comes from Earth’s rotation. The [Gambey circle](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054) gives apparent north polar distance as mean collimation plus refraction minus the corrected reading. The fundamental stars supply the collimation. Both paths require checking the reference stars.

Track every correction back to its inputs. Where a calculation depends on an assumed annual constant, recompute it at each trial value, including the calibration stars. If that dependence cannot be recovered, use the record only to reproduce the historical reduction. Keep measurements, apparent places and mean places linked so that a single sight counts once. Publish a list of common almanacs, reference stars and calibration inputs. Where those dependencies cannot be separated, describe the estimates as conditional on the shared inputs.

### Select the sample before fitting

1. Identify stars by the printed names, catalog numbers and observing context. Preserve unresolved identities and report exclusions. Separate upper and lower transits, instruments, coordinate types and documented configuration changes.
2. Convert the recorded clock convention, day boundary and meridian to a common time scale, retaining the original labels. Evaluate each observation at its own time. Mark uncertain epochs and repeat the analysis across their supported range.
3. Publish the coverage by star, instrument and season before examining residuals. Require at least two dates separated by 90° or more in the Sun’s longitude, measured along the shorter arc, as in the [Hven study](stellar-aberration.md). Repeat with 60° and 120° thresholds. Show both the common-star sample and all eligible stars at each site.
4. Reserve complete calendar quarters in turn for prediction. Keep all readings sharing a clock or calibration solution together, withholding the whole group if it crosses a boundary. Report any split that leaves too little information to make a prediction.

### Estimate the displacement

First compute each star’s reference direction with annual aberration omitted. Account separately for proper motion, precession, nutation, diurnal aberration, refraction and stellar parallax. Record the reference catalog, velocity ephemeris and time conventions. Use a modern calculation to predict the direction and relative timing of the shift. Let its scale be a free parameter.

For each measurement, project Earth’s velocity relative to the Solar System barycenter onto the direction of increasing measured coordinate. Call this signed speed *u*, in kilometers per second. Fit a slope *s* in arcseconds per kilometer per second, allowing negative, zero and positive values. This step needs no assumed aberration constant.

Convert a right ascension difference in seconds of time to arcseconds on the sky by multiplying by 15 and the cosine of declination. Increasing north polar distance has the opposite sign to increasing declination.

> Measured angle minus reference angle = star offset + calibration terms + *s* × *u* + residual.

Fit each site, instrument and coordinate separately. Give each star its own offset. Combine repeated settings within a transit before fitting and give each transit equal weight in the primary analysis. Repeat with weights from documented precision. In a separate check fit an annual sine and cosine freely to each well-sampled series and compare their timing with the predicted pattern.

Publish the measured slope first. For comparison with the conventional constant, express it as an angle *K* by multiplying by 29.7889 km/s, the reference speed corresponding to 20.49552″ in the first-order formula (the angle in radians times the speed of light). This reporting convention leaves all predictions and the test against zero unchanged.

Compare four fits on identical observations. Apply the same clock, orientation, temperature and refraction treatment in each.

| Fit | Question |
| --- | --- |
| *K* fixed at zero | How well can the calibrated baseline predict the withheld observations? |
| *K* free | Does one scale predict the different projected shifts of many stars? |
| Seasonal zero with *K* fixed at zero | How well does a shared annual change in each instrument’s zero explain the same observations? |
| Seasonal zero and *K* both free | How much information about *K* survives when the instrument can also vary? |

Test changes in refraction, clock drift, temperature response and polar motion separately. Report the effect of fixing or fitting stellar parallaxes. A year alone gives limited leverage to separate a roughly 14-month polar motion from an annual term. Repeat with longer series if available. Flag any external latitude solution that already uses the observations being tested.

### Predict across sites and stars

Use the scale fitted at Greenwich to predict changes at Paris, then reverse the direction. Also leave whole stars out of the fit. Compare changes between dates for the withheld star so its unknown constant position cancels. Transfer only the scale. Use the receiving site’s own times, geometry and independent calibration. Keep shared reference stars and tables visible in the uncertainty analysis.

Subtracting simultaneous positions of the same star in the same reference frame cancels the common annual displacement. Such differences test calibration. The seasonal changes within each site carry the signal of interest.

## What would count as a result?

Report each free estimate and its 95% interval in arcseconds. For each pair of sites report the difference and its interval, propagating shared calibration errors together. Compare root-mean-square prediction errors on the same withheld readings. Obtain intervals by resampling complete observing sessions, keeping linked calibration groups together. Run the entire reduction, including clock and circle calibration, on trials with zero signal and with known injected amplitudes. Report false detections, recovery bias and interval coverage.

- **Evidence for a common displacement** requires both site intervals to exclude zero in the expected direction, the interval for their difference to include zero, and better predictions than both zero-signal alternatives on withheld observations at each site. Check the timing across stars and report how large a site difference the data still allow. Evaluate agreement with the conventional amplitude separately.
- **A disagreement** warrants reporting the differing seasons, stars and instruments, including any reversal of sign. Keep the separate estimates visible.
- **An inconclusive result** follows if the correction history is missing, the fitted terms cannot be separated, or the uncertainty admits both zero and the reference amplitude. Report the limits and which observations would narrow them.

Agreement would test a particular prediction of annual aberration. A unique physical explanation would require testing other models that make distinct predictions for the same readings.

The [test of seasonal refraction](annual-air.md) asks whether changes in the air can imitate the displacement. For two high stars at Greenwich the measured gap changes by 16.49″, while the observatory’s correction changes the difference by 0.06″. Even a flexible seasonal model leaves a pattern on dates withheld from the fit. The effect of direction-dependent air currents, clock changes and shared calibration remains open under the decision rule above.

## Reproduce the calculations

Run `python examples/main_aberration.py --figure` with the project’s [analysis dependencies](../pyproject.toml). The script works offline. The historical calculation and the illustration use separate inputs.

- [1859 group dates, counts, solar longitudes and factors](../examples/main-1859-design.csv) come from Main’s Tables II–IV, groups 89–106. The horizontal axis uses the printed mean dates. The fit uses the printed solar longitudes, so the hours require no conversion to modern civil time.
- [Weighted sums from the four blocks of Table IV](../examples/main-table-iv-sums.csv) use the equation *v* + *a x* + *b y* = *d* with weight *n*. Here *d* is the right-hand side, *v* the offset, *x* the correction to 20.4″ and *y* the parallax. Each column sums the indicated product over the retained groups. Group 17 is omitted. The separate final equations come from the end of [Main’s paper](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M).
- [Calculation and figure code](../examples/main_aberration.py) · [Open the figure](figures/main-1859.png) · [Other years and observatories](data-sources.md#other-years-and-observatories) · [Earlier test with Tycho’s observations](stellar-aberration.md)
