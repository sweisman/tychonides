# What changes between the instrument and the published position?

Tycho measured Mars against the same stars at different hours. How much of the change came from Mars itself, and how much came from the observer’s changing position? The [historical experiment](mars-parallax-1583.md) depends on the scale of the instrument, the clock and an allowance for motion. A modern micrometer experiment makes the effect of changing each assumption measurable.

The meridian catalogs raise a related question. When two publications give positions for the same object, what has changed between them? The following comparisons keep each program’s reductions and time conventions separate. [Source descriptions and limits](data-sources.md#modern-observing-programs) · [Data and reproduction](#reproduction)

[Mars](#mars-and-the-micrometer) · [Reference frame](#the-origin-of-right-ascension) · [Phase](#phase-and-the-tokyo-residuals) · [Repeated publications](#shared-transits-and-printed-precision) · [Brightness](#brightness-by-season) · [Images](#the-cadence-of-mars-images)

The [follow-up calculations](modern-followup.md) compare individual coordinate fields and the effect of motion between sites. They also test which Mars settings matter and how the chance of a reported magnitude varies with the position of the Sun.

## Mars and the micrometer

**A 1% increase in angular scale changes the inferred distance by as much as 9.51% in the 2001 experiment and by 0.99% in 2003.** In 2001 the observers supplied the planet’s motion independently. In 2003 they measured it with the same instrument.

The [John J. McCarthy Observatory’s 2001 report, p. 15](https://www.mccarthyobservatory.org/pdfs/pm020102.pdf#page=15) gives five pairs of micrometer readings. For each, take the early and late absolute dial differences, subtract the late from the early and multiply by 277 arcseconds per turn. Subtract 46″ per hour times the interval between the two EDT clocks across midnight. The remaining angle, in radians, divides the published chord length to give a distance in miles.

| Pair | Change (″) | Motion (″) | Remaining angle (″) | Distance (million miles) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 160.66 | 129.57 | 31.09 | 14.16 |
| 2 | 144.04 | 130.33 | 13.71 | 32.29 |
| 3 | 182.82 | 131.87 | 50.95 | 8.78 |
| 4 | 146.81 | 131.10 | 15.71 | 28.33 |
| 5 | 163.43 | 131.87 | 31.56 | 14.18 |

The second pair leaves just 13.71″ after removing 130.33″. Increasing the scale by 1% adds 1.44″ to this small remainder and reduces the distance by 9.51%. The report’s simulated parallaxes, 11.83″ to 12.48″, are separate checks. The five pairs share a calibration and motion allowance.

In [Parker Moreland’s 2003 report, pp. 3–4](https://www.mccarthyobservatory.org/pdfs/pm031117.pdf#page=3), the 12 calibration differences average **0.0606917 inch**, with sample standard deviation 0.0002234 inch. The published mean is 0.06072 inch. We use the 595″ separation divided by the mean of the recorded settings, preserving the small difference from the published scale.

| Series | Settings paired | Recalculated mean (″) | Reported mean (″) |
| --- | ---: | ---: | ---: |
| Early | 10 | −24.22 | −24.2 |
| Late | 11 | +130.48 | +130.4 |
| Following evening | 10 | +495.97 | +495.8 |

Subtract the Mars setting from the star setting. The interval between the early and late mean clocks is 6.07087 hours. Use the change between the two evenings divided by their elapsed hours for the motion rate. Over the shorter interval the observer measured a change of 154.69″, of which this rate accounts for 131.83″. The remainder is 22.87″. With a chord of 5,928 miles times the sine of 7.5° per elapsed hour, the inferred distance is **38.16 million miles**. The report gives 38.1 ± 4.0 million miles.

![Changes in Mars distance under three separate 1% increases. A larger scale lowers the inferred distance. A larger baseline or motion correction raises it.](figures/modern-mars.png)

In 2003 a scale change multiplies both measured angles, including the motion term. Changing the rate alone by +1% instead increases the distance by 6.12%. A baseline increase of 1% increases every estimate by 1%. These are controlled sensitivities. They assign no probability to the perturbations. The calculation retains full precision through the final division, so results can differ from calculations using the printed intermediate values. [Distances, simulations and sensitivities](figures/modern-mars.csv) · [Calibration and means](figures/modern-calibration.csv)

## The origin of right ascension

How much would a change in the reference stars move the same published position? Compare [Tycho’s construction of an origin](zero-point.md) with the two reference systems reported in [USNO W1J00](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/334).

W1 gives 4,322 absolute-minus-Hipparcos right ascension differences and 4,087 declination differences across 4,383 rows. Their separate medians are +0.015 seconds of time and −0.05″. For a small shift at declination δ, multiply the first component by 15 cos δ to obtain arcseconds eastward. Combine it in quadrature with the northward component on the **4,026 rows with both**. The median length is **0.236″**, with a range of 0.043″ to 0.567″.

![Median length and full range of the frame change for 17 bodies and five combinations of the two limb codes for Venus.](figures/modern-frames.png)

The median for 233 paired Mars entries is 0.201″. Among the Venus limb combinations with more than one entry the medians range from 0.236″ to 0.261″. The figure retains the printed right ascension and declination limb codes. Differences between groups can also reflect which dates and directions were observed. The ranges show the spread of the published shifts. W2J00 supplies no equivalent paired frame differences. [Component values, limb codes and event identifiers](figures/modern-frames.csv)

## Phase and the Tokyo residuals

Does the reported difference from a computed position vary with the correction already made for the illuminated part of the disk? In [Tokyo PMC88](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/188), all 664 rows carry both corrections and both observed-minus-computed differences. We use the published signs and do not apply the correction again.

![Correction against observed minus computed by year. Jupiter shows a negative association on both axes. Mars shows a less consistent pattern.](figures/modern-phase.png)

| Target | Rows | Right ascension correlation | Declination correlation |
| --- | ---: | ---: | ---: |
| Jupiter | 98 | −0.688 | −0.535 |
| Mars | 79 | −0.218 | +0.185 |

These are Pearson correlations within a target and coordinate. For Jupiter the annual right ascension correlations in 1986–88 are −0.84, −0.85 and −0.35. For Mars the three years contribute 49, 3 and 27 rows. Season, observing geometry, common reduction and the applied term itself can couple the two axes of each plot. These associations cannot isolate a physical cause. Several other targets have constant corrections, which admit no correlation. The [664 rows](figures/modern-phase.csv) also preserve the 450 available magnitude differences in their own units.

## Shared transits and printed precision

Could several meridian instruments supply a single series of Mars positions? We first counted the dates on which comparison is possible. For a Julian date we take the integer part after adding one half, retaining the recorded time scale. This identifies a calendar day within each table. Two observations near midnight may receive different labels in different scales.

| JPL series, Mars only | UT span | Epochs | Both coordinates usable | Limb code pairs |
| --- | --- | ---: | ---: | ---: |
| Washington 9-inch | 1913–1944 | 235 | 234 | 1 |
| Washington 6a | 1926–1976 | 654 | 639 | 1 |
| Herstmonceux | 1958–1982 | 288 | 263 | 9 |

Washington 6a shares 29 Mars day labels with the 9-inch series and 40 with Herstmonceux. The latter two do not overlap in time. The two Washington series carry limb codes 0/0. Herstmonceux records 243 Mars epochs with 6/6 and 45 with other pairs. All three use equinox codes 0/0 here. A common position residual would still require documented limb corrections, reduction frames and clock conventions. In particular, the 832 Washington 6a residual pairs [lack an established numerical scale](../resources/catalog/README.md#inspect-native-jpl-residual-fields).

![Mars observing years and availability of coordinate fields in Washington records. Both publications supply a usable value for 632 of 720 candidate fields.](figures/modern-coverage.png)

The 360 catalog links between Washington 6b/6c and USNO W1/W2 are **candidate Mars repetitions**, based on site and encoded epoch. The JPL files specify UT and the USNO files UT1. Of their 720 coordinate fields, 632 have a usable signed value in both publications, 28 in JPL alone, 30 in USNO alone and 30 in neither. Thirty of the USNO-only cases have an uncertain declination sign in JPL. Two additional uncertain signs coincide with omitted seconds.

Across **all targets**, 350 fields in Washington 6b/6c carry placeholder seconds. For 170 of those fields an identical encoded day and fraction in the corresponding USNO program also lacks the component. Relaxing the screen to the same target and calendar day gives 335 single candidates with the omission, three days with two candidates of which one has the omission, one day with a complete component, and eleven without a candidate. These counts agree with the [audit’s 338 omissions](catalog-record-audits.md#audit-of-the-other-works). We leave all competing rows visible. A date alone cannot establish identity or which publication changed a field.

Every JPL Tokyo row (342) and JPL La Palma row (3,904) has a same-target, same-day label in PMC88 or [Carlsberg](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/256), respectively. The 342 Tokyo labels include all the Mars and Jupiter observations in the phase plots. Carlsberg uses TT. Multiple records can share the same day. For an independent-site comparison, Bordeaux and La Palma share 86 such days for Neptune, 64 for Uranus, 18 for Titan and three for Iapetus. These are observing windows. The comparison makes no position matches by angular agreement.

[Yearly instrument and limb counts](figures/modern-instruments.csv) · [Shared day labels](figures/modern-coincidences.csv) · [Candidate links and qualified fields](figures/modern-overlaps.csv)

The [site-specific check](modern-followup.md#which-digits-survive) separates Washington from Black Birch in W2. It identifies 338 same-day omissions at Washington and 12 fields with no same-day counterpart there. At La Palma it compares all 3,904 coordinate pairs, retaining repeated clock readings as groups. The [comparison between sites](modern-followup.md#how-far-did-the-planet-move) uses time windows that can cross midnight.

## Brightness by season

[Carlsberg](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/256) supplies a magnitude for 18,752 of 25,848 positions. Callisto has a magnitude at **264 of 440 epochs**, Titan at **236 of 400**. Similar overall fractions conceal different seasonal coverage.

![Reported and missing Carlsberg magnitudes. Callisto has 98 reports among 111 second-quarter epochs but just 19 among 79 fourth-quarter epochs. Titan has six first-quarter epochs and no magnitude among them.](figures/modern-brightness.png)

For Callisto, 88% of April–June positions include a magnitude, compared with 24% in October–December. Titan has 146 reports among 207 July–September epochs. Without a limiting magnitude and selection procedure, an absent magnitude cannot distinguish a faint target from an omitted measurement. The [quarterly breakdown](figures/modern-brightness.csv) preserves year, program, time scale, coordinate origin, rows with quality marks and the median reported magnitude. Quarter boundaries are calendar months in each program's stated time scale. The 16 positions of Geographos retain their topocentric origin. Tokyo and Carlsberg magnitudes remain separate.

## The cadence of Mars images

Could a sequence of images support a modern counterpart to [Tycho’s Mars track](mars-apparent-motion.md)? The [Las Cumbres archive](https://archive.lco.global/) records here span May 30, 2025 to September 11, 2026. The catalog contains 1,963 versions of 1,962 frames. Grouping by site, telescope, instrument, exact start time, filter and exposure duration gives **982 candidate exposures on twelve UTC dates**.

![Mars exposure groups on 17 site-date combinations at five sites, with much of the coverage concentrated in May and June 2025.](figures/modern-cadence.png)

Of these groups, 980 have levels 0 and 91, including one with an extra version. Two show level 0 alone. A single timestamp on June 14, 2025 carries two filters and stays split. The catalog supplies no pointing coordinates or image pixels, so we can reconstruct cadence but cannot establish the repeated field or a plate solution. [Frame groups and times](figures/modern-exposures.csv)

## Reproduction

From the checkout with the [verified database](../resources/catalog/README.md#quick-start) and analysis dependencies installed, run the [numerical study](../examples/modern_observations.py) followed by the [figure builder](../examples/modern_figures.py).

```sh
python examples/modern_observations.py downloads/tychonides.sqlite
python examples/modern_figures.py
```

Both accept `--output DIRECTORY` to use another location for the tables and figures. The analysis uses the current catalog interpretation and preserves the program-specific identifiers. To recover the readings for a plotted event, select its rows with `SELECT * FROM catalogue WHERE event_id = ?` in SQLite. For JJMO use source IDs `jjmo-2001` and `jjmo-2003` with the pair or series names in `source_entry_id`. For images match `frame_id` in `images`. The day screens compare published labels without converting between time scales. [Historical correction methods](correction-comparisons.md) · [Studies by question](studies.md)
