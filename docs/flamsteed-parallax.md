# Could Flamsteed measure the Sun’s distance through Mars?

John Flamsteed invited Edmond Halley to watch him measure Mars on January 14, 1679. He wanted to determine the parallax of Mars and from it the parallax of the Sun. The planet was moving backward among the stars. Could he see the additional change in direction as the rotation of the Earth carried Greenwich from evening to morning?

**The answer depends on how the same instrument settings are read.** For three stars in Leo, the arcs tabulated from the screw give a horizontal parallax of +34.1″. The diagonal lines give −2.1″. The modern distance corresponds to 13.0″. The difference on the same settings is 36.1″ before rounding the estimates. A negative estimate means that the fitted displacement runs opposite to the predicted direction. The disagreement leaves the solar distance unresolved.

Flamsteed, [*Historia Coelestis Britannica*, I](https://www.digitale-sammlungen.de/en/view/bsb10485039), pp. 149–150, gives his reasons for choosing each star. Dates here follow the Old Style journal. The estimates below are new calculations from the [selected readings](../examples/flamsteed-inputs.csv).

The [comparison with Tycho](diurnal-mars.md) repeats the diurnal method with the Earth-centered tables of Longomontanus for both observers. It asks how the choice of refraction table and instrument scale affects the inferred distance of the Sun.

## What the three stars test

Flamsteed favored short arcs to reduce differential refraction. The bright star in the neck of Leo, γ, had nearly the planet’s declination. At equal distances from the meridian both objects would undergo much the same refraction on each side. Regulus lay near the planet’s vertical in the evening and at nearly the same altitude as Mars in the morning. This made the two geometries quite different. The southern star in the neck, taken here as η from the evening label, offered a check with little difference in ecliptic latitude.

The following changes are morning minus evening in arcseconds. Motion is the predicted change for a geocentric observer. Air is the additional effect of differential refraction at zero parallax. Subtract both from the screw values to obtain the remainder. The last column shows how much parallax at the modern distance would contribute to this particular separation.

| Star | Screw | Motion | Air | Remainder | Expected shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| γ Leonis | +564.9 | +512.4 | +5.2 | +47.3 | +15.3 |
| Regulus | +512.5 | +443.4 | +42.6 | +26.4 | +11.4 |
| η Leonis | +511.0 | +465.6 | +15.0 | +30.4 | +13.6 |

The refraction term for Regulus is nearly four times its expected shift. Omitting refraction raises the screw estimate from 34.1″ to 52.3″. Moving all clocks by one minute in either direction gives 33.6″ to 34.6″. On identical settings the two estimates are +34.1″ ± 3.7″ and −2.1″ ± 10.3″. These formal errors describe scatter among the three stars. For γ Leonis alone, the two scales give changes of +564.9″ and +514.0″. The 50.9″ difference is more than three times the expected shift of 15.3″.

At the modern ratio of the Mars and solar distances the two estimates would imply +23.0″ and −1.4″ at one astronomical unit. That conversion assumes the relative distances independently.

Two fractions on [p. 149](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=213) remain unclear in [both copies](https://www.digitale-sammlungen.de/en/view/bsb10866142?page=211). The first belongs to the star in Ursa Major, which has no morning partner. Its written hour still sets the time for the following rows. The other belongs to γ Leonis at 8h16m and a fraction. The main fit omits that setting. Including it at 8h16m gives +34.20″ and −1.58″. At 8h17m the results are +34.28″ and −1.49″. Either choice leaves the scales far apart.

[Every setting and clock](figures/flamsteed/settings.csv) · [Changes by star](figures/flamsteed/intervals.csv) · [Fits and sensitivity tests](figures/flamsteed/fits.csv)

## What did the calculators use?

The separate *Places of Mars* table, p. 398, gives distances at apparent times 8h42m and 16h41m for January 14. Its [morning minus evening differences](figures/flamsteed/comparisons.csv) are another way to see the size of the refraction correction.

| Star as labeled in the places table | Before correction | Corrected for refraction |
| --- | ---: | ---: |
| Regulus | +505″ | +480″ |
| Leo n | +470″ | +470″ |
| Leo γ | +500″ | +510″ |

For Regulus, the calculators add 40″ in the evening and 15″ in the morning. Their correction therefore reduces the change by 25″. For *n*, the [printed row](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=480) gives 9°27′30″ in the evening. Both corrections are +10″, so the change stays the same. The summary epochs and the journal’s individual clocks serve different calculations. Counting the summary again in the fit would give these pointings extra weight.

Did the calculators allow enough for the air? [Compare the six printed changes with three tables](refraction-checks.md#what-did-flamsteeds-calculators-change). For γ Leonis the published correction adds 10″ to the overnight change. Applying the 1698 table at the summary hours would subtract 4.4″. The disagreement matters when looking for a shift of only a few tens of arcseconds. The [solar observations of June 1678](refraction-checks.md#a-second-record-from-greenwich) provide a separate record of how refraction was calculated.

The *Places of the Moon*, p. 406, gives two distances at 8h41m on January 23, 1681. For both Regulus and ε Leonis the calculators subtract 16′ from the far limb to reach the center. The heading describes the resulting places as still requiring correction for parallax and refraction.

## Can the screw conversion explain the difference?

Flamsteed gives a worked example on p. 396. On December 2, 1678, the distance between Saturn and Pollux took 701 turns and 55 hundredths. The [table](figures/flamsteed/conversion.csv) gives 701 turns and 43 hundredths at 29°18′. The extra 12 parts contribute 18″. His example gives 29°18′18″, while the journal on p. 115 gives 29°18′20″ from the screw and 29°17′50″ on the diagonals. The example and journal describe one setting.

For each readable pair of screw count and tabulated arc, take the whole minute nearest the printed arc. Use the degree heading and minute row on the conversion tables, pp. 390–395 to find the count there. Add 1.5″ for every excess hundredth of a turn, subtracting for a shortfall. This tests the conversion locally, conditional on having the right whole minute. The first heading on [p. 391](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=465) reads 10°. The two long settings against Ursa Major on p. 149 also admit this check. The recomputed arcs differ from the journal by +0.5″ and 0″.

Of the 17 short Mars settings checked in January 1679, 16 agree within 1.5″. The third evening setting on γ Leonis differs by 9.5″. Replacing the published arcs with these conversions at the usable clocks gives **33.1″** for Mars. In March 1681 the same calculation gives 26.1″. The conversions explain little of the January difference between the two scales.

## Do the scales also disagree on fixed stars?

On March 9, 1681, a [recovered star comparison](leo-controls.md#predict-the-morning-pair) follows the Mars measurements before dawn. Between January 23 and March 9, Rasalhague and Altair appeared to move apart by 5″ on the diagonal and 18″ on the screw. Tycho’s stellar table gives zero change from refraction at these heights. Flamsteed’s later table gives 20″. Which rule comes closer depends on which scale we read.

Subtract the diagonal reading from the screw arc for a single pointing. This cancels the sky position, including the motion of Mars, without an ephemeris. The comparison uses the whole degree bands spanned by the short Mars arcs. In Part II, take each fixed-star row with an exact angle and an explicit degree on both scales, selecting on the diagonal alone from 9° up to but excluding 13°. The Mars rows are the paired settings used in the fit.

| Sample | Pointings | Median difference | Range |
| --- | ---: | ---: | ---: |
| Fixed stars in Part II | 28 | +4″ | −24″ to +36″ |
| Mars, January 14 evening | 8 | −18″ | −33″ to −7″ |
| Mars, following morning | 8 | +36″ | −24″ to +39″ |

The [individual offsets](figures/flamsteed/offsets.csv) reach tens of arcseconds even on fixed stars. The morning and evening Mars medians differ by **54″**. A constant offset would cancel in the change for each star. The fixed-star sample spans several observing sessions, so it cannot supply a correction for either part of that night.

The [wider comparison](optical-scale.md) tests all 3,066 eligible fixed-star settings and holds back whole tables when predicting the differences on Mars. The [Derby micrometer and engraved diagrams](optical-scale.md#was-the-derby-instrument-different) bear on the separate 1672 claim.

With the same stars, clocks and Danish planetary theory, the [correction from Tycho’s Spica measurements](refraction-parallax.md#apply-the-same-tests-to-flamsteed) gives solar fits of 35.1″ and 19.7″ across the 1679 and 1681 paired Mars settings.

## Other nights at Greenwich

| Journal date | Body and stars | Screw, ″ | Diagonals, ″ | Modern reference, ″ |
| --- | --- | ---: | ---: | ---: |
| December 19, 1676 | Mars, both horns of Taurus and Capella | +64.5 ± 44.2 | — | 14.2 |
| January 14, 1679 | Mars, γ and η Leonis and Regulus | +34.1 ± 3.7 | −2.1 ± 10.3 | 13.0 |
| January 23, 1681 | Moon, Regulus and ε Leonis | +3,564 ± 22 | +3,525 ± 24 | 3,541 |
| March 9, 1681 | Mars, β, σ and γ Leonis | +26.5 ± 16.0 | +34.6 ± 25.6 | 12.9 |

In December (pp. 146–147), the lower horn is identified with the southern one. Its remainder alone is −147″ against an expected −15″. The northern horn and Capella differ from expectation by about +6.4″ and −2.7″. In March (p. 153), omitting refraction changes the screw estimate to −25.4″. Earlier plans interrupted by cloud and stars lacking a timed comparison on the other side of midnight contribute no extra intervals.

The Moon offers a large signal with the same technique (pp. 274–275). For each star and each half of the night, average the readings of the nearer limb and of the farther limb separately, then give each limb half the weight. This cancels a constant apparent semidiameter. Changes of radius between settings, unequal limb definition and clock corrections remain possible sources of error. Both scales recover the size of the lunar effect. Their difference alone exceeds the expected horizontal parallax of Mars.

## Towneley and Derby in 1672

In [November 1672](https://doi.org/10.1098/rstl.1672.0056) Flamsteed reported a Mars parallax under 30″ and a solar parallax at most 10″. His [later account, p. 32](https://www.e-rara.ch/download/pdf/13662665.pdf#page=31) gives 25″ for Mars. [What proportion connects the two claims?](diurnal-mars.md#what-did-flamsteed-claim)

In the [published extract of the same letter](https://upload.wikimedia.org/wikipedia/commons/b/b4/The_Philosophical_transactions_of_the_Royal_society_of_London%2C_from_their_commencement_in_1665%2C_in_the_year_1800_%28IA_philosophicaltra02royarich%29.pdf#page=42), Flamsteed checks the comparison stars against Tycho. He reports differences of at least 5′ in stellar positions and remarks how difficult it was to aim plain sights at a faint star. Tycho himself [flagged a similar difficulty in 1583](refraction-parallax.md#the-observations-tycho-questioned). An error in a catalog position and an error in a change measured against the same star are different. A constant offset cancels in the change.

Flamsteed describes Peter Gifford’s September 18 measurements at Towneley and his own subsequent work at Derby (pp. 15–16). The three Towneley conversions for Mars–S, Mars–A and A–S imply 0.8297 to 0.8300 arcsecond per micrometer part. The third measures two stars. It supplies a check on the instrument scale.

On September 26 at Derby the journal instructs the reader to subtract 15″ for the remote limb of a 30″ disk. The eight center distances then fall in two ranges, 717″–737″ and 1,719″–1,805″. Both *p* and *s* occur in both ranges. The [comparison table](figures/flamsteed/comparisons.csv) keeps the printed labels. Sorting them into stars by distance would prejudge the effect being sought.

The same page compares the southern latitudes of stars 27 and 28. Reading Tycho’s column as degrees and minutes gives a difference of 12′. The heading actually gives an hour mark and a prime, as the edition notes. Hevelius’s figures give 17′. The 5′ difference bears on Flamsteed’s discussion of Hevelius’s letter of June 24, 1676. These are reported stellar positions. The [Danzig observations of November 27](hevelius-parallax.md) concern a different night.

## When should the Moon have appeared half full?

On May 21, 1675 (pp. 26–27), Flamsteed asked whether the solar parallax attributed to Boulliau or Wing agreed with the observed boundary of light on the Moon. He put true quadrature at 12h46m. Subtracting his interval of 4¼ hours gives 8h31m, one minute later than his stated prediction of 8h30m.

At 9h30m he still saw a concave boundary. It was still concave in both telescopes at about 10h, when thin clouds appeared. The second observation is roughly 90 minutes past his prediction. He describes uneven illumination and gives no timed crossing. This comparison tests the direction of the discrepancy and supplies no precise value for the Sun’s distance. [Earlier arguments from lunar geometry](distance-scale.md#from-the-moon)

## The occultation of Mars

For August 21, 1676 (p. 208), compare complete coverage at Greenwich with complete coverage at Oxford. Halley also recorded first contact 12 seconds earlier. Hevelius supplied the Danzig times. Each pair below gives immersion followed by emersion, in seconds of time.

| Difference | From clocks | Meridian difference reported | Adjustment implied |
| --- | ---: | ---: | ---: |
| Greenwich minus Oxford | 258, 310 | 297, 299 | +39, −11 |
| Danzig minus Greenwich | 4,844, 5,438 | 4,490, 4,481 | −354, −957 |

The account says the reduction allows for parallax. It does not uniquely separate parallax from contact definitions and other corrections. Greenwich emersion may have occurred four or five seconds earlier. That qualification is larger than the two-second difference between the Oxford meridian estimates.

## Two comet experiments

On January 10, 1681 (p. 106), the distance from δ Andromedae increased by 667.5″ on the diagonals and 675″ from the screw. On July 31, 1683 (p. 111), the changes across midnight were −577.5″ and −584″ for the bright star in the side of Perseus, +820″ and +786″ for α Ursae Majoris. Each change compares two pairs of settings. An uncertain clock fraction still permits this comparison of angles. Isolating parallax would require an independent estimate of the comet’s motion, the issue also faced by [Longomontanus in 1618](longomontanus-comets.md).

## Calculation and limits

The calculation uses Greenwich at 51°28.6′ north. Treat the apparent times for Mars and the corrected lunar clocks as local apparent solar time from noon. Add ten days for the calendar and remove the equation of time. Carry a written hour through subsequent minute readings within its sequence. An uncertain minute excludes that epoch while preserving a legible new hour. For Mars assume the printed distances refer to the center unless a limb is specified. The calculations above keep Derby’s explicit limb convention separate.

The [position cache](../examples/flamsteed-positions.csv) supplies geocentric ICRF directions and ranges from [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), DE441, targets 4 and 301, center 500@399, quantities 1 and 20, six-hour UT steps. Interpolate Cartesian positions with a cubic spline. Use the [Danzig study’s star motions](../examples/hevelius_parallax.py) and [1587 study’s geometry](../examples/mars_parallax_1587.py), with a spherical Earth and Bennett refraction at 1,010 hPa and 10 °C. Evaluate the model at each setting before averaging.

For each star let *y* be the remainder and *x* its expected shift divided by the mean reference horizontal parallax. Fit Σ*xy* / Σ*x*² separately for each night and scale. Differencing removes a constant offset for each star. The ± values are formal standard errors from the scatter of two or three stellar differences with equal weight and one fitted parameter. They omit shared errors of the instrument, clocks, atmosphere and ephemeris. The two scales share pointings. The next test is to look for changes within an observing session on other nights with both scales.

Run `python examples/flamsteed_parallax.py docs/figures/flamsteed` offline. To rebuild the selection from a verified catalog containing volume I, append `--catalog downloads/tychonides.sqlite --save-inputs examples/flamsteed-inputs.csv`. [Catalog 1.4.15](../resources/catalog/README.md#download) includes the [volume I entries](../resources/catalog/search.html?source=flamsteed-historia-coelestis-vol1). The input table records catalog identifiers, edition lines and the printed hour where available. Values are arcseconds, seconds of time or micrometer parts according to field. Four inputs have no numerical value. The two uncertain January clock fractions are omitted from the main fit. The two unscaled latitudes enter only the conditional Derby comparison. The printed interval of 4¼ hours is 15,300 seconds. The screw example uses 12 hundredths of a turn. [Witnesses and scope of review](catalog-record-audits.md#flamsteeds-first-volume)
