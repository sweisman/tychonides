# How Tycho obtained 51 arcseconds a year

Tycho first takes the yearly motion from his two years. In the time by which his sidereal year exceeds his tropical year, he states, the Sun covers exactly 51 seconds. Dividing his printed year lengths gives 50.994″. He then confirms the figure from Spica’s longitude in 1515 and 1585. He took Copernicus’s observation, adjusted it for the latitude of the observing site, and obtained 17°03½′ in Libra. His own value was 18°03′ in Libra. The difference is 59½ arcminutes in 70 years, or **exactly 51 arcseconds per year**. The first calculation asks how far the Sun travels during the extra time it takes to return to a star. The second uses stellar positions. [Printed chapter II, p. 253](https://www.e-rara.ch/zut/content/pageview/84464)

## What the earlier observations give

Each pair below uses the positions and elapsed years Tycho gives. The division uses the full difference before rounding. He gives al-Battani’s date as approximately 880. The two intervals on either side of that observation sum to 1,711 years. Tycho uses 1,713 for the whole interval from Hipparchus. Each calculation retains its own denominator. [Printed pp. 253](https://www.e-rara.ch/zut/content/pageview/84464) [and 254](https://www.e-rara.ch/zut/content/pageview/84465)

| Star and observers | Years | Increase in longitude | Arcseconds per year |
| --- | ---: | ---: | ---: |
| Spica, Copernicus to Tycho | 70 | 59½′ | 51.000 |
| Regulus, Hipparchus to Tycho | 1,713 | 24°15′ | 50.963 |
| Regulus, Hipparchus to al-Battani | 1,006 | 14°15′ | 50.994 |
| Regulus, al-Battani to Tycho | 705 | 10°00′ | 51.064 |
| Spica, Timocharis to Tycho, reading 22⅓° Virgo | 1,879 | 25°43′ | 49.271 |
| Spica, Timocharis to Tycho, reading 22⅕° Virgo | 1,879 | 25°51′ | 49.526 |
| Spica, Ptolemy to Tycho | 1,446 | 21°23′ | 53.237 |

Two readings matter here. The edition leaves the denominator in Timocharis’s position open between three and five. A third reproduces the advance Tycho prints. For Ptolemy, the edition gives the advance as 21°21′. The Zürich copy visibly prints 21°23′, the same difference obtained by subtracting 26°40′ Virgo from 18°03′ Libra. The public input retains the edition’s 21°21′ and the calculation uses the positions. [Printed p. 254](https://www.e-rara.ch/zut/content/pageview/84465) · [Edition and catalog inputs](../examples/precession-inputs.csv)

## Can one rotation predict other stars?

Tycho’s 51″ per year amounts to **85′ in a century**. Test that prediction on the [strict matches with Riccioli](stellar-crosswalk.md#what-the-positions-and-classes-distinguish) at the published epochs 1600 and 1700. There are 703 entries with both coordinates in 45 constellations. First leave an entire constellation out. Estimate the change of axes on the others, predict the missing positions and repeat. Compare two possible descriptions, a common increase of longitude about the ecliptic pole or a rotation free to move that pole too.

| Rule | Median angular error on the omitted stars |
| --- | ---: |
| Leave positions unchanged | 78.88′ |
| Add Tycho’s 85′ | 2.27′ |
| Fit one longitude shift by least squares on unit vectors | 4.00′ |
| Fit a rotation about any axis by the same criterion | 6.05′ |
| Use the median longitude change of the other constellations | 1.43′ |
| Fit a rotation giving less weight to large discrepancies | 1.24′ |

The training median is 83′ in each round. The last trial repeatedly fits a proper rotation by singular value decomposition, weighting each star by the reciprocal of its previous chord error, with a floor of 10⁻¹⁰ on the chord length. This reduces the influence of a few very large differences. Tycho’s fifth star of Ursa Minor, for instance, has a latitude marked **7 … ° 38½′** in the earlier input. The more flexible least-squares result falls from 6.05′ to 5.30′ when we omit the one pair with an ellipsis in a coordinate. The last result stays at 1.24′. Neither trial supplies the missing digit.

### Angles with and without an equinox

A rigid rotation preserves the angle between any two stars. Among 7,482 pairs within a constellation, the median absolute change in separation is **0.24′**. The median absolute change in distance from the ecliptic pole is **0.63′**. Those are different tests from comparing longitudes measured from the equinox. Many pairs share a star, and Riccioli explicitly used older positions in forming his catalog. His local corrections can preserve angles by construction.

The catalogs are consistent with a large common change of longitude and much smaller typical changes within constellations. Rotating a reference grid and describing an opposite rotation of the sky give the same relative coordinates. The comparison alone cannot locate the physical cause of precession. A stronger test would use repeated observed pole distances and star separations independent of the catalog transferred between authors.

[Positions and source IDs](figures/optical/star-rotation.csv) · [Pairwise angles](figures/optical/star-arcs.csv) · [Sensitivity to the incomplete reading](figures/optical/star-sensitivity.csv) · [Reproduce](march-refraction.md#reproduction). Angles in the files are arcminutes except the fitted median shift marked in degrees.

## The modern comparison

The modern general precession in longitude at 1585 is **50.196″ per Julian year** under IAU 2006. An individual star also changes position through its own proper motion. The table compares the old places with the mean ecliptic longitude of each actual star at the assigned epoch. A positive difference means the historical place lies farther east. [IAU SOFA models](https://www.iausofa.org/current-software) · [ERFA long-term transformation](https://github.com/liberfa/erfa/blob/master/src/ltecm.c)

| Observer | Epoch | Historical minus modern longitude |
| --- | ---: | ---: |
| Timocharis, Spica | 295 BCE | +21.0′ or +13.0′ |
| Hipparchus, Regulus | 129 BCE | −32.7′ |
| Ptolemy, Spica | 139 CE | −78.4′ |
| al-Battani, Regulus | c. 880 | −12.7′ |
| Copernicus as reduced by Tycho, Spica | 1515 | −1.3′ |
| Tycho, Spica | 1585 | −0.3′ |
| Tycho, Regulus | 1585 | +1.2′ |

The BCE epochs subtract the printed whole intervals from 1585 using astronomical year numbering. Changing an epoch by one year moves the reference longitude by roughly 0.8′. No month or observing hour is supplied here. Modern positions use the Hipparcos proper motions, linearly propagated, and the long-term precession of Vondrák, Capitaine and Wallace. Annual aberration and nutation are omitted for this comparison of mean catalog places. The quoted digits in the division show the arithmetic of the printed numbers. [Stellar inputs](../examples/meridian-stars-catalog.csv) · [Modern reference values](../examples/precession-modern.csv)

## Reproduce

The first command selects the source quantities and computes both tables. The second uses the saved inputs offline. Adding `--modern` refreshes the modern reference with PyERFA 2.0.1.5. [Calculation](../examples/precession.py) · [Positions](figures/precession-places.csv) · [Rates](figures/precession-rates.csv)

```sh
python examples/precession.py --select downloads/tychonides.sqlite
python examples/precession.py
```
