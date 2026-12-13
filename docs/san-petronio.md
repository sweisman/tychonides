# Riccioli’s solar tables at the meridian of San Petronio

Riccioli claimed that his tables placed the Sun within one arcminute of ten noon observations he selected near the equinoxes. The observations came from the great gnomon in the church of San Petronio in Bologna. **Nine of the ten comparisons on p. 62 meet his limit when the two longitude columns are subtracted. All ten meet it when the observed longitude is taken from the earlier chapter he cites.** The difference turns on one numeral for September 24, 1656. [Riccioli’s comparison, *Astronomia Reformata* I.XVI §6, p. 62](https://www.e-rara.ch/zut/content/pageview/141839) · [Ars Astronomica edition](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

For the [38 further comparisons](#the-other-bologna-noons), both reconstructions put **11 within one arcminute** of the chapter VIII observations.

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

## The other Bologna noons

Riccioli gives particular weight to observations near the equinoxes. He argues that the same observing error can have a greater effect on the derived place farther from an equinox. How often would the one-arcminute comparison hold for the dates he left out?

**On 11 of 38 additional noons the reconstructed longitude differs from the chapter VIII longitude by less than 1′.** Both forms of the solar table give that count. Only nine of the dates are common to the two sets. The reconstruction extends Riccioli’s calculation to these dates. He printed predictions for the ten selected noons.

![The ten printed predictions compared with two sets of observations, then the circular and elliptical calculations for the eight other March and September dates and the thirty dates in other months. The largest differences occur in June and January.](figures/bologna-noons.png)

The top panel holds the prediction fixed and changes the source of the observation. The next two hold the observation fixed and change the calculation. Each step along an axis represents one noon, regardless of elapsed days. Note the change in vertical scale. [Ten printed comparisons](figures/san-petronio.csv) · [All noons and both calculations](figures/bologna-noons.csv)

### Which dates enter?

Before calculating differences, we selected every dated entry from the San Petronio series in *Astronomia Reformata* I.VIII, pp. 26–29, with both limb readings and a numerical ecliptic longitude. There are 51 dates. January 2 and December 21, 1656, and June 21, 1658 lack a complete longitude. The export keeps those dates with empty differences. All qualifications remain in the selection, including the doubtful readings. The ten dates of I.XVI §6 form a separate check.

The table groups March and September as a simple calendar description of the equinox months. Riccioli chose individual observations. The grouping here includes cloudy days and does not reproduce his selection rule.

| Noons compared with chapter VIII | Dates | Circular within 1′ | Elliptical within 1′ | Median absolute difference, circular | Median absolute difference, elliptical |
| --- | ---: | ---: | ---: | ---: | ---: |
| Riccioli’s selection, recalculated | 10 | 10 | 9 | 25.0″ | 25.8″ |
| Other March and September noons | 8 | 5 | 4 | 56.2″ | 60.3″ |
| Other months | 30 | 6 | 7 | 319.8″ | 310.7″ |
| All additional noons | 38 | 11 | 11 | 187.5″ | 202.9″ |

A small change in declination near a solstice can correspond to a large change in longitude. In the relation above, the sine of longitude changes very slowly near 90° and 270°. The June readings illustrate the difficulty. For June 22, 1655 the circular calculation gives a difference of about +27′48″. The comparison alone cannot assign that difference to the position table, the observation or its reduction.

The ten checks also share evidence with the tables. In I.III §85, Riccioli discusses the September 22–23, 1655 observations and accepts Cassini’s autumn equinox. He uses it for the year length in I.IV §7 and for the starting longitude in I.XVI §1. He also refers to local measurements in determining the apogee. We mark that September pair in the export. Independence of all the remaining observations from the construction of the tables is unknown.

### From the clock to the Sun’s longitude

1. Use Bologna apparent noon and the Gregorian starting values for 1600 completed, following Precept 55. Table 36, pp. 44–45, supplies the mean longitude and the direction of the apogee. Add the completed years, completed months in a common or leap year, and the numbered day. Add 5″ per completed month to the apogee.
2. Convert apparent noon to equal time with Precept 16. Interpolate [Table 13](riccioli-almanacs.md) in longitude and between 1504 and 1736. Use the calculated Sun to update the clock correction until it is stable to one second of time. Table 36 gives the motion for the minutes and seconds on either side of noon.
3. Subtract the apogee from the mean longitude to get the anomaly. Interpolate adjacent entries in Table 38, p. 46, separately for the circular and elliptical forms allowed in Precept 55. Subtract the correction in the first half of the orbit and add it in the second. Compare the resulting longitude with the printed chapter VIII place, wrapping across Aries.
4. Repeat using the two components in Table 12 at the calculated longitude and corrected anomaly. Across the 48 comparisons per form this changes a longitude by at most 0.43″ and leaves all the one-arcminute classifications unchanged.

### What can the calculation reproduce?

The [March 23 calculation step by step](bologna-arguments.md) compares the two accounts of the observation and tests alternative clock and table choices across all ten dates.

The printed predictions provide a check on the method. The circular reconstruction comes within 13″ of nine of them. On March 23, 1656 it gives Aries 3°32′38.1″, about 71″ short of Riccioli’s 3°33′49″. The elliptical result is about 58″ short. His ten-row summary gives no intermediate steps that settle this difference. The counts above describe the two explicit reconstructions, without adjusting either to match the printed answers.

On November 11, 1656, the anomaly is about 132.60°. In the circular table, the entries at 131°, 132° and 133° are 1°30′18″, 1°38′52″ and 1°27′24″. The two printed differences of 86″ and 88″ disagree with the steps between these entries. Interpolating the angles as printed gives +40.0″ against the chapter VIII place, compared with +225.6″ in the elliptical form. This date contributes to the circular count only. The calculation leaves the readings intact.

[Source edition](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) · [Riccioli’s statement on the equinoxes, p. 62](https://www.e-rara.ch/zut/content/pageview/141839) · [Related solar studies](studies.md#sun)

## Reproduce the comparison

The [102 catalog-linked inputs](../examples/san-petronio-inputs.csv) identify the page and quantity for each limb reading, reduction, prediction, and printed difference. The [calculation](../examples/san_petronio.py) regenerates the [ten-row result](figures/san-petronio.csv) with `python examples/san_petronio.py`. Add `--catalog downloads/tychonides.sqlite` to check the inputs against the released catalog. The export includes the signed differences at each step, keeping fractional arcseconds in the limb midpoints.

Run `python examples/bologna_noons.py downloads/tychonides.sqlite --plot docs/figures/bologna-noons.png` for the [extended calculation](../examples/bologna_noons.py) and figure. The [export](figures/bologna-noons.csv) contains one row per date and form. It includes the observing group, longitude and Table 36 and 38 input identifiers. Clock corrections are seconds of time. Longitudes run from Aries in arcseconds. Decimal places retain calculation detail and do not describe observational precision.
