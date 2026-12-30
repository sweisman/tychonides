# Could Tycho predict a Mars observation he set aside?

Tycho wanted to know whether Mars came nearer than the Sun. He chose stars that would let him see a change between evening and morning. His log records the angles, his reasons for choosing a star and sometimes his doubts about a sight. [What he concluded in 1584 and 1588](tycho-mars.md#what-tycho-concluded-about-mars)

Try covering a group of readings in the log. Can the other observations of the same star tell us what is under the cover? Repeat the exercise for two distances. Use Tycho’s adopted mean solar distance of **1,150 Earth radii** and a second distance **20 times as great**. The [Danish tables](longomontanus-mars.md) supply the changing proportion of the Earth–Mars distance to the mean solar distance. These are tests we can make today with the historical numbers.

**The two campaigns give different answers.** With Tycho’s stellar refraction table, the longer distance predicts the missing angles more closely in 1582–83. In 1587 the shorter distance does better. That later result rests on two stars that point in different directions. At Greenwich, Flamsteed’s two scales favor the longer distance when we use his refraction table.

[Predictions by group](figures/optical/sessions-errors.csv) · [Greenwich changes](figures/optical/sessions-greenwich.csv) · [All comparisons](figures/optical/sessions-scores.csv) · [Reproduction](#reproduction)

## How closely could he repeat a sight?

When he wrote to Peucer in 1588, Tycho described measurements to a quarter or half an arcminute, **15″ or 30″**. How does that compare with the record? Group the eligible entries by star, night, session and identical recorded time. Nine groups in the first campaign have more than one numerical entry. Their spans in increasing order are **0″, 15″, 30″, 30″, 30″, 60″, 120″, 120″ and 300″**. The last is precisely the group that [Tycho questioned for wind and faintness](refraction-parallax.md#the-observations-tycho-questioned). None of the 31 entries selected for 1587 shares a clock label in this way.

The median span is 30″. A span is the largest reading minus the smallest. Shared times may represent a run of observations. A value described as repeated may have only one catalog entry. The nine spans cannot supply an independent error for every reading or detect an offset common to one instrument. [The nine groups and their source identifiers](figures/optical/sessions-clocks.csv) · [Tycho’s independent checks](tycho-mars.md#how-tycho-judged-a-measurement)

## How the test works

1. Keep the previously selected [152 distances in 1582–83](mars-parallax-1583.md#from-the-log-alone) and [31 in 1587](mars-parallax-1587.md#from-the-log-alone), including the wind warning. For each star group its readings within each observing session. This gives 58 group means in the first campaign and seven in the second.
2. At each clock compute the direction of Mars, the star and the local vertical from historical tables. For a proposed distance, move Mars’s direction from Earth’s center to the observer and bend both rays according to the trial refraction rule. The change in the angle between them is the correction. Subtract it from the measured separation.
3. Cover one session. Fit the change in corrected separation against time using the other sessions of the same star in its block of nearby nights. Each session mean receives equal weight. Use a line for two nights and a quadratic for longer blocks. Average each power of time over the actual clocks in each group. Each star gets its own curve, so no other star in the withheld session supplies a measurement to the fit.
4. Predict the covered group and add its calculated correction back. Subtract that prediction from the measured mean. Repeat for every group. For the main comparison require the entire covered group to fall between earlier and later readings of the same block. The separate calculation for all groups also asks the curve to predict beyond its endpoints.

This is a retrospective test. We knew the [earlier fits to the full samples](refraction-parallax.md). The missing angles play no part in fitting their own motion curve. The geometry used for the correction comes from tables whose authors knew Tycho’s observations. Prediction errors share training observations. Counts of groups and nights describe the coverage and cannot be treated as independent votes.

## The ten nights with observations on both sides

In 1582–83, 38 groups on ten nights have an earlier and a later comparison. Each entry below is the root mean square (RMS) error in the predicted **Mars–star separation**, in arcseconds. The zero column keeps refraction and turns off parallax. The last column counts nights on which the 20-fold trial gives a smaller sum of squared errors than 1,150.

| Refraction | Zero parallax | 1,150 | 23,000 | Nights closer at 23,000 |
| --- | ---: | ---: | ---: | ---: |
| None | 123.3 | 196.4 | 124.4 | 8 |
| Tycho’s stellar table | 107.6 | 183.6 | 108.6 | 9 |
| Tycho’s 41 Spica sights | 107.3 | 182.4 | 108.3 | 9 |
| Flamsteed | 110.0 | 181.0 | 110.7 | 8 |
| Bennett, standard air | 109.8 | 180.8 | 110.5 | 8 |
| Half the solar excess on Mars | 113.3 | 147.4 | 111.4 | 7 |
| Full solar excess on Mars | 146.0 | 130.6 | 142.2 | 5 |

The **last row reverses the RMS comparison**. It keeps the stellar table for the stars and uses the solar table for Mars. The median absolute error still favors the longer scale, 67.9″ against 76.5″. Include the groups at the ends of the blocks and the RMS errors become 225.8″ at 1,150 and 195.9″ at 23,000. Thus this reversal depends on the error measure and the selection. The solar rule contains an assumed solar parallax. Its transfer to Mars is a sensitivity test.

With Tycho’s stellar rule, 18 and 20 times his distance give 108.8″ and 108.6″. Even zero gives 107.6″. Distinguishing a very large shift from a small one is easier than finding the size of that small shift.

## Why the answer changes in 1587

Before comparing the predictions, look at [how Tycho’s observers checked the refraction of Mars](march-refraction.md). On March 10 they matched an earlier height of Mars with Arcturus and measured Spica against Regulus. The calculation there follows both rays at each setting. The errors below include the additional uncertainty of predicting the planet’s motion.

For the ten late Arcturus readings, the [direct calculation](refraction-checks.md#two-ways-to-ask-how-much-disappeared) gives a mean shift of just +13″ on Tycho’s scale. The two distances still predict angles 221.5″ apart. Here the starting angle comes from other nights. Moving the trial distance changes the corrections on those nights too. That is why the difference between the two errors below is slightly different, 227.2″.

These are **all three** groups with observations on both sides. A positive error means the log gives a wider angle than the prediction. The last two columns use Tycho’s stellar table.

| Night beginning | Star and session | Readings | Error at 1,150 | Error at 23,000 |
| --- | --- | ---: | ---: | ---: |
| March 10 | Regulus near the meridian | 3 | −108.4″ | −235.7″ |
| March 10 | Arcturus toward setting | 10 | −185.7″ | +41.5″ |
| March 12 | Regulus in the evening | 4 | +359.6″ | +781.6″ |

For example, cover the March 12 group. Its recorded mean is 106,053.75″. The two predictions are about 105,694″ and 105,272″. Both underestimate the angle. The shorter distance comes closer. On Arcturus the longer distance comes closer.

There are only **two independent differences available after fitting motion** in the algebra of this test. Four Regulus means determine three coefficients with one difference left over. Three Arcturus means determine two coefficients with one left over. The two Regulus errors are multiples of the same difference. The March 12 prediction also amplifies errors in the input means. Its error would have 4.46 times the standard deviation of a single group mean if those means had equal independent errors. The corresponding factors on March 10 are 1.35 and 1.30.

### Give each star block equal weight

As an additional check, divide each error by its amplification factor, average the squares within each block and then give each block equal weight. For prediction weights *w* on the other means, the factor is √(1 + Σ*w*²). This follows from adding the variance of the withheld mean to the variance of its prediction. The assumption of equal independent errors is a trial. The resulting values below are adjusted RMS errors in arcseconds.

| Correction | Ordinary RMS at 1,150 | Ordinary RMS at 23,000 | Adjusted at 1,150 | Adjusted at 23,000 |
| --- | ---: | ---: | ---: | ---: |
| Tycho’s stellar table | 241.9 | 471.9 | 115.8 | 125.9 |
| Tycho’s Spica sights | 192.6 | 397.4 | 128.4 | 104.4 |
| Flamsteed | 161.6 | 334.8 | 134.5 | 88.4 |
| Bennett | 166.2 | 360.9 | 124.3 | 94.9 |
| Full solar excess on Mars | 550.8 | 821.2 | 148.4 | 263.5 |

The shorter scale still has the smaller error with the printed stellar rule. **Changing to Tycho’s measured Spica curve reverses the adjusted comparison.** In 1582–83 the same adjustment leaves the longer scale ahead under both stellar treatments. A further observation of one of these stars on a neighboring night would give an extra check on the assumed motion. [The limits of the February observations](optical-scale.md#the-missing-neighboring-night-in-1587)

### Why this differs from the earlier fit

The [original test](refraction-parallax.md#what-changed-in-1587) minimizes residuals on individual readings used in the fit. Here we predict omitted session means. Even keeping the earlier fixed 25″ and 302″ trials and their original approximate directions, the three withheld means give 439.2″ and 204.8″ RMS with Tycho’s stellar table. The change in weighting and prediction task matters before we even introduce the dated distances.

## What would Flamsteed have seen?

Use the [30 paired Greenwich settings](diurnal-mars.md#reading-both-campaigns-the-same-way) on two nights in 1679 and 1681. Predict the morning minus evening change against each star. Six such changes are available on each instrument scale. These intervals lack enough neighboring observations to estimate the motion in the same way, so the Danish tables also supply that motion. No parameters are fitted to these changes. Each cell gives RMS error in arcseconds.

| Refraction | Screw at 1,150 | Screw at 23,000 | Diagonals at 1,150 | Diagonals at 23,000 |
| --- | ---: | ---: | ---: | ---: |
| Tycho’s stellar table | 184.0 | 66.3 | 205.5 | 64.0 |
| Tycho’s Spica sights | 188.9 | 47.0 | 210.5 | 46.1 |
| Flamsteed | 204.4 | 19.5 | 225.4 | 26.8 |
| Bennett | 203.2 | 20.8 | 224.3 | 27.4 |
| Full solar excess on Mars | 153.3 | 186.9 | 162.9 | 171.0 |

The solar substitution again gives the shorter scale a smaller error. Its residuals on both scales are much larger than those using Flamsteed’s own table and the longer distance. The screw and diagonals are two readings of the same settings. Neither a second observation nor a new distance measurement comes from reading the same instrument twice. [The discrepancy between its scales](optical-scale.md#what-changes-through-the-night)

## Reproduction

Run the [analysis](../examples/mars_sessions.py) with NumPy and SciPy.

```sh
python examples/mars_sessions.py docs/figures/optical
```

For each sight, compare [six distance scales](tycho-mars.md#how-does-the-scale-change-the-angle) using Longomontanus’s annual radius as directed. Divide the projected distance by the mean annual radius and by the cosine of the modeled latitude to get the spatial ratio. The trial columns are `early` (1,142), `tycho` (1,150), `danish` (1,288), `ten` (the 10″ boundary), `x18` (20,700) and `x20` (23,000). For each sight the Mars horizontal parallax is arcsin of the reciprocal of the distance in Earth radii. The 1,150 predictions range from 205.8″ to 274.1″ in the first campaign and 270.8″ to 271.2″ in the second. The fixed controls `fixed25` and `fixed_log` use the earlier frozen projection and 25″ or the campaign reference of 286″ or 302″. All ten [atmospheric treatments](refraction-parallax.md) enter the downloads. No radar, modern planetary ephemeris or modern stellar position enters.

In contrast, [simulated simultaneous views](optical-baseline.md) isolate the effect of a change in viewpoint without having to estimate the overnight motion of Mars. Comparing distances alone cannot distinguish physical systems with identical relative positions.
