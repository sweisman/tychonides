# Riccioli’s solar tables at the meridian of San Petronio

Riccioli claimed that his tables placed the Sun within one arcminute of ten noon observations he selected near the equinoxes. The observations came from the great gnomon in the church of San Petronio in Bologna. **Nine of the ten comparisons on p. 62 meet his limit when the two longitude columns are subtracted. All ten meet it when the observed longitude is taken from the earlier chapter he cites.** The difference turns on one numeral for September 24, 1656. [Riccioli’s comparison, *Astronomia Reformata* I.XVI §6, p. 62](https://www.e-rara.ch/zut/content/pageview/141839) · [Ars Astronomica edition](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## The ten noons

Each difference is the tabular longitude minus the observed longitude, in arcseconds along the ecliptic. A positive sign means the tables placed the Sun farther along the zodiac. The first column of differences gives Riccioli’s own *defectus* or *excessus* a sign. The other two use the same prediction and the observation printed in the indicated chapter.

| Bologna noon, Gregorian | Difference printed on p. 62 | Using the observation on p. 62 | Using the chapter VIII observation |
| --- | ---: | ---: | ---: |
| 1655 Sept. 22 | −4″ | −4″ | −4″ |
| 1655 Sept. 23 | −33″ | −33″ | −33″ |
| 1656 Mar. 19 | −45″ | −45″ | −45″ |
| 1656 Mar. 21 | −34″ | −34″ | −34″ |
| 1656 Mar. 23 | +33″ | +33″ | +33″ |
| 1656 Sept. 22 | +15″ | +15″ | +15″ |
| 1656 Sept. 23 | +21″ | +21″ | +21″ |
| **1656 Sept. 24** | **+32″** | **+72″** | **+32″** |
| 1657 Mar. 28 | −53″ | −53″ | −53″ |
| 1658 Mar. 20 | +3″ | +3″ | +3″ |

On September 24, the prediction is Libra **1°55′29″**. The summary prints an observation of **1°54′17″**, giving +1′12″. Chapter VIII prints **1°54′57″**, giving the +32″ in the summary’s last column. Both readings are visible in the 1665 print. [Gnomon table, p. 28](https://www.e-rara.ch/zut/content/pageview/141805) · [Summary, p. 62](https://www.e-rara.ch/zut/content/pageview/141839)

## From the solar image to longitude

At noon the gnomon projected the Sun’s image onto the meridian line. Cassini and his collaborators measured the positions of its two edges. Chapter VIII gives each position as a tangent on a scale of 100,000 and as an angle from the zenith. On September 24 the two angles are 45°31′53″ and 45°00′21″. Their midpoint, 45°16′07″, puts the Sun’s center 45′47″ south of the equator, given a pole height of 44°30′20″. Where the book gives a revised center separately, the calculation keeps the limb midpoint and uses the revised value for the declination check. [The limb readings, p. 28](https://www.e-rara.ch/zut/content/pageview/141805)

For the Sun on the ecliptic, `sin(declination) = sin(obliquity) × sin(longitude)`. With the book’s obliquity of 23°30′20″ and the autumn branch of this relation, that declination gives **Libra 1°54′48.6″**, 8.4″ short of the chapter VIII longitude. The +32″ comparison above uses the longitude Riccioli actually printed. The two calculations answer different questions about his table.

The reduction has two other places worth inspecting. On March 19, 1656, the limb midpoint is 44°40′04″. The entry also gives 44°49′00″ as the revised center, which would put the Sun 18′40″ south. The declination printed beneath it is 9′40″ south. On March 23 the lower-limb tangent is 99,407 on p. 27. Chapter III §88 gives 94,407 for the same limb, and both passages give the angle as 43°21′08″. The calculation retains each chapter VIII reading, including these disagreements. [Gnomon table, p. 27](https://www.e-rara.ch/zut/content/pageview/141804) · [Chapter III in the Ars Astronomica edition](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## What the comparison measures

These are the ten dates Riccioli chose. He also used the Bologna autumn equinox of 1655 to set the starting longitude of his tables in chapter XVI §1. The differences therefore measure agreement on his selected examples, with some of the same observations contributing to the starting value. The chapter gives no observational uncertainty for each derived longitude. Riccioli quotes a difference of 4′51″ for the Rudolphine Tables on the first noon. The passage supplies only that one numerical comparison with those tables. [Chapter XVI §6, p. 62](https://www.e-rara.ch/zut/content/pageview/141839)

The [102 catalog-linked inputs](../examples/san-petronio-inputs.csv) identify the page and quantity for each limb reading, reduction, prediction, and printed difference. The [calculation](../examples/san_petronio.py) regenerates the [ten-row result](figures/san-petronio.csv) with `python examples/san_petronio.py`. Add `--catalog downloads/tychonides.sqlite` to check the inputs against the released catalog. The export includes the signed differences at each step, keeping fractional arcseconds in the limb midpoints.
