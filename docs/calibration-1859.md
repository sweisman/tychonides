# Did the observers put the annual motion into their clocks?

Robert Main started with 20.4 arcseconds for annual aberration and solved for a correction. Could he have obtained about 20″ even from a stationary star? And if an observatory set its clock by stars already credited with that motion, would other stars inherit the answer?

**We can make the first test with a fictitious star and Main’s actual equations.** With zero annual signal the equations give 0.001″ after rounding. A daily pointing change could produce a much larger answer. The measured level adjustment at Greenwich accounts for only a small fraction of it.

[Follow each path through the clock calculation](observation-lab.html#circularity) or [remove the tabular references](stellar-controls.md#remove-the-reference-entries) to see which comparisons survive.

## Before and after setting the clock

Suppose two stars cross the north–south line five minutes apart. Setting the clock ahead by a second changes neither that interval nor its comparison with the interval in June. If the clock runs faster between those stars, however, the gap changes. What happened in the actual registers?

Take the [earliest passage times](annual-air.md#how-to-repeat-it). Keep only comparisons where all four passages also have a corrected time and an apparent right ascension. Compare the same readings at each step. The numbers are fitted strengths of the annual directional pattern, in arcseconds.

| Register | Changes of stellar gaps | Early clock | After instrument adjustments | Published apparent position | Apply both adjustments to zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich | 984 | 21.039 | 21.064 | 20.194 | −0.831 |
| Paris | 21,420 | 19.128 | 19.144 | 19.096 | −0.038 |

In the last column set every early gap change to zero and keep the adjustments measured from the printed columns. This tests what those adjustments alone would contribute. It cannot recreate how observers would have reset a clock in a different sky. The robust fits change weights between columns, so fitted coefficients need not add exactly.

**Where could a circular argument enter?** [Greenwich](annual-motion-1859.md#greenwich-transit-clock) used almanac and other reference stars. [Paris](annual-motion-1859.md#paris-meridian-telescope) used Polaris, instrumental checks, observer comparisons and calculated stellar places. Both could share the same almanac. Replacing every reading with its tabulated position gives 20.465″ at Greenwich and 20.279″ in Paris on 820 and 20,437 complete reference comparisons. Those numbers carry the assumptions of the tables. Early timings on the same subsets give 21.334″ and 19.084″. The signal is already present before the last clock and instrument adjustments.

This test cannot remove errors in the early wire means or track every use of a reference star in the observatory. Greenwich’s circle used reflections and the nadir to fix its zero. Paris also used fundamental stars in its circle calibration. [The separate height analysis](annual-air.md) starts before the Paris stellar zero is applied. [Clock fits and subsets](figures/optical/calibration-1859-stages.csv)

## Two conspicuous discrepancies

Add the corrected passage seconds to the individual clock correction, wrapping at 60. The result should agree with the reference seconds. Among 1,420 Greenwich and 2,180 Paris checks, five differences exceed 0.015 second, allowing half a hundredth in each of three columns. Three differ by 0.02 to 0.04 second. Two deserve a closer look.

| Date and star | Corrected | Individual correction | Sum after wrapping | Reference |
| --- | ---: | ---: | ---: | ---: |
| [Greenwich A, p. 61, row 15](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PA61), July 8, α Serpentis | 52.93 | +29.63 | 22.56 | 2.56 |
| [Paris, p. 116](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1052?pageId=T3_116), August 23, Sirius | 24.72 | −27.27 | 57.45 | 37.45 |

Both differences are **20 seconds of time**, equivalent to 300″ of clock angle. The annual scale under discussion is about 20″ of angle. The Greenwich image is faint in the reference column and merits a sharper witness. The Paris scan clearly shows 37.45. Its *adopted* correction, −27.28, gives 57.44, exactly the seconds of the published apparent position. The disagreement in the reference column did not pass through to that final arithmetic.

Leave all five flagged entries out wherever they occur in the matched sample. The early estimates become 21.016″ and 19.121″. The omissions change neither conclusion. Keep all three numbers in each check. Arithmetic alone cannot establish which one changed or why. [Individual checks and identifiers](figures/optical/calibration-1859-clocks.csv)

## Could the instrument move enough?

**Paris.** In one telescope orientation the early clock estimate is 19.51″ from 5,483 comparisons and in the reversed orientation 19.01″ from 4,975. These are different schedules. The [1859 introduction, pp. 1–2](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047) reports that earlier trials found little daily variation in the inclination of the telescope axis and the observers had reduced the frequency of leveling. The 180 numerical direct readings span 8.20″ of axis inclination and 175 reversed readings span 8.43″. For each orientation multiply its range in level divisions by 0.0305 seconds of time per division and then 15. The constant pivot correction cancels within an orientation. These are ranges among the recorded checks. They cannot bound motion at unsampled hours or measure all changes of pointing. [Level ranges](figures/optical/calibration-1859-level.csv)

**Greenwich.** In the [reversed zenith tube](annual-motion-1859.md#reversing-the-instrument), half the difference of two settings on γ Draconis removes a common instrumental zero. The half-sum monitors that zero. Reconstruct each setting from its screws, wire and level and retain the 76 pairs whose two sums agree within 0.05″. Fit a wave that repeats every solar day, free to peak at any hour. Here the swing means the distance from the middle to one extreme.

| Part of the measurement | Swing |
| --- | ---: |
| Screws and wire alone | 19.37″ |
| Recorded level term alone | 0.065″ |
| Reconstructed pair including level | 19.31″ |
| Half-sum, the common zero check | 0.99″ |
| Reconstructed pair allowing each observer a separate starting value | 19.26″ |

A daily fit does not establish a daily cause. At meridian passage the observing hour tracks the season. The recorded level adjustment cannot explain the whole swing. A change acting like a real shift in the star’s direction in both orientations could still survive. [Settings including both rejected reconstructions](figures/optical/calibration-1859-tube.csv) · [Fits including the all-pair sensitivity](figures/optical/calibration-1859-cycles.csv)

## Give Main a stationary star

Use [Main’s Table IV](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M#page=20), groups 89–106. Keep his two factors and weights. Replace the measured departure from the baseline by a known value. Subtract his starting scale times the aberration factor, round to 0.01″, fit an offset and corrections for aberration and parallax, and add the starting scale back.

| Input to the 18 equations | Recovered annual coefficient starting at 20.4″ |
| --- | ---: |
| Actual Table IV | 19.993″ |
| Zero | 0.001″ |
| Planted annual scale of 20.4″ | 20.400″ |
| Zero plus the measured level corrections alone | −0.061″ |
| Zero plus the differences between all reconstructed and printed pairs | −2.348″ |
| Zero plus an artificial 20″ daily swing at the most effective hour | 20.585″ |

The last test deliberately selects the most favorable phase. Group sine and cosine of the printed hours after noon exactly like the 78 observations. Fit each separately without rounding. If the two fitted annual coefficients are *a* and *b*, use those as weights divided by √(*a*² + *b*²) to form a unit daily wave. This is a worst case for the unrounded linear calculation. There is no measurement here of such a daily swing. The much smaller discrepancy between [Main’s daily entries and the printed pairs](observatories-1859.md#how-does-mains-table-relate-to-the-greenwich-settings) alone projects to −0.001″ before rounding.

## Reproduction and limits

Run `python examples/calibration_1859.py CATALOG.sqlite OUTPUT_DIRECTORY` with the project analysis dependencies. [Calculation](../examples/calibration_1859.py) · [Synthetic trials at both starting scales](figures/optical/calibration-1859-synthetic.csv)

Use the [calendar-only projection](annual-air.md#how-to-repeat-it), quadratic axis drift, both seasonal terms and their curvature terms, and a 5″ Huber threshold. Convert time differences to arcseconds by multiplying by 15 and wrap the clock differences modulo one minute of time. Comparisons reuse stars and dates. Digits shown for reproduction give no uncertainty bound. For the tube wave use the approximate hour angle of the star at transit, 268.3° minus the Sun’s calendar right ascension, with the printed hour used in the date fraction. No planetary range enters these checks.

The sharpest remaining test would compare independent alignment readings at different hours **on the same day**, with a check on the local vertical and the line of sight. Annual fits to one star cannot separate those changes. [Experimental design](anomalous-refraction.md#how-to-tell-the-causes-apart)
