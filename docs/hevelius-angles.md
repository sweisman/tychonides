# Could Hevelius repeat Tycho’s stellar distances?

In Book IV of [*Machina Coelestis* II](https://www.digitale-sammlungen.de/en/view/bsb10861030), Hevelius asks how Tycho’s principal stellar distances agree with the sky. He sets other authors’ figures beside his own. The preface to the second part explains how to distinguish distances reported from Tycho’s observations and letters from those worked out from his coordinates. A stellar pair lets us examine the instrument and atmosphere without first calculating the motion of Mars.

**Tycho used one of these pairs to check refraction during his March 1587 observations of Mars.** On p. 371 Hevelius’s median for Regulus and Spica differs by 5″ from the median of the five reported Tychonic values. For other pairs the difference can run to minutes.

[All comparisons by heading](figures/optical/hevelius-blocks.csv) · [Entries and source identifiers](figures/optical/hevelius-entries.csv) · [Tycho’s original log entries](figures/optical/regulus-spica.csv)

[Three more pairs](stellar-controls.md#what-did-hevelius-reproduce) show why the distinction matters. One value in the letters column matches a calibration target in the log.

## Regulus and Spica

Start with the stars named in the heading. Keep all numerical settings under it. The [Hevelius column](../resources/catalog/search.html?source=hevelius-machina-coelestis-vol2&id=assertion-shevelius-machina-coelestis-vol2-a7f25cfe72fc923a2551) has eleven values from 54°01′40″ to 54°02′10″. The median is 54°01′55″.

| Entry in the comparison column | Separation | Hevelius median minus entry |
| --- | ---: | ---: |
| T.E., letters | 54°02′00″ | −5″ |
| O., observations | 54°01′50″ | +5″ |
| T.O., observations | 54°02′30″ | −35″ |
| O., observations | 54°02′00″ | −5″ |
| T.O., observations | 54°00′00″ | +115″ |
| C., calculated from Tycho’s coordinates | 54°01′39″ | +16″ |
| N., calculated from Hevelius’s coordinates | 54°01′46″ | +9″ |

Now look for the pair in Tycho’s logs. In volumes X–XIII six separations explicitly name the heart of Leo and Spica in either order. The [first calibration](https://archive.org/details/operaomniaedidit10brahuoft/page/n215/mode/1up) gives 54°01′40″ (X, p. 174). The [four readings on March 10, 1587](march-refraction.md#what-the-log-proposes-for-spica) range from 54°00′20″ to 54°00′45″ (XI, p. 186). A second calibration gives 54°04′ (XII, p. 147). The descriptions establish the endpoints. They do not say which, if any, of these entries Hevelius repeated in his comparison column.

The four March readings were made with Spica low. Their median falls 90″ short of the Danzig median. That is the amount obtained if the log’s **1½** means minutes of arc added to the distance. [The alternative 1 40 and four atmospheric rules](march-refraction.md) provide checks. We cannot assign a unit by picking the closest answer.

## Did the angle change as Regulus set?

On [June 12, 1674, Book II, p. 654](../resources/catalog/search.html?source=hevelius-machina-coelestis-vol2&id=assertion-shevelius-machina-coelestis-vol2-3c4e34352a332030d8fc), Hevelius alternated the great brass sextant with the small brass quadrant. Take each distance from Arcturus to Regulus together with the **following** altitude of Regulus. Only the first pair has a clock reading, 9h30m. A height supplies an approximate direction to the zenith even without a clock.

| Setting | Regulus height | Measured angle | Add from Tycho’s table | Add from the Spica observations | Add from Flamsteed | Add from Bennett |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 17°00′ | 59°45′15″ | 96″ | 78″ | 119″ | 144″ |
| 2 | 16°30′ | 59°44′45″ | 108″ | 91″ | 122″ | 149″ |
| 3 | 16°00′ | 59°44′45″ | 120″ | 97″ | 126″ | 153″ |
| 4 | 15°20′ | 59°44′40″ | 136″ | 105″ | 132″ | 159″ |

With two fixed stars we can take differences within the sequence. A constant error in the sextant zero disappears. **The measured angle shrank by 35″.** The four rules predict decreases of 40.1″, 27.0″, 12.7″ and 14.9″ respectively using unrounded values. Tycho’s printed rule leaves a 5.1″ increase between the first and last corrected settings.

Look at the middle rows too. Of the observed 35″, fully 30″ occurred in the first interval. Tycho’s rule gives 12″ there. Across all four settings the corrected ranges are 23.05″, 16.54″, 26.50″ and 25.86″ respectively. The smallest endpoint difference and the smallest overall spread favor different corrections. The delay between each sextant reading and the quadrant setting is unknown. Four observations on one evening give little leverage on that delay or on changing instrument errors.

Use [the same projection as at Uraniborg](march-refraction.md#reconstruct-each-stellar-check), choosing the setting branch at [Danzig](hevelius-parallax.md#which-assumptions-supply-the-result) and advancing Tycho’s catalog by his 51″ per year to June 1674. Arcturus stands near 54°. The Spica trial interpolates the five measured bands with the endpoint rules of the [refraction study](refraction-parallax.md#six-mornings-with-spica). Bennett assumes 10 °C and 1,010 hPa. These are four trials on the same settings. The weather and the correction Hevelius actually used remain unknown. [All 16 calculations](figures/optical/danzig-controls.csv) · [Reproduce](march-refraction.md#reproduction)

### Is there another timed series?

Search the journal for a great brass sextant angle with both objects labeled and a small brass quadrant angle on the same or the next line under the same date heading. Require one angle per instrument on its line and a numerical value. Group by date heading, the three literal object labels and the line offset. This selects candidates by the structure of the table. A neighboring reading alone cannot establish that the quadrant measures a specific star at the instant of the sextant sight.

The [627 candidates](figures/optical/danzig-pairs.csv) all use the next line. Only 113 have a portable clock entry on both lines. Of 548 groups, 64 have repeated pairs. The subjects in 63 of those are planets or the Moon. **Arcturus and Regulus supply the only repeated stellar group in this selection.** There is no second fully timed stellar sequence here. A wider search would have to check other instruments, intervening lines or headings with incomplete labels. For this sequence the printed order and labels can be checked against the [first sextant angle](../resources/catalog/search.html?source=hevelius-machina-coelestis-vol2&id=assertion-shevelius-machina-coelestis-vol2-3c4e34352a332030d8fc) and [the following height](../resources/catalog/search.html?source=hevelius-machina-coelestis-vol2&id=assertion-shevelius-machina-coelestis-vol2-8018056707d66bc68f56).

## What happens across the book?

Normalize only spaces and periods in the printed marks. There are 402 T.O., 72 O. and 83 T.E. entries. Seven of the 557 have unresolved endpoints. One more lacks a numerical Hevelius reading under the same endpoint heading. The other **549 entries occupy 446 groups**. An endpoint group is defined by the original heading lines, so even identical names on separate pages remain separate. Within each group take the median for each source family, then subtract the comparison median from Hevelius’s. Each group contributes once per comparison.

| Source compared with Hevelius | Groups | Median signed gap | Median absolute gap |
| --- | ---: | ---: | ---: |
| Tycho’s observations and letters | 446 | +18.75″ | 70″ |
| Same family, only where a C. value also exists | 406 | +18.75″ | 66.25″ |
| C. on those same headings | 406 | +4.25″ | 78.75″ |
| N. wherever available | 187 | +2.5″ | 16″ |

On the 406 shared headings, observations and letters come closer on 211, calculated distances on 180, with 15 ties. The 4,490 plain C. entries cannot be counted as extra sightings. Hevelius’s own N. values can share inputs with his observations.

**These are comparisons of columns.** The endpoint labels are partial. Even in the observations and letters group, one discrepancy reaches 8,665″. The calculation keeps it visible. A large discrepancy could come from the reading, a different assignment to a heading or the underlying comparison. More secure star identities, dates and instrument histories are needed to estimate accuracy.

### Check the names separately

As a narrower check take only the literal endpoint names specified in the [calculation](../examples/archive_angles.py), requiring agreement throughout each group. This gives 13 headings for 12 pairs, with a median absolute difference of **55″**. Examples range from Sirius–Procyon (−5″, p. 303) and Pollux–Regulus (0″, p. 356) to Procyon–Regulus (+110″, p. 305). Capella and the head of Pollux occur twice, on pp. 282 and 283. Treat the two headings as related. This small named selection illustrates how to follow the references. It does not establish independent observations for every pair.

The remaining historical question is which reported Tychonic figures are original settings, which are corrected separations and which repeat a letter or an earlier summary. Changes in relative stellar position, rounding and differences of altitude also enter. [A separate comparison of the 1600 and 1700 catalogs](precession.md#can-one-rotation-predict-other-stars) tests how much a change of reference axes can explain.

## Reproduction

Use the [public SQLite catalog](../resources/catalog/) and NumPy. The [selector](../examples/archive_angles.py) opens the database read-only.

```sh
python examples/archive_angles.py downloads/tychonides.sqlite docs/figures/optical
```

In `danzig-pairs.csv` the columns `sextant` and `quadrant` give the two catalog identifiers. Clock columns retain the identifiers of any portable times on those lines. The four stellar pairs from p. 654 supply the input angles in [the projection calculation](../examples/optical_records.py).

The entries file retains all 16,257 Hevelius rows, including 314 without numerical values, and the five comparison codes above. Join by `block`. Empty blocks are excluded. Values, spans and differences are in arcseconds, retaining exact fractions. A span measures the range within one heading. It does not measure a shared instrument offset.
