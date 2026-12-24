# Where did the planets stand?

Riccioli reports that Mercury appeared 1°04′ from Jupiter on March 3, 1643. He also gives a distance of 1°36′43″ from Lansberg’s longitudes and latitudes. **The calculated separation exceeds the sight by 32′43″.** A single distance cannot tell us which planet’s longitude or latitude contributed the difference. The sextant angles he reports on March 5 belong to a different evening. [*Astronomia Reformata*, p. 349](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) · [The two quantities](figures/mercury-jupiter.csv)

[Satellite periods](#how-fast-did-the-satellites-move) · [Disk sizes](#what-could-a-telescope-resolve) · [Oppositions](#when-did-saturn-and-jupiter-reach-opposition) · [Annual motion](#what-was-the-parallax-of-the-orb) · [Copied reports](#which-observations-reappear-in-riccioli)

![Mercury and Jupiter on the same angular scale, satellite rates inferred from periods, Venus and Jupiter disk readings by year, and the annual correction for Jupiter at the recorded configurations.](figures/planetary-checks.png)

## How fast did the satellites move?

Riccioli explains that describing every new configuration of Jupiter’s satellites would fill many pages. Instead he collects periods, elongations and motions by author (*Astronomia Reformata*, p. 371). A numerical check is possible without assigning modern names to his four satellites.

Divide 360° by the period in hours and subtract the result from the printed hourly motion. The numbers below are **arcseconds of orbital motion per hour**, in the order of Riccioli’s satellites from the inside out. They describe motion around Jupiter. The figure places each difference at the elongation given by the same authority in Jovian semidiameters.

| Satellite | Galileo | Marius | Hodierna |
| --- | ---: | ---: | ---: |
| I | +45.88 | −2.07 | +0.23 |
| II | −7.50 | −13.43 | +0.31 |
| III | +25.12 | +52.61 | +0.16 |
| IV | +46.12 | −12.64 | +0.06 |

The periods attributed to Hodierna, whose name is printed in the genitive *Hodiernæ*, give all four hourly entries within a third of an arcsecond per hour. The precision of the printed rates differs. Galileo’s first rate, for instance, is approximate and given to minutes. For a period of 1 day 18h30m the calculated rate is 8°28′14.12″ per hour, compared with about 8°29′. The decimal places above show arithmetic differences.

The [source-linked comparison](figures/jovian-periods.csv) keeps the six period authorities separate. It links *Sim. Mario* with *Mario* and the two printed spellings of Wendelin. Wendelin’s four fractions span several columns, leaving their unit ambiguous. None has a corresponding hourly rate here. [Compare both possible units, the stated precision and the evidence for disk sizes](satellite-rates.md).

## What could a telescope resolve?

The five planetary sections on pp. 355–359 mix reports, adopted quantities and reductions. [The disk table](figures/planet-disks.csv) separates these roles for all 233 quantities. Six Jupiter readings span 41″ to 88″. Twenty-five Venus readings span 15⅓″ to 180″. The figure shows only readings with a year. Overlapping points may represent different reports.

| Observer or authority | What was compared | Diameter |
| --- | --- | ---: |
| Innsbruck observers | Jupiter in the telescope field, 1635 and 1637 | 72″ and 88″ |
| Malvasia | Jupiter by telescope intervals, May–June and September 1662 | 51″ and 41″ |
| Hevelius | Jupiter against two lunar features | 60″ in each report |
| Jesuit observers | Twenty Venus estimates with the telescope, sites not individually assigned | 30″ to 180″, median 82″ |
| Hevelius | Venus near morning quadrature and near perigee of the epicycle | 46″ and 82″ |
| Gassendi, as reported by Hortensius | Venus near conjunction toward apogee, compared with stars of the Hyades | 15⅓″ |

The [two Scheiner reports](figures/planet-disks.csv) add 120″ and 160″ for Venus. The latter describes a projected image. One reported value can cover several dates. The left panel below retains inputs and reductions alongside the readings, so that adopting a value cannot enlarge the observing sample.

![Venus and Jupiter diameters by source role on a logarithmic scale, with the effect of changing the solar argument for Jupiter at each selected configuration.](figures/planetary-inputs.png)

Apparent size varies with distance, and the visible illuminated portion of Venus also changes. The entries do not supply a common phase, aperture and measuring method across the series. Their range describes the reports and gives no single resolving limit for the telescopes. See [how the astronomers inferred physical size](body-sizes.md).

## When did Saturn and Jupiter reach opposition?

The [observing logs](sources.md#thesaurus-observationum) give successive steps between a measured star distance and a planet’s position opposite the Sun. Two kinds of calculations enter.

### From stars to Jupiter

In XII, p. 43, the observers adopt a declination of 3°31′50″ south for Jupiter. For each star, use the spherical cosine rule to turn its distance from Jupiter into a difference of right ascensions. Take the side specified in the worksheet. The directions from Regulus and from the navel of Virgo approach Jupiter from opposite sides.

| Reference | Distance | Computed difference in right ascension | Printed difference | Jupiter from printed difference |
| --- | ---: | ---: | ---: | ---: |
| Regulus | 48°32′30″ | 45°40′13.6″ | 45°40′15″ | 192°16′25″ |
| Navel of Virgo | 7°58′50″ | 6°10′16.0″ | 6°10′17″ | 192°14′13″ |

The two results differ by 2′12″. The observers say they favor Regulus and adopt 192°16′, 25″ below its result. They then give Libra 12°39⅓′ with latitude 1°36⅚′ north. The preceding reduction at 6h46m already allows for parallax and gives Libra 12°40⅓′. Keep the two times distinct. [Inputs and spherical calculation](figures/jupiter-opposition-angles.csv)

### From a longitude to a time

Near opposition the Sun advances while the planet moves back. Add the two daily rates, divide the remaining angular gap by the sum, and convert days to hours. For Saturn the opposition has already passed, so the calculation runs backward.

| Worksheet in XIII | Gap | Combined motion per day | Calculated interval | Printed interval |
| --- | ---: | ---: | ---: | ---: |
| Saturn, February 15, p. 29 | 27′40″ | 64′23″ | 10h18m47.6s | 10h20m |
| Jupiter, October 15, p. 43 | 1°39′12″ | 1°07′23″ | 35h19m55.8s | 35h20m |

For Saturn, the worksheet starts from the observed longitude at 12 hours on February 15, Virgo 4°31′40″. Carrying it back 10 hours 20 minutes at 5′15″ per day gives 4°33′55.4″. The stated place is 4°33⅚′, or at most 4°34′. The note mentions an inclination arc of 2′05″. The simple elapsed-motion calculation already comes within 5.4″ of the first stated result. It does not establish where that arc entered, so the comparison makes no further addition.

For Jupiter, interpret the compact entry as Taurus 6°06′50″ and carry it forward at 8′15″ per day. The result is Taurus 5°54′41.3″, against the printed 5°54′40″. The observers then subtract 40″ for latitude to obtain 5°54′00″. The calculation uses the stated gap. If the omitted seconds in 4°27′ are taken as zero, the gap from the two positions is 38″ greater. [Compare both intervals and the motions near opposition](worksheet-figures.md). It does not turn the unusual superscript on the following date into a new clock reading. [Worksheet arithmetic](figures/outer-opposition-times.csv) · [Parallel reductions for Mars](mars-opposition-reductions.md)

[Reconstruct the two Jupiter oppositions from the individual star distances](jupiter-orb.md#two-reductions-to-opposition).

## What was the parallax of the orb?

[Start with Tycho’s own circles and the December star distances](jupiter-orb.md). The calculation below provides a separate comparison using Longomontanus.

In XIII, pp. 41–42, the observers recommend the December 5 and 12, 1596 observations for investigating Jupiter’s orbital displacement. They mention the Sun’s perigee and the need for other configurations. On December 5 they adopt distances of 47°01½′ from a star in Pegasus and 33°25½′ from Aldebaran. This question concerns the annual geometry, distinct from [changes of observing position during a night](planetary-parallax-comparisons.md).

We can test the proposed change of configuration using a later, explicit construction. In [Longomontanus’s planetary tables](longomontanus-planets.md), the argument for the annual equation is the Sun’s true longitude minus Jupiter’s longitude on its eccentric, before the common equinox shift. For a sensitivity test we replace the true Sun by the mean Sun in that argument alone. The result measures the contribution of the solar longitude correction in this construction. It does not reconstruct a unique model from Tycho’s note.

Of 62 Jupiter longitude reductions in XII, 38 records on 27 dates also enter the published four-planet selection. That selection requires a dated, signed place and gives precedence to adopted values. The [screen for orbital geometry](figures/jupiter-orb.csv) retains all 62 identifiers and adds December 5 from XIII. Multiple reductions on one date remain linked by date. A nominal noon is a time assumption.

| Julian date | Annual equation | Change from using the true Sun in place of the mean Sun |
| --- | ---: | ---: |
| December 6, 1595 | −11.695° | +4.9″ |
| December 5, 1596 | −9.264° | +206.7″ |

The dates are a year apart and have nearly the same solar anomaly, about 169° from apogee. The effect on the computed Jupiter longitude differs by over 3′ because the two configurations fall on different parts of the annual equation. Across the XII selection the annual equation ranges from −11.695° to +10.806°. The records therefore supply contrasting geometries. The sensitivity of a calculation alone does not measure the solar eccentricity from these sights.

## Which observations reappear in Riccioli?

Riccioli explicitly cites Snellius for the Hessian selection on p. 307. Among [22 Jupiter–Aldebaran entries on pp. 307–310](figures/jupiter-reports.csv), two belong to this selection, five to reports attributed to Gassendi, and fifteen to the Bologna series. The printed headings, dates and companion stars establish the comparison before any subtraction.

- **September 13, 1597.** [Snellius, p. 64](https://arsastronomica.com/works/willebrord-snellius-observationes-hassiacae/) gives 2h45m after midnight and distances of 13°02′ and 13°02½′. Riccioli’s item 7 gives 14h45m, consistent with counting from the preceding noon, and reproduces the second distance. Both passages also mention Orion. Riccioli’s designation of the endpoint is incomplete. The agreement of the clock readings assumes the appropriate noon origin and leaves the date convention to be established.
- **October.** Snellius, p. 66, explicitly names Brake Castle and gives October 2 at 1h14m before noon. Riccioli’s item 8 falls under a Kassel heading and gives October 1 at 13h11m. Under the same noon convention the clocks differ by three minutes. Both give Aldebaran and Capella, with distances of 13°05′ and 23°47′. The site and time leave this identification conditional.

These reports cannot safely be added as independent observations. A repeated angle provides no new baseline for measuring distance.

### From a distance to a place

The later reports come after Tycho’s logs. On November 4, 1620 at Aix, Gassendi gave 18°30′ or 18°31′ from Aldebaran. He also compared Jupiter with the head of Medusa and checked the distance between two stars in Orion. His result was Taurus 16°25′ with latitude 1°18′ south. The [catalog links](figures/jupiter-reports.csv) for both versions of the Aldebaran distance point to the same reduction.

At Digne on December 14 and 17, 1633 the distances from Aldebaran decreased by 25′, from 22°21′ to 21°56′. Those from Orion’s left shoulder decreased by 16′. Gassendi put opposition on the 16th. In the February 1634 station report, the 17°17′ from Aldebaran applies to both the 15th and 16th. Two Orion distances accompany it. The reduction on Tycho’s reckoning gives Gemini 21°07′ with latitude 8′ south. A reference to Tycho’s calculation here supplies no additional sight by Tycho.

In Bologna, the [fifteen entries on p. 310](figures/jupiter-bologna.csv) belong to twelve mornings from July 15 to August 31, 1643. On August 9, 13 and 15 the paired reports differ by 20″, 30″ and 5″ respectively. Among these dates the smallest printed separation occurs on the 13th. Their gaps leave the instant of closest approach open. The table keeps the item order, taking the five fractions after a minute mark as parts of a minute. The other export preserves the catalog’s blank scalar values for those five expressions.

## Reproduction

Run `python examples/planetary_checks.py downloads/tychonides.sqlite --plot`. The [calculation](../examples/planetary_checks.py) reads the [catalog](../resources/catalog/README.md), the [published selection](../examples/four-planet-log.csv) and the [planetary theory](../examples/four_planets.py). The two short worksheets use the operands and signs on the cited pages. The calculation checks the full annual equation against the existing implementation before changing its solar argument.
