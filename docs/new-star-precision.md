# Could the Augsburg quadrant distinguish 20 arcseconds?

To test a possible distance for the new star of 1572, Tycho asks whether even a third of a minute could be perceptible on the great quadrant near Augsburg. He says it could, with particular care, but finds this comparison insufficiently decisive on its own. The measurements help explain the caution. **The five lower culminations span 20″, the four upper ones 75″.** Both sets matter in the test. [*Astronomiae Instauratae Progymnasmata*, pp. 360, 444–445 and 450](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

![The upper readings vary more than the lower. Five of twenty pairings give differences of exactly 20 arcseconds in magnitude. The pole heights derived from ten stars span 50 arcseconds. Nine distances computed on Tycho’s own grid agree to within 18 arcseconds.](figures/nova-precision-checks.png)

## What was repeated?

Paul Hainzel measured the star above and below the pole with the same 14-cubit quadrant, from November 1572 to March 1573. On p. 444 Tycho gives greater weight to the single January upper reading because the fainter star was easier to sight. He describes three November heights as 76°34′ and the January one as 76°35′. The individual November 21 entry on p. 360 reads 76°33¾′. Retaining that quarter minute changes the range from 60″ to 75″.

| Culmination | Readings | Adopted height | Reading minus adopted, in date order | Arithmetic mean |
| --- | ---: | ---: | --- | ---: |
| Upper | 4 | 76°34′30″ | −30″, −45″, −30″, +30″ | 76°34′11.25″ |
| Lower | 5 | 20°09′30″ | +10″, 0″, +10″, 0″, −10″ | 20°09′32″ |

The lower range agrees with the third of a minute discussed on p. 444. This is the spread of the recorded heights. The similar figure on p. 450 concerns a possible displacement at the outer limit of Saturn’s sphere. It describes a signal Tycho hoped to distinguish under good conditions. Using it as a guaranteed uncertainty on each sight would go beyond his claim. [Dated readings](figures/nova-precision-heights.csv) · [Ranges and adopted heights](figures/nova-precision-groups.csv)

## Why the choice of pole matters

Call the upper and lower heights *U* and *L*, and the altitude of the pole *φ*. The pole distances are *U − φ* and *φ − L*. Subtract the upper distance from the lower to obtain **2φ − U − L**. A positive value puts the star farther from the pole at lower culmination. We use the recorded heights throughout this comparison. The [separate atmospheric reconstruction](new-star.md#the-altitudes-at-augsburg) applies refraction.

At Tycho’s adopted pole height of 48°22′, his two adopted heights give zero. Using the arithmetic means instead gives +16.75″. Pairing every upper sight with every lower one gives **−40″ to +55″**. Five differences fall exactly on ±20″ and the other fifteen have larger magnitudes. Every pairing using the January upper sight is negative. Every pairing using a November upper sight is positive. The twenty cells reuse nine observations from different dates. They show how the selection affects the answer and cannot supply twenty independent estimates of parallax. [All pairings and dates](figures/nova-precision-pairs.csv)

The same instrument supplied another check. For ten circumpolar stars the book prints both heights and an inferred pole height. Holding the nova readings fixed, changing the pole by 30″ changes the difference by 60″.

| Printed pole height | Stars | Shift in the difference | Pairings within ±20″ |
| --- | ---: | ---: | ---: |
| 48°21′40″ | 1 | −40″ | 15 of 20 |
| 48°21′45″ | 2 | −30″ | 14 of 20 |
| 48°22′00″ | 4 | 0″ | 5 of 20 |
| 48°22′30″ | 3 | +60″ | 2 of 20 |

Tycho attributes the three larger values to refraction at lower culmination. The table tests the sensitivity to each **printed** result without treating those alternatives as equally plausible. Nine of the ten pole heights equal the midpoint of the two printed heights. For the preceding star in the flank of the Lesser Bear on p. 362, the midpoint of 62°27¼′ and 34°17′ exceeds the printed 48°22′ by 7½″. [All ten calculations, pp. 361–364](figures/nova-precision-poles.csv)

## Which distance comparisons are independent?

Tycho claims minute-level accuracy for his distances to surrounding stars on pp. 344 and 507. Using his nine stellar places on p. 369 and his adopted nova place on p. 388, the nine great-circle distances differ from his measurements by **at most 17.4″**. The calculation uses spherical separation from the printed ecliptic longitudes and latitudes. His solution for the nova uses the same distances. This close agreement tests the internal consistency of the figures. It cannot establish the accuracy of the instrument against an independent position. [Nine distances on Tycho’s grid](figures/nova-precision-grid.csv) · [Comparison against the modern remnant](new-star.md#the-nine-distances)

For Schedir, Tycho makes a more specific comparison across sites on pp. 456–457. The 7°50′ attributed to Muñoz in Valencia differs from Tycho’s 7°50½′ by exactly **30″**. The two discussions repeat one comparison. Against Tycho, Muñoz’s distances to the Bend and the Bright Star of the Throne differ by +8′ and +1′. The half-minute statement concerns Schedir alone. The [cross-site table](figures/nova-precision-sites.csv) also separates the two versions attributed to Hagecius. A revision can reuse the same measurement.

The one-minute claim on pp. 442–443 concerns constancy from early to late in the apparition. The checked distances and their later quotations do not furnish separate dated endpoints for that test. The [precision inventory](sky-research.md#what-did-a-fraction-of-a-minute-mean) distinguishes those statements from the agreement of the six derived places and the later claims for altered instruments at Kassel.

## Reproduction

Run `python examples/nova_precision.py downloads/tychonides.sqlite --plot` with the [catalog](../resources/catalog/README.md). The [calculation](../examples/nova_precision.py) joins each circumpolar pair and printed result by event. It reuses the [selected heights](../examples/new-star-altitudes.csv), [distances](../examples/new-star-distances.csv), [reference stars](../examples/new-star-stars.csv), [places](../examples/new-star-places.csv) and [other observers’ entries](../examples/new-star-series.csv) to identify the sources of each comparison.
