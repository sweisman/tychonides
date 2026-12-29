# Can a few familiar stars create an annual motion?

James Bradley asked whether other stars behaved like [the first star he saw move](bradley-refraction.md). A century later, Greenwich and Paris give us four ways to put his question to the test. Each observatory recorded **when** stars crossed the meridian on its clock and **how high** they stood on a graduated circle.

Suppose we watch the same two stars on ten dates. We can compare the gap between them on one date with the gap on another in **45 ways**. A pair we saw twice gives us only **one** comparison. Give every comparison a vote and the most familiar pairs can dominate the answer. What happens if each pair starts with an equal vote?

**The annual pattern survives.** Dropping any one star still leaves an annual scale between 20.41″ and 22.68″ across the four registers. A different question is whether a daily change of the instrument or the air might produce the same answer. It can in a deliberately constructed experiment. The historical observations let us ask where those two explanations should diverge.

## How much influence does one star have?

Use the [1859 observations before adding the printed refraction corrections](annual-air.md). Fit an annual change of direction with an unknown size and the same slow drift and seasonal adjustments as before. An annual scale of 20″ means that the largest displacement in the model can reach 20 arcseconds to either side. The change in the gap between two particular stars depends on their positions and the dates.

Count the distinct passages of each star that contribute to any comparison. In each register, call stars at or below the middle count less frequent. The table includes the middle count, the fitted scales using all pairs, pairs of two less frequent stars, pairs of two more frequent stars and all pairs remaining after removing the five most observed stars. The two frequency columns omit mixed pairs.

| Register | Middle count | All | Less frequent | More frequent | Without five |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich clock | 7 | 20.81″ | 17.01″ | 21.65″ | 20.37″ |
| Paris clock | 15 | 20.73″ | 18.46″ | 20.96″ | 20.64″ |
| Greenwich circle | 4 | 21.40″ | 20.06″ | 21.32″ | 20.87″ |
| Paris circle | 8½ | 22.44″ | 21.05″ | 24.55″ | 22.45″ |

The less frequent stars give a smaller scale in each register. They also sample different sky directions and dates. The Greenwich circle has only 13 such pairs and Paris only 21. These estimates are fragile. The difference deserves attention even though no one star controls the result.

Take out every star in turn, dropping all comparisons that involve it. The biggest change is on the Greenwich circle. Removing η Aquarii raises the estimate from 21.40″ to 22.37″. [All 435 individual omissions and the group fits](figures/optical/stellar-sampling-stars.csv) include the number of stars, pairs and comparisons.

## Can we make an annual effect out of a daily one?

Take the actual observing dates and directions. Replace the measured changes with changes of our own choosing. Give the estimator the annual rule and the usual seasonal and drift adjustments. Leave the daily rule out of the calculation at first.

![Synthetic daily changes can yield annual scales near 20 arcseconds. The measured observations give 20.73 to 22.44 arcseconds in the same analysis.](figures/optical/stellar-sampling-controls.svg)

We tried two kinds of daily displacement.

- **A fixed physical example.** Move one end of a one-meter arm one micrometer sideways relative to the other. The rotation is about 0.21″. Try a daily swing of that size peaking at noon, then at 6 p.m. The scale of this exercise was chosen independently of these stellar measurements. It is an illustration of a mechanical tilt.
- **A large imitation.** The [earlier daily fits](anomalous-refraction.md#when-should-a-local-effect-peak) suggested a swing of about 20″ each way east and west, peaking eastward at local midnight. For the circles use a swing of 13″ overhead, falling to 2″ at 45° south of overhead. We chose a simple phase and rounded sizes guided by the same observations. No thermometer or spirit level in this calculation tells us that either instrument actually moved this much.

The large daily imitation contains **zero annual motion**. The program nevertheless reports 20.78″ and 20.84″ on the clocks, 22.04″ and 19.25″ on the circles. Reduce the planted daily errors twentyfold and the false annual estimates fall to about 1″. A zero input or the tested seasonal change alone gives zero. Plant an annual pattern of +20″ or −20″ and the estimator recovers both signs. When the fit is allowed the daily terms as well, it recovers zero annual motion from the noiseless daily imitation.

The micrometer example gives a false annual scale smaller than 0.22″ in absolute value in all eight combinations of register and peak hour. A small periodic tilt by itself would have to grow considerably to explain these estimates.

Now restore the real readings. On the Paris clock, adding the daily terms moves the annual estimate from 20.73″ to 52.99″. The median absolute error barely changes, from 2.09″ to 2.11″. These two effects resemble each other so closely on passage clocks that the fit can exchange one for the other. [Measured and simulated fits](figures/optical/stellar-sampling-controls.csv) include a separate noise trial. The chart uses the clean simulations and the real readings.

## Where do the two explanations disagree most?

Hide the first fifteen days of every month in both cities. Measure the strength of the annual pattern with the Greenwich clock on the remaining days. Carry that one number to Paris and use it to predict the changes in star heights there. Give Paris its own seasonal and drift terms. Compare this prediction with one made using a daily swing that changes with pointing, fitted to the Paris training dates. Open the withheld readings. Repeat with the other half of each month hidden, then exchange the cities and the roles of the instruments. This gives eight tests.

- Let every comparison count equally in training and scoring. The transferred annual prediction has smaller median absolute errors in seven tests. One comparison ties to three decimal places.
- Give each pair one vote **in scoring only** by taking its median absolute error and then the median across pairs. The result is four tests each.
- Give every pair equal starting weight **in training too**. The annual prediction comes closer in five tests and the daily one in three. Both tests of the Paris circle favor the annual pattern across the two date splits. The clocks split their votes. The transferred annual prediction improves on seasonal and drift terms alone in all eight tests.

Many of the predictions are extremely close together. To give the test more leverage, use only the dates and approximate directions to ask **where an annual shift would be hardest to imitate with a daily one**. For each test, keep the strongest such comparison per pair and take the top tenth of the pairs. Select them before examining their errors. The table gives the median absolute prediction errors in arcseconds for these 262 comparisons. Entries show results when the first half of each month is hidden, then when the second half is hidden.

| Predicting | Comparisons | Annual | Daily changing with height |
| --- | ---: | ---: | ---: |
| Paris heights from Greenwich clock | 26 / 15 | 2.16 / 2.69 | 5.72 / 4.93 |
| Greenwich heights from Paris clock | 8 / 5 | 3.60 / 2.53 | 13.82 / 3.96 |
| Paris clock from Greenwich heights | 98 / 71 | 5.65 / 5.32 | 7.36 / 5.51 |
| Greenwich clock from Paris heights | 20 / 19 | 1.85 / 3.01 | 2.36 / 3.20 |

**Two examples from Greenwich.** The first-ranked height comparison for the first half of the month involves Arcturus and Spica on August 4 and December 8. At about 58° and 28° altitude, they crossed about 51 minutes apart. The measured change in their signed gap was −21.48″. The annual calculation gave −17.85″ and the daily one −14.96″. For the other half, α Aquilæ and ω Piscium on August 19 and December 21 gave −4.47″. Here the daily prediction of −3.69″ came closer than the annual −7.00″.

The annual prediction has smaller typical errors on all eight selected sets. An alternative selection by the largest disagreement between the two predictions **fitted on training dates** also gives eight. Some stars on the same recorded date crossed many hours apart. Restrict the geometry test to passages within about six hours on both dates and the annual prediction leads in six, including all four height tests. [All scores](figures/optical/stellar-sampling-scores.csv) · [Selected settings, ranks and four catalog identifiers per comparison](figures/optical/stellar-sampling-cases.csv)

These are related tests on familiar data. There are only five comparisons in one of the selected sets. Repeated dates and stars, possible calibration errors and [large unresolved readings](annual-motion-1859.md#the-first-fit-and-why-it-needed-a-second-test) limit the inference. The ranking looks specifically for the part of a trial annual pattern missed by one daily model. A different atmospheric response could give different predictions. Treat the counts as descriptive comparisons.

The next independent check is to measure instrument motion and air gradients during the hours between stars. Repeat comparable pairs off the meridian, where the link between hour and season weakens. An error as large as the planted daily swing should leave evidence in independent pointing checks. [How to distinguish the causes](anomalous-refraction.md#how-to-tell-the-causes-apart)

## Reproduction

Run `python examples/stellar_sampling.py CATALOG.sqlite OUTPUT_DIRECTORY` with the project analysis dependencies. [Calculation](../examples/stellar_sampling.py) · [Greenwich and Paris registers](observatories-1859.md) · [Selection and signed coordinates](annual-air.md#how-to-repeat-it)

- GT and PT denote the Greenwich and Paris clocks. GC and PC are their circles. Use the same [calendar projections and 1859 contrasts](../examples/annual_air.py), including whole-year star selection and approximate directions rounded to 0.1°. Each contrast is the first star minus the second on the first listed date, less the same difference on the second date. A second of clock time counts as 15″ in clock angle. Date splits hold out both dates, dropping comparisons across halves. Estimates of the rough directions still use the whole year.
- Fit by Huber regression with a 5″ transition. For balanced fits give each contrast starting weight 1 divided by its pair’s comparison count in the relevant training set. The robust fit can further reduce the weight of large errors. Pair weighting still gives more influence to stars with many partners. For the five-star omission, order by descending distinct contributing passages, breaking ties by recorded study name.
- Include linear and quadratic axis drift and seasonal adjustments to bending or clock alignment in every fit. The annual case adds the circular tangent projection from March 21 with 23.45° obliquity. The daily case adds the [four daily terms](anomalous-refraction.md#reproduction) in solar hour angle *H* from local noon and signed angle *z* south from overhead. In the simulation the large daily shifts before differencing are −20 cos *H* / cos δ in clock angle and (−13 + 11 tan *z*) sin *H* on the circle, in arcseconds. At noon and 6 p.m. the tilt trials peak along the positive measured direction, converting to clock angle in the same way. The seasonal control uses five times the first seasonal sine column. One noise realization adds a normal draw with 1″ standard deviation per passage, reusing that draw in every contrast involving the reading. It illustrates sensitivity only.
- For geometry ranking, fit the trial annual projection at 20″ using the daily, drift and seasonal columns on training dates alone by pair-weighted least squares. Rank by absolute remaining discrepancy on held dates. Keep one comparison per pair and round the tenth up. The six-hour check restricts the candidate pool before ranking, keeping the training set unchanged. The alternative fitted ranking uses the absolute difference in predictions instead. In the settings file the three ranks share a row when they select the same comparison. A blank rank indicates omission from that selection. The selected pairs can involve the same star and are not independent.
