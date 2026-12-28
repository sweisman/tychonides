# What planetary parallax could Tycho’s observations detect?

[The same experiment at Danzig](hevelius-parallax.md#what-could-each-campaign-detect) applies these error assumptions to Hevelius’s Mars and Venus observations and tests them against stellar repeats and clock corrections.

Tycho followed Mars against the same stars through the night and compared Venus near the meridian with Venus low in the west. How large a shift could those observations reveal? With a 60″ random error per reading and a 30″ error shared by readings made with the same setup, the Mars campaigns reach an 80% chance of detecting **65″** of horizontal parallax in 1582–83 and **119″** in 1587. Venus needs about **666″** even if the evening and meridian zero points are known. These are results of injecting signals at the recorded observing times. The observed Mars fits and the two Venus instruments’ readings are available separately. [Mars in 1582–83](mars-parallax-1583.md) · [Mars in 1587](mars-parallax-1587.md) · [Venus in 1590](mercury-venus-parallax.md)

| Observing series | Data used | Parallax for 80% detection | Zero-signal false positives | 95% interval coverage | Detected at the dated DE441 signal | Detected at the historical reference scale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mars, 1582–83 | 117 distances, nine nights | 65″ | 4.7% | 95.3% | 6.8% | 100% |
| Mars, 1587 | 48 distances, two nights | 119″ | 5.0% | 95.0% | 4.9% | 100% |
| Venus, March 1590, known zero | Seven meridian–evening pairs | 666″ | 4.9% | 95.1% | 2.9% | 17.2% |
| Venus, same pairs, fitted zero | Seven pairs | Beyond the illustrated 800″ range | 4.5% | 95.5% | 2.2% | 2.4% |

Each percentage is from 8,192 trials. A zero-signal false positive means the two-sided 95% interval misses zero in either direction. A detection of an injected positive parallax requires the **lower** limit to exceed zero. A centered experiment therefore gives a positive detection about 2.5% of the time at zero. The historical Mars reference holds the December 1582 or March 1587 opposition scale fixed across its campaign, about 286″ or 302″. The January 1583 worksheet separately adopted 778 Earth radii, about 265″ at the horizon. For Venus the historical comparison uses 850 Earth radii, about 243″. The DE441 injection uses the calculated shift at each epoch and preserves the changing Earth–planet distance. [Six Mars worksheet reductions](mars-parallax-worksheets.md) · [Historical scales](planetary-parallax-comparisons.md) · [Trial results](figures/planetary-parallax-recovery.csv)

The daily logs add four Venus pairs on March 27–30. With a known zero the eleven afternoons reach 80% detection at 518″. The extension also tests separate instrument offsets across the March 16–17 alignments. [Eleven-afternoon Venus experiment](venus-parallax-recovery-1590.md)

Applied to the recorded distances, the six-star Mars fit gives −46″ ± 27″ in 1582–83 and the 1587 fit gives −13″ ± 33″. Those uncertainties come from the scatter in the observations. The signs are retained so that a measured change opposite to the predicted shift can be reported. [Six-star fit](mars-parallax-1583.md#two-more-stars-and-the-january-alignment) · [Two-night fit](mars-parallax-1587.md#the-fit)

![Probability that the lower 95 percent limit exceeds zero as the injected horizontal parallax increases, for two Mars campaigns and for Venus with known or fitted evening zero point](figures/planetary-parallax-recovery.png)

The curves show the Gaussian calculation for the 60″ reading and 30″ shared errors. The dashed line marks 80% detection. For Venus the seven parallax factors range only from −0.134 to −0.160. A constant difference between evening and meridian can absorb almost all the shift. The formal threshold when fitting that difference is about 12,500″ if the small-angle response is extrapolated. At that amplitude the linear calculation cannot establish a physical distance limit.

## What went into the experiments?

For Mars, each synthetic observation has the catalog reading’s clock, reference star, and observing site. The parallax factor is the change in apparent star distance per arcsecond of horizontal parallax, computed with the original studies’ cached sky positions and standard refraction. The early campaign includes the northern knee and lower shoulder of Gemini. The preceding night’s single ruler alignment and the January worksheet’s recapitulated distances do not add independent readings. The fit allows a separate constant offset for every star on every night, 21 offsets in 1582–83 and nine in 1587. [Original four-star inputs](../examples/mars-parallax-1583-readings.csv) · [Two-star extension](../examples/mars-parallax-1583-extension.csv) · [1587 inputs](../examples/mars-parallax-readings.csv)

For Venus the observable is the **evening minus meridian declination** on each of seven March dates, after subtracting motion. Its factor is the difference between the two declination projections of a unit horizontal parallax. The known-zero case assumes both epochs have been calibrated to the same scale. The fitted-zero case allows one unknown constant evening-minus-meridian bias. The armillary and altitude methods disagree by 65–165″ on the same pairs. Counting them twice would overstate the available information. The dated DE441 declination signal is 1.9–3.0″ in magnitude. [Source-linked Venus readings and clocks](../examples/parallax-venus-pairs.csv) · [Motion and refraction at each pair](figures/parallax-venus-pairs.csv)

The estimator is signed. Let each factor be reduced by its group mean whenever an offset is fitted. Multiplying the readings by these reduced factors and dividing their sum of products by the sum of squared reduced factors gives the fitted horizontal parallax. The row weights therefore sum to zero within each fitted group. For a dated signal the same weighted sum gives its equivalent constant slope under that fit. This distinction matters for Venus, where fitting the zero puts most of the weight on small differences between dates. [Epochs, groups, factors, and reference shifts](figures/planetary-parallax-design.csv)

The errors are independent centered Gaussian draws per reading, plus a Gaussian offset shared by all distances to one star during one session on one night. A Venus difference contains the errors of two readings and two distinct setups. The sampling variance is the reading variance times the sum of squared weights, plus the setup variance times the sum of squared **within-setup weight totals**. The interval uses 1.96 times that standard deviation. The 80% threshold for a positive constant signal is 2.802 times the standard deviation. The study treats these input variances as known. A single historical campaign cannot establish them at this precision.

## How the assumptions change the result

| Error assumption per reading or setup | Mars, 1582–83 | Mars, 1587 | Venus, known zero |
| --- | ---: | ---: | ---: |
| Independent 30″ readings | 25″ | 43″ | 298″ |
| Independent 60″ readings | 51″ | 85″ | 596″ |
| Independent 90″ readings | 76″ | 128″ | 894″ |
| 60″ readings and a shared 30″ offset | 65″ | 119″ | 666″ |
| 60″ readings and a shared 120″ offset | 169″ | 343″ | 1,333″ |

- **Repeated readings.** When the 30″ shared error is present but the interval counts only independent reading error, false positives rise to **12.1%** and **15.6%** in the two Mars campaigns. Corresponding coverage falls to 87.9% and 84.4%. Several actual 1587 sessions have offsets of one to four arcminutes. With a 120″ shared error, the historical reference produces a positive detection in 99.7% of trials for 1582–83 and 69.6% for 1587.
- **Bias.** With centered errors the expected recovery bias is zero. The simulated mean errors in the 60″ plus 30″ case were −0.51″ and −0.26″ for Mars and +0.63″ for Venus with a known zero. Fitting a Venus zero increases the standard deviation to 4,468″. Its simulated mean error of −47″ is about one Monte Carlo standard error of the mean.
- **Refraction.** Leaving an extra 20% of the calculated differential refraction in the readings shifts the expected horizontal estimate by −4.9″ and −8.3″ for Mars, and −71″ for Venus with a known zero. That experiment perturbs the background correction while retaining the nominal parallax factors.
- **Clocks and calibration.** Moving the true Mars epochs ten minutes later than the reduction assumes changes the zero-parallax background enough to bias the estimates by −2.4″ and −24.8″. For Venus, moving both clocks 15 minutes later changes the subtracted orbital motion and gives +0.4″ of horizontal bias with a known zero. A +30″ evening declination offset gives −199″ in that same fit. A free evening zero absorbs the constant offset. Errors in the interval between the clocks and date-dependent instrument offsets remain possible.

The projection, clock, and refraction changes are specific to these observations. In particular, the Venus clock experiment holds the recorded altitudes fixed and changes the motion between the two epochs. The full output gives separate fitted bias, coverage, false-positive frequency, power at each injection, and the Gaussian power check. [Numerical recovery results](figures/planetary-parallax-recovery.csv)

## Without a modern ephemeris

The Mars experiments above take the motion between sessions from DE441. A
second estimator takes it from the readings: the same star on neighboring
nights fixes a line or a parabola in time, and the parallax is what the
sessions of a night add to it. The same trial, with a Keplerian orbit in place
of the real motion and the same 60″ reading errors and 30″ session errors,
gives these results.

| Campaign | Distances | Parallax returned for 0″ and 300″ put in | With modern refraction in the trial sky | Scatter of the estimate | Detected in 80% of trials |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mars, 1582–83 | 152 | 0.1″ and 298.5″ | −8.0″ | 21.7″ | 61″ |
| Mars, 1587 | 31 | −7.2″ and 290.6″ | 47.5″ | 53.0″ | 148″ |

The 1587 pages supply neighboring nights for March 10 alone. With the recorded
distances the estimator gives [−37″ for 1582–83](mars-parallax-1583.md#from-the-log-alone)
with a session error of 48″, and [127″ for 1587](mars-parallax-1587.md#from-the-log-alone)
with a session error of 1,230″. [Trial file](figures/mars-parallax-log-trial.csv)

The 60″ and 30″ errors are assumptions in the simulation. In [nine groups
with the same star and recorded time](mars-sessions.md#how-closely-could-he-repeat-a-sight),
the median range is 30″ and the largest is 300″. Ranges within a group
cannot measure a common shift of the whole session. [Predicting omitted
sessions](mars-sessions.md) checks how errors carry over between nights.

## Where the records give a correction only

The June 1593 Jupiter reduction at 11° altitude starts from 3,415 Earth radii and gives a 59″ altitude correction. The March 1599 Saturn example starts from 9,400 Earth radii and gives about 18″ in altitude at the recorded meridian height. The modern altitude shifts for those same geometries are 2.1″ and 0.8″. The March 1589 Mercury reductions add a 3′ declination correction at about 5° altitude. In these worked examples a distance or correction is already an input. An isolated altitude with an unknown zero leaves one equation for both the zero and the parallax. A recovery percentage would require an independently calibrated reading or repeated comparable observations with a changing projection. The 1582 daytime and nighttime Venus reductions likewise use different reference objects to carry the stellar zero point. [Jupiter and Saturn reductions](planetary-parallax-comparisons.md#what-the-outer-planet-records-contain) · [Mercury and the 1582 Venus reductions](mercury-venus-parallax.md#reproducing-the-historical-corrections)

## Reproduction

Run `python examples/planetary_parallax_recovery.py --figure` from the repository root. The script runs offline, uses seed 15821590, and reuses trial noise across injection sizes within each observing design. Constant injections use the local linear response. The dated and historical references use the spherical shifts directly. Input identities, both Venus epochs, and all projection terms are exported alongside the recovery results. [Script](../examples/planetary_parallax_recovery.py) · [Design table](figures/planetary-parallax-design.csv) · [Results table](figures/planetary-parallax-recovery.csv)
