# How much extra bending would erase the annual motion?

Robert Main watched γ Draconis almost overhead, where ordinary refraction is small. [Tycho tried to check refraction by matching heights](march-refraction.md#the-comparison-at-the-same-height). Put the two ideas together. Choose two stars passing high at nearly the same height. If their gap changes, how much would the air have to change to explain it?

**The answer depends on whether the two stars saw the same air.** A large error shared by both can almost disappear from the gap. A smaller error that changes between their passages can leave a much larger trace. In these 1859 records, even stars observed on the same date sometimes crossed hours apart.

## Work backward from four readings

Take the [March and December Greenwich observations](annual-air.md#try-four-readings) of α Andromedæ and ο Persei. Subtract the second star’s distance south of overhead from the first. Compare the March gap with the December gap. The individual corrections for the air were about 21″ to 26″. Their effect on the **change in the gap** was just +0.06″. The symbol ″ means seconds of arc.

| Change in the gap | [Greenwich, March 10 minus December 15](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PP5) | [Paris, April 5 minus October 27](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_201) |
| --- | ---: | ---: |
| Early readings | +16.49″ | +14.80″ |
| Observatory’s adjustment | +0.06″ | −0.30″ |
| Corrected reading | +16.55″ | +14.50″ |
| Estimated slow drift | +8.75″ | −3.33″ |
| Estimated annual part | +11.13″ | +22.87″ |
| **Extra adjustment to cancel the annual part** | **−11.13″** | **−22.87″** |
| Extra adjustment to leave exactly the slow drift | −7.80″ | −17.83″ |

The last two rows answer **different questions**. Fitting the corrected Greenwich series gives a prediction of 8.75″ + 11.13″ = 19.88″ for this comparison. The observation falls 3.33″ short. Subtracting 11.13″ removes the modeled annual part and preserves that miss. Subtracting 7.80″ instead absorbs the miss as well. It would be easy to assign a reading error to the air that way.

The Paris stars are α Céphée and γ Cassiopée. [Both pairs](figures/optical/annual-air-examples.csv) were chosen for a large predicted annual response from their dates and directions. They are unusual. We required declinations within 5° and passages within six hours on each date. Here both pairs passed about 3½ hours apart. These fits use **all** matching dates and the observatories’ adjustments. The [earlier prediction test](annual-air.md#try-four-readings) withheld the example dates and modeled the air in the early readings.

## How different would the air have to be?

Try an extra error proportional to the tangent of the angle from overhead. Its coefficient is the error at 45° altitude. At Greenwich the stars passed at about 66.8° and 70.4°. A change of 1″ in that coefficient changes their gap by just **0.0725″**. To supply −11.13″ the March coefficient would have to be about **154″ below** the December coefficient. For the Paris pair the sign reverses because these stars passed north of overhead. The April coefficient would have to be about **626″ above** October’s.

These are changes in a hypothetical error in the correction. The whole ordinary lift at 45° is roughly 58″ in the [reference calculation](annual-air.md#give-the-atmosphere-a-free-annual-cycle). Now allow the error to vary independently for each star on each date. Choosing all four signs to help the explanation, the coefficient would need to reach at least **7.1″** at Greenwich and **26.4″** at Paris, allowing for rounded directions. Those are the smallest possible peak errors in this trial. We have no independent observations of such swings along the four rays.

## Try every comparison

Allow an extra error of up to **11.6″ either way at 45°**, one fifth of that reference lift, on top of each observatory’s correction. This is a deliberately generous trial size. It imposes no measured weather limit. Count the changes for which even the most helpful signs cannot cancel the estimated annual part.

| Sample | Changes | Median size of historical adjustment | Median size of annual part | Beyond reach with shared air | Beyond reach with separate air |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich | 423 | 0.44″ | 1.53″ | 23 | 0 |
| Paris | 1,854 | 0.40″ | 0.86″ | 119 | 30 |
| Greenwich, close pairs within six hours | 114 | 0.07″ | 0.25″ | 14 | 0 |
| Paris, close pairs within six hours | 429 | 0.10″ | 0.28″ | 73 | 4 |

Most individual changes are small enough to fit inside the allowances. **One reading can enter many comparisons.** A change that helps one can hurt another. These counts allow fresh choices for each comparison. They give neither a consistent weather history nor a count of independent detections. The [bounds table](figures/optical/required-refraction-bounds.csv) also tries 5.8″ and gives the counts for absorbing every departure from the fitted drift.

## Require the same answer throughout a session

Now fit all the corrected observations together. Allow an independent strength of ordinary vertical bending for each date, observer and instrument position. This time give it **no upper limit**. Refit the slow drift and annual scale together with these corrections. Then allow a second term in each session to change how sharply the bending increases at lower heights.

| Extra freedom | Greenwich annual scale | Paris annual scale | Distinguishable pattern length, Greenwich | Paris |
| --- | ---: | ---: | ---: | ---: |
| None | 19.83″ | 21.63″ | 98.0% | 91.9% |
| Strength per session | 20.59″ | 20.56″ | 18.5% | 47.5% |
| Strength and curvature per session | 18.95″ | 19.62″ | 3.7% | 27.0% |

Imagine first replacing the observations by an ideal annual pattern. How closely can all the other changes imitate it? The last columns give the length of the remaining pattern divided by its original length. At Greenwich, with both terms free, **only 3.7% of that length remains to tell the explanations apart**. A small error in the remaining direction could strongly affect the inferred scale. These percentages describe observing geometry. They are neither probabilities nor shares of the observed motion attributable to the air.

The annual scale stays near 20″ in both cities. That survival matters, but the most flexible fit at Greenwich uses 201 independent adjustment directions for 423 overlapping comparisons. It can accommodate highly unrealistic air changes. At Paris 75 corrected changes exceed 60″ in absolute value, one reaching 36,004.3″. [Omitting those cases](figures/optical/required-refraction-sessions.csv) changes the last Paris estimate to 20.02″. Their [large discrepancies](annual-motion-1859.md#the-first-fit-and-why-it-needed-a-second-test) still need explanation.

[Daily changes and sideways bending](anomalous-refraction.md), [instrument checks](calibration-1859.md) and [unequal sampling of the stars](stellar-sampling.md) address different alternatives. A high-value check for [the Mars campaign](optical-baseline.md) is to photograph several comparison stars **simultaneously** with Mars. Save their individual heights, colors and positions. Withhold some stars from the calibration so that the images can show whether a shared correction worked.

## Reproduction

[Calculation](../examples/required_refraction.py) · [Every change and four reading identifiers](figures/optical/required-refraction-changes.csv) · [Bounds](figures/optical/required-refraction-bounds.csv) · [Fits](figures/optical/required-refraction-sessions.csv)

Run `python examples/required_refraction.py CATALOG.sqlite OUTPUT_DIR` with the analysis dependencies. The calculation uses the [existing calendar geometry and recorded corrections](annual-air.md#how-to-repeat-it). Greenwich uses the difference between the reduced and early polar directions, which can include other adjustments. Paris uses the signed printed refraction. Six Greenwich comparisons lack complete corrections. The sign convention uses the negative Paris circle reading. No fitted distance, orbital velocity or modern ephemeris enters.

- Use linear and quadratic drift about two axes plus the signed annual projection. Estimate its scale freely, with the same 5″ Huber transition and equal starting weights per comparison. The extra correction for each comparison is the negative of its fitted annual part. Applying all these corrections would give a zero fitted scale in that model.
- Let *a* and *b* be the tangents of signed zenith distances, positive south. For a coefficient error bounded by *B*, the extra change can reach 2*B* × |*a* − *b*| with common air per session and 2*B* × (|*a*| + |*b*|) with separate air per passage. Enlarge these bounds by allowing each rounded direction to vary by 0.05° either way in the tangent calculation. The signed common change uses the nominal directions and is blank for identical tangents. The rounding allowance does not address misidentified stars or faulty readings.
- For the simultaneous fit, give each session a column proportional to *a* − *b* and then another proportional to *a*³ − *b*³, reversing their signs on the subtracted date. Remove redundant columns including drift by retaining left singular vectors with singular values above one ten-billionth of the largest. Use ordinary orthogonal projection for the remaining length, then the robust fit for the measured annual scale. These are fits on the same data. No claim of independent predictive accuracy follows.
