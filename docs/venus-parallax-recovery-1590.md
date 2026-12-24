# How much parallax could eleven afternoons reveal about Venus?

Tycho asked whether Venus changed declination between the meridian and due west by more than its own motion could explain. Seven March 1590 afternoons have both declinations in the log’s recap. The daily logs supply the missing meridian observations for March 27–30. Adding those four dates lowers the horizontal parallax needed for an 80% chance of detection from **666″ to 518″**, if the meridian and western observations have a known relative calibration. The fixed-star checks show that the observers adjusted the rings on March 16 and 17. When the two periods have separate unknown offsets, even an 800″ horizontal parallax gives only a **3.3%** chance of a positive detection under the stated errors. [Tycho’s question on p. 52](https://archive.org/details/operaomniaedidit12brahuoft/page/n65/mode/1up) · [Seven recap pairs](venus-nightly-1590.md) · [Four daily reconstructions](venus-four-nights-1590.md) · [Fixed-star checks](venus-stellar-calibration-1590.md)

## What the extra afternoons measure

The observable is the evening declination minus the meridian declination, in arcseconds. We subtract Venus’s geocentric motion between the two clocks. The parallax factor tells how far one arcsecond of horizontal parallax moves that difference. It ranges from −0.134 to −0.160 on the first seven dates. On the last four it ranges from −0.161 to −0.162 using the mean of the steel and revolving quadrants. Thus each extra day repeats nearly the same geometric test. Those repetitions help most when the calibration is known. With an unknown offset, only the change in the factor between dates distinguishes a parallax from that offset. [Factors, epochs, measured changes, and corrections by date](figures/venus-1590-parallax-design.csv)

| Pairs and calibration | Horizontal parallax for 80% detection | Detection at the dated DE441 signal | Detection at 850 Earth radii |
| --- | ---: | ---: | ---: |
| Seven recap pairs, known zero | 666″ | 2.9% | 17.3% |
| Seven, one fitted zero for March | Above 800″ | 2.6% | 2.8% |
| Seven, separate zeros before and after adjustment | Above 800″ | 2.5% | 2.7% |
| Eleven, known zero | 518″ | 3.1% | 25.8% |
| Eleven, one fitted zero for March | Above 800″ | 2.6% | 2.9% |
| Eleven, separate zeros before and after adjustment | Above 800″ | 2.5% | 2.7% |

The table gives Gaussian probabilities for a positive detection, defined as the lower end of a two-sided 95% interval exceeding zero. At zero signal the probability is 2.5%. At 850 Earth radii the calculated change due to parallax is −32″ to −39″ of declination. The dated modern calculations give −1.9″ to −3.2″. The first seven dates retain the original spherical calculation using DE441 distances. The four later dates use cached DE441 topocentric and geocentric declinations at the nightly epochs. [Original recovery experiment](planetary-parallax-recovery.md) · [Numerical results, including 8,192 trial outcomes per design](figures/venus-1590-parallax-recovery.csv)

![Probability of a positive detection from zero to 800 arcseconds of horizontal parallax. The seven- and eleven-pair known-zero curves cross 80 percent at 666 and 518 arcseconds. The eleven-pair fitted-zero curves stay below five percent.](figures/venus-1590-parallax-recovery.png)

With one unknown offset, the data constrain the slope through the spread of all eleven factors. With two, they constrain it through the spread **within** each period. March 4, 11, and 15 form the first group. March 18, 19, 21, 26, 27, 28, 29, and 30 form the second. The formal 80% thresholds from extending the linear response indefinitely are 9,790″ and 17,748″, respectively. At such amplitudes the small-angle calculation cannot supply a physical distance bound. The stellar observations justify testing a change of calibration, but they leave the meridian-to-western offset on each Venus date undetermined. [Alignment evidence](venus-stellar-calibration-1590.md)

## How the choice of quadrant affects the readings

The seven recap pairs stay as printed. For the last four dates, the table below changes the instrument used to recover the altitude-derived declinations. Each column fits one common signed horizontal parallax to the eleven observed changes after subtracting DE441 motion and Bennett standard-air refraction. The armillary rings supply a separate series on those same afternoons. For either series the selected heights also enter the refraction and parallax projections. A positive horizontal parallax predicts a southward contribution to the evening-minus-meridian change. [Nightly readings](../examples/venus-1590-late-crossings.csv) · [Explore the individual afternoons](venus-explorer.html)

| Instruments on March 27–30 | Altitude fit with known zero | Altitude fit with two fitted zeros |
| --- | ---: | ---: |
| Steel at both crossings | −180″ | +1,509″ |
| Revolving at both crossings | −147″ | +2,272″ |
| Mean of steel and revolving at both | −163″ | +1,882″ |
| Mural at meridian, mean of steel and revolving in evening | +86″ | +6,420″ |

With the two-quadrant mean, the conditional 95% half-width is **363″** for a known zero and **12,416″** for two fitted zeros. The same reductions give signed ring fits of +201″ and −409″. Switching to the mural reading reverses the sign of the known-zero altitude fit while moving its 80% detection threshold by less than 1″. The measured meridian heights differ enough to change the inferred declination, yet correspond to almost identical parallax factors. All four quadrant choices place zero inside both quoted fit intervals. The rings and the altitudes are alternative measurements of the same nightly change and are fitted separately. [Fits and uncertainties for every choice](figures/venus-1590-parallax-recovery.csv)

## Reproduce the comparison

Run `python examples/venus_parallax_recovery_1590.py --figure` from the repository root. The calculation uses the recap clocks for the original seven pairs and the daily crossing clocks for the four reconstructed pairs, choosing the corrected clock where the nightly entry supplies one. For example, March 29 uses the recorded 7:17:20 at 90° west. The recap’s 7:16:15 belongs to the adjacent 89° sight in the daily record. [Recap inputs](../examples/parallax-venus-pairs.csv) · [Daily crossing selection](venus-four-nights-1590.md#which-entries-were-paired) · [Cached daily epochs](../examples/venus-1590-late-ephemeris.csv)

Each crossing has a 60″ Gaussian reading error and a 30″ setup error in declination, as in the seven-pair experiment. Distinct crossings have independent errors about any fitted period offset. This gives each evening-minus-meridian difference a standard deviation of 94.9″. The same allowance applies to all four reconstructions, including quadrant means. For a fitted zero the calculation subtracts the mean parallax factor within each period before fitting the slope. The two-sided interval uses the assumed error variance. A simulation with seed 15821590 reuses the same noise at common epochs across all instrument and calibration choices. The source does not establish a complete error distribution for these observations. [Offline calculation](../examples/venus_parallax_recovery_1590.py)
