# Could Flamsteed check the accuracy of his sextant?

John Flamsteed expected the weight of the moving arm to affect its reading as he tilted the sextant. He left room on the brass arc for diagonal divisions, added them in December 1677 after detecting wear, and compared the two scales. He also described rejecting or repeating doubtful settings. [His account, pp. 41–44](https://www.e-rara.ch/download/pdf/13662665.pdf#page=40) · [How the instrument worked](https://www.royalobservatorygreenwich.org/articles.php?article=937)

**A correction learned from fixed stars improves agreement on other fixed stars but makes it worse on Mars.** A correction for tilt derived on either of two Mars nights also fails on the other. We can measure disagreement quite well. Which scale comes closer to the true angle remains open.

[Every paired setting](../examples/greenwich-pairs.csv) · [Results by object, degree and year label](figures/optical/offsets.csv) · [The 54 investigations](optical-program.md) · [Photographic test](optical-baseline.md)

## Can the fixed stars calibrate the planet readings?

At every eligible Greenwich setting in *Historia Coelestis Britannica* I, subtract the angle on the diagonal scale from the angle tabulated for the screw. Both readings belong to one pointing. The true separation, changes of atmospheric refraction common to that pointing and the planet’s motion drop out. That also makes any error common to both scales invisible.

The [earlier comparison](flamsteed-parallax.md#do-the-scales-also-disagree-on-fixed-stars) restricted the stars to the short arcs used for Mars. Here all sizes count. Use one line with both angles exact and an explicit degree sign on each. Of the **7,652 pairs**, 5,702 identify the sextant in the instrument field. The other 1,950 are solar and lunar settings with the same scale fields, kept separate by body. The 3,066 fixed-star settings occupy 116 table headings. Their median signed difference is +11″. In 53 cases the absolute difference exceeds a minute. These are surviving printed numbers. Their count cannot tell us how many observations Flamsteed rejected.

Some differences are far too large to interpret as ordinary reading precision. For instance, the entry for Mars and Saturn on line 9787 has 24°11′50″ and 52°25′42″. Keep even these entries in the inventory. Summarize the typical discrepancy by the median absolute difference. This choice limits the influence of extreme values without declaring which readings are wrong.

For each test setting, take the whole degree on the diagonal scale and predict the signed gap from the median of fixed-star settings in the same degree, excluding the entire test table. Subtract the prediction. Each row below uses identical settings before and after. A reduction in discrepancy only establishes agreement between scales.

| Object | Settings with controls | Before, ″ | After, ″ |
| --- | ---: | ---: | ---: |
| Fixed stars | 3,064 | 17 | 13.5 |
| Mars | 324 | 12.5 | 15 |
| Venus | 958 | 13 | 16 |
| Moon | 1,802 | 12 | 13 |

[Table exclusions](figures/optical/table-control.csv) · [Exclude shared date labels too](figures/optical/control.csv)

Requiring a complete date label and also excluding that date gives 17″ to 14″ on 2,395 star pairs and 13″ to 16″ on 302 Mars settings. Dates in that test are provisional. The first comparison needs no dates. Both comparisons use the diagonal reading to choose the degree. Close to a boundary an error in that reading could move a pair to another group. A whole degree also contains many divisions, so these checks cannot identify one defective mark.

## What changes through the night?

For each setting with a reviewed clock, take the same signed gap as above. Split at 12 hours from apparent noon. Compare medians for the two parts of each night. These summaries do not require a theory of either body.

| Journal date | Body | Settings before / after midnight | Before, ″ | After, ″ | Change, ″ |
| --- | --- | ---: | ---: | ---: | ---: |
| January 14, 1679 | Mars | 8 / 8 | −18 | +36 | +54 |
| January 23, 1681 | Moon | 12 / 13 | −1 | +41 | +42 |
| March 9, 1681 | Mars | 7 / 7 | +16 | +7 | −9 |

[Reviewed intervals](figures/optical/reviewed.csv) · [Clock and scale inputs](../examples/flamsteed-inputs.csv)

On γ Leonis alone the mean gap went from −13.5″ to +37.4″ in January 1679. That accounts for the full **50.9″** disagreement in the [measured overnight change](diurnal-mars.md#reading-both-campaigns-the-same-way). A constant error would cancel. A changing offset survives. The lunar comparison shows a change on another night, while March goes the other way. Different stars and arcs enter the medians, so these shifts cannot all be attributed to time.

A [separate screen](figures/optical/sessions.csv) requires an explicit apparent hour on the same line and at least two settings on either side of hour 12 under one date label and body. Only two groups pass. Even the Venus group has hours above 22 followed by hours below 4. It cannot establish the order of two observing sessions without further review. No fixed-star group passes this strict rule.

### A problem with year headings

The catalog labels 25 paired readings in Part II, p. 16 with 1676. Both [Munich copy one](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=80) and [copy two](https://www.digitale-sammlungen.de/en/view/bsb10866142?page=78) print **MDCLXXVIII** over April 11 and **MDCLXXIX** over February 26. On [p. 7](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=71), the year 1677 at the top of the page gives way to 1678 before January 22 and to 1679 before February 17. Carrying the top year down the whole column would put both groups before the diagonals were added.

Checking every complete date label before December 1677 on the paired fixed-star readings finds **237 conflicts on 14 pages**, including the 25 on p. 16. The [19 printed headings](../examples/greenwich-headings.csv) assign 39 settings to 1678, 182 to 1679, two to 1680 and 14 to 1681. All fall after the addition of the diagonals. The [input table](../examples/greenwich-pairs.csv) keeps the catalog date in `claim`, the verified alternative in `printed` and the date used for grouping in `day`. The release remains unchanged.

The date-independent comparison above is unaffected. The dated comparison still gives the same median discrepancies for stars and Mars. Another 667 star pairs lack complete dates under the selection rule. The later date labels have not had the same systematic review. These year counts cannot establish an annual wear rate. The paired columns alone also lack a recorded direction of the final screw movement. The order of successive angles cannot establish whether the observer backed up and approached the mark again.

The [Mars-night review](leo-controls.md) checks a further 16 year headings. It finds no dated pair of stellar readings on January 14, 1679. Of 13 candidates for March 9, 1681, eleven stand. A search of every March 9 adds a morning comparison of Altair and Rasalhague, bringing the dated count to twelve. [Checking the 667 incomplete dates](leo-controls.md#what-did-the-667-incomplete-dates-conceal) adds eight from [p. 59](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=123), giving **20 settings that night**. Even then the stars and Mars occupy different parts of the sextant arc. The revised years change 30 stellar predictions and two Mars predictions in the test excluding the same date and table. Its reported medians stay the same.

### Can the previous years predict the next setting?

For each setting with a date label, use only fixed stars from **earlier labeled years** on the same instrument in the same degree band. Take one median screw-minus-diagonal gap per date, then the median of those medians. Require three earlier dates. Subtract this prediction from the gap on the later setting. This trial retains the heading corrections above. An error in another year label can still move a setting between samples.

| Target | Settings | Median absolute gap before | After | RMS before | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed stars | 1,524 | 17″ | 16″ | 95.5″ | 94.6″ |
| Mars | 213 | 13″ | 15.25″ | 21.3″ | 21.6″ |
| Jupiter | 291 | 12″ | 19″ | 21.5″ | 23.8″ |
| Saturn | 280 | 12″ | 15.1″ | 18.9″ | 23.5″ |
| Venus | 788 | 13″ | 17.6″ | 21.3″ | 23.7″ |

The stellar improvement does not carry over to these four planets, even with the years separated. Keep both readings of the instrument. Matching a degree band leaves the particular division, orientation and direction of approach uncontrolled. No annual wear rate follows from this test. [All 3,306 eligible settings, including Mercury and comets](figures/optical/greenwich-transfer.csv) · [Reproduction](march-refraction.md#reproduction)

**Sensitivity to the later year review.** The table above reproduces the original 19-heading calculation. Applying the [16 further headings](leo-controls.md#reproduce-the-comparison) gives 1,569 stellar predictions with a median absolute residual of 15″ and 210 Mars predictions with 16″. Jupiter gives 19.5″, Saturn 16.25″ and Venus 17.875″. The earlier-year sample depends on which settings count as earlier. The [counts and changes by body](figures/optical/leo-controls-impact.csv) retain both versions for comparison.

## Does tilt predict the discrepancy?

Use the two reviewed Mars nights and the same 30 pointings as the [historical distance study](diurnal-mars.md). Take directions from Tycho’s stellar catalog and Longomontanus’s tables, with the local vertical from apparent time. These give an approximate orientation of the sight lines. They do not fix the mechanical loading.

Try each telescope in turn as the moving one. For fixed direction *f* and moving direction *m*, the unit tangent toward increasing separation points along (*f* · *m*) *m* − *f*. Project local downward gravity onto that tangent. A third trial uses the absolute projection of the vertical onto the normal of the plane through both sights. On one night fit a constant and a slope against that one variable. Apply both coefficients unchanged to the other night.

| Night kept out of fit | No correction | Training mean | Mars moves | Star moves | Plane normal |
| --- | ---: | ---: | ---: | ---: | ---: |
| January 1679 | 28.4 | 29.5 | 32.0 | 32.1 | 32.1 |
| March 1681 | 18.8 | 16.0 | 28.9 | 28.2 | 32.0 |

Numbers are root mean square errors of the predicted gap in arcseconds. All three tilt rules increase error on both withheld nights. This only tests a straight line fitted to two distinct groups of observations. A record of the actual orientation, adjustment direction and observer on each setting could distinguish other mechanisms. [Orientations](figures/optical/inclination.csv) · [Fits and predictions](figures/optical/prediction.csv)

## Was the Derby instrument different?

Yes. In September 1672 the small separations at Derby were measured with a telescopic micrometer. There was no Greenwich sextant yet. The scale of about 0.830″ per part at [Towneley](flamsteed-parallax.md#towneley-and-derby-in-1672) belongs to a separate instrument setting and observer.

For each Derby reading, divide the converted angle by the number of parts. Predict each angle from the median of the other rates on the same date. The main group is near **0.359″ per part**. On September 26 seven of nine conversions agree within 1.1″. The A–s distance differs by −7.9″ and the last evening Mars–s entry by −10.6″. On September 28 all five comparable conversions agree within 0.42″. The last row explicitly specifies a smaller telescope and gives 0.687″ per part. Keep it apart. These checks measure consistency of conversion, without independently calibrating the micrometer.

[Reported pairs](../examples/derby-micrometer.csv) · [Conversion tests](figures/optical/micrometer.csv) · [Printed page 16, Part I](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=32)

### What the diagrams resolve

The margin points to [figures 30 and 31, second Munich copy](https://www.digitale-sammlungen.de/en/view/bsb10866142?page=55). The evening triangle labels the stars *p* and *s*. The second triangle labels them *A* and *s*. The [adjacent text and numerical rows](https://www.digitale-sammlungen.de/en/view/bsb10866142?page=34) use *p* and *s* in the second series. The stellar list below distinguishes P, S and A as 27, 28 and 29. Even the evening block includes an A–s entry. The diagrams add evidence of a label conflict. They supply no unique key for changing the rows. Their drawn lengths have no role in this calculation.

The [November letter](https://doi.org/10.1098/rstl.1672.0056) gives a bound below 30″ for Mars. [Flamsteed’s recollection](https://www.e-rara.ch/download/pdf/13662665.pdf#page=31) gives 25″. [Eric Forbes, pp. 126–129](https://adsabs.harvard.edu/pdf/1976JHA.....7..124F#page=3), reconstructs 22″ and attributes the motion to Hecker’s tables. His triangle uses a star separation of 32′23″. The September 28 p–s line gives 32′27″. Keep these accounts distinct until the stars, limb corrections, epochs and reductions can be traced together.

A [July 27, 1672 letter to Oldenburg](https://makingscience.royalsociety.org/items/el_f1_89/letter-from-john-flamsteed-to-henry-oldenburg-dated-at-derby) identifies a plan for the September observations using Hecker and Streete. The Royal Society lists the associated figure as LBO/5/313. It predates the observations. It could help identify the intended stars, but cannot certify the September settings or the reduction ultimately used.

Multiplying by the [Danish distance ratio](diurnal-mars.md#what-did-flamsteed-claim) of 0.4503 gives 9.91″ from 22″ and 11.26″ from 25″. Neither multiplication identifies Flamsteed’s actual ratio. Mistaking one scale for another or fitting the star names to the desired parallax would settle the question in advance.

## Which of Tycho’s sessions matter together?

Start with the [152 distances and ten blocks](mars-parallax-1583.md#from-the-log-alone). Estimate motion and parallax together, using a line for two nights and a parabola for longer blocks. Keep one parallax for all blocks. Hold the approximate direction of Mars fixed within the run for the projection and refraction. Here we omit a complete session across **all** its stars. The earlier [influence check](mars-parallax-1583.md#which-blocks-rest-on-one-session) identified the sessions by their effect within individual star blocks.

| Session left out | Distances retained in fit | Mars parallax, ″ | Session error, ″ |
| --- | ---: | ---: | ---: |
| None | 152 | −37 | 48 |
| December 29, first | 150 | −40 | 49 |
| January 18, first | 144 | −26 | 72 |
| January 18, fourth | 140 | −7 | 51 |
| February 7, first | 144 | −40 | 56 |
| All four | 118 | +40 | 41 |

[Refits](figures/optical/tycho.csv) · [Tycho’s log, volume X](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=405)

- **December 29, 1582, p. 177.** Tycho specifies the radius for the 7h40m distance and repeats it seven minutes later. His warning about passing clouds follows the next morning’s observations. It cannot automatically be assigned to the earlier pair.
- **January 18, 1583, p. 244.** The [evening entry](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=572) explicitly questions the armpit star. It was faint, and wind shook the instrument. The same warning need not apply to the brighter stars.
- **January 19 before dawn, pp. 244–245.** This is session four of the night that began on January 18. The first lower-head group is at 3¾ hours. The radius is specified only for the later group beginning at 6⅓ hours. The next noon check puts the clock 2m20s fast.
- **February 7, p. 248.** The [five evening Regulus settings](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=580) span ten minutes and half an arcminute. Tycho discusses the change from stationary to direct motion. The clarity warning belongs to a morning observation.

Only the first January session has a specific warning for the influential star. The joint omission removes one whole block from eligibility. Selection depended on the readings and the fitted sign changes. The +40″ result measures sensitivity. It has no special claim to be the preferred distance. Session errors use the same leave-one-session-out procedure as the original study. A negative fit indicates a displacement in the opposite direction.

### The missing neighboring night in 1587

The [February 23 star in Virgo](mars-parallax-1587.md#from-the-log-alone) has four evening readings and two before dawn. The [printed entries, XI, pp. 181–183](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=612), show no daypart on February 21. The following noon check reports a clock 20 seconds slow. February 26 is headed morning and mentions clouds. No evening time has been assigned to it.

Two extensions illustrate the cost of relaxing the rules. Treat February 21 conditionally as evening and fit a line through the two nights. The signed result is −304″. Use February 27 instead, four days away, and it is −356″. Use both with a quadratic trend and it is −325″. The projection uses a common direction at the middle of the February 23 night, with Tycho’s refraction table. The evening readings start at only 9° altitude. These are tests of the clock, refraction and smooth-motion assumptions. None yields a physical distance. [Inputs and fits](figures/optical/february.csv)

### Do short arcs and similar altitudes help?

Use the [same complete evening and morning groups](diurnal-mars.md#calculation-and-limits) with the *Astronomia Danica* as directed and Tycho’s refraction table. For the short-arc test require every reading in the interval to be under 13°, the upper limit used in the earlier Greenwich comparison. For the altitude test require the two mean geometric altitudes of Mars to differ by at most 5°. Fix these limits before refitting. The coefficients here are signed **solar** parallaxes under the Danish distance ratios.

| Campaign | Selection | Intervals | Nights | Solar fit, ″ | Range omitting one night, ″ |
| --- | --- | ---: | ---: | ---: | ---: |
| 1582–83 | All | 17 | 8 | −31 | −48 to +14 |
| 1582–83 | Short | 9 | 5 | −71 | −105 to +9 |
| 1587 | All | 4 | 2 | −50 | −234 to +64 |
| 1587 | Short | 2 | 2 | −184 | −234 to +136 |

The altitude test leaves just one interval in each campaign. Only March 10, 1587 meets both limits. Its six settings against HIP 57632 leave −68″ after motion and refraction. The predicted shift is −0.50″ per arcsecond of solar parallax. Their quotient gives +136″ from a single interval with no second night to test it. The 1582–83 sample has no interval meeting both limits. Short arcs alone still allow either sign when a night is left out. [Every interval](figures/optical/stars.csv) · [All eight selections](figures/optical/star-tests.csv)

### How often would a small shift stand out?

Use the original 1582–83 clocks and fitted residuals. Give all residuals in one session a common random sign. Multiply their sum of contributions to the fitted coefficient by that sign, independently for 28 sessions. Add the known trial parallax. This is equivalent to refitting a linear model with the same design and those signed residuals. The first 20,000 null draws set a one-sided 95th percentile of 34.1″. The other 20,000 give the following detection frequencies.

| Injected Mars parallax | 0″ | 10″ | 25″ | 60″ | 120″ | 286″ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Above threshold | 5.1% | 13.8% | 35.1% | 87.8% | 100% | 100% |

[Simulation results](figures/optical/recovery.csv). These are conditional frequencies for a fixed design. Fitted residuals can understate error at influential sessions. Persistent bias, changes of the fitted trend on omission and correlations between sessions are absent. The much wider omission errors above are a reason to retain both checks.

The [separate refraction study](refraction-parallax.md) tests whether a change of correction can account for the 286″ prediction. It includes Tycho’s Spica measurements and applies the same rules to Flamsteed’s observations.

## Which evidence requires a moving Earth?

For 30 Greenwich settings, compare the sight line from site to Mars in Earth-centered axes with the same line constructed by subtracting the site and planet vectors measured from the Sun. Rotate the resulting line and star direction together to keep the zenith on a fixed meridian. The greatest difference in star separation is below 0.000001″ at all three trial solar parallaxes of 5″, 10″ and 180″. The calculation treats stars as directions at infinity. It tests a change of origin and axes with the same relative positions. It cannot distinguish different physical laws of motion. A separate prediction from each historical theory would require its own tables and epochs.

## How to reproduce the checks

Run the [calculation](../examples/optical_scale.py) from the project root with NumPy and SciPy.

```sh
python examples/optical_scale.py docs/figures/optical
```

Append `--catalog downloads/tychonides.sqlite` to check the Greenwich, Derby and added February selections against [1.4.15](../resources/catalog/README.md). Angular columns are in arcseconds except the degree bins and the longest arc and change in altitude in the comparison-star table, which are in degrees. The scale column is arcseconds per micrometer part. The field `table` is the heading line in the edition. Join results on `line` to recover the two public catalog identifiers. The observer information here attributes the January Mars work to Flamsteed and Halley together. It cannot separate their individual effects.

The analysis uses historical angles, clocks and tables. No radar ranges or modern planetary ephemerides enter the fits, reference values or calibrations. HIP numbers identify the stars. Tycho supplies their directions. A shared helper loads a separate modern star table on import. The [independence test](../tests/test_optical_scale.py) regenerates the results with those coordinates cleared, modern predictions disabled and the reference distance conversion unavailable. The [independent historical checks](optical-program.md#other-observers) use separate published inputs. The [photographic trials](optical-baseline.md) use synthetic directions only.
