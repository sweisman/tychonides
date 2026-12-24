# Longomontanus’s theories of Saturn, Jupiter, Venus, and Mercury

Longomontanus says that his restored planetary tables should yield longitudes and latitudes for observations beyond the worked examples. His computation begins at the epoch of Christ. In the outer planets it uses each planet’s own mean longitude, the Sun’s true motion, and the planet’s node. In Venus and Mercury the starting longitude follows the mean Sun. The tables supply a correction for motion on the eccentric and a second correction, which Longomontanus calls the prosthaphaeresis of the annual orb. For latitude the outer planets share a table indexed by distance from the node and annual anomaly. Venus and Mercury each have separate tables of declination and reflexion. [*Astronomia Danica*, book II of the Theorics, chapters 11–16 and 21–25](https://arsastronomica.com/works/longomontanus-astronomia-danica/)

## Against the observing logs

The comparison includes 404 longitude and latitude reductions or adopted values in Tycho’s four logs, from May 1564 to July 1601. It requires a single complete date, an explicit zodiac sign for longitude or a signed latitude. An adopted value takes precedence over other reductions for the same planet, coordinate and date. Each date carries one vote per planet and coordinate. The 118 exclusions consist of 67 with no single complete date, 32 without a latitude direction, 12 without a longitude sign, and seven superseded by an adopted value. [Selected entries](../examples/four-planet-log.csv) · [Every exclusion](../examples/four-planet-excluded.csv)

| Planet | Coordinate | Rows / dates | Rows with hours | Longomontanus minus log, RMS | DE441 minus log, RMS | Longomontanus minus DE441, RMS |
|---|---|---:|---:|---:|---:|---:|
| Saturn | Longitude | 117 / 84 | 4 | 28.1′ | 29.3′ | 7.5′ |
| Saturn | Latitude | 3 / 3 | 1 | 1.3′ | 0.6′ | 0.7′ |
| Jupiter | Longitude | 59 / 46 | 10 | 24.1′ | 22.6′ | 8.1′ |
| Jupiter | Latitude | 28 / 22 | 6 | 40.5′ | 40.4′ | 0.8′ |
| Venus | Longitude | 88 / 63 | 11 | 117.2′ | 117.4′ | 17.6′ |
| Venus | Latitude | 11 / 8 | 7 | 13.5′ | 9.5′ | 8.1′ |
| Mercury | Longitude | 83 / 52 | 15 | 53.9′ | 38.9′ | 40.1′ |
| Mercury | Latitude | 15 / 8 | 7 | 17.1′ | 8.7′ | 16.3′ |

These are differences in the named ecliptic coordinate, in arcminutes. The corresponding unweighted median absolute longitude differences between Longomontanus and the log are 5.8′ for Saturn, 7.7′ for Jupiter, 15.4′ for Venus, and 38.4′ for Mercury. The mean-square results include every eligible row. A source example is Jupiter’s latitude of 1°34′15″ south (*Opera Omnia* XII, p. 43). Its difference from DE441 is over 3°. Saturn on September 13, 1584 illustrates a different issue. A retrospective passage on the March 1570 observation at Augsburg interrupted the account. The September reduction belongs to the 1584 Hven campaign. Its calculation heading also gives its hour. The catalog retains its signed latitude and corrected date. [Differences and timing sensitivities](figures/four-planets.csv)

For 343 entries the comparison uses local noon. Recomputing Longomontanus’s longitude twelve hours to either side and taking the larger change gives median sensitivities of 2.3′ for Saturn, 3.7′ for Jupiter, 29.7′ for Venus, and 34.9′ for Mercury. The model epoch uses local hours at Uraniborg throughout, even for later observing sites. The modern reference gives the apparent geocentric longitude and latitude of date of the planet-system barycenter from JPL DE441. The historical date is taken as Julian where its calendar is unstated. From 1599 the output also gives the theory-minus-log difference if the date is Gregorian. For Venus on February 22, 1600, the timed row on XIII, p. 234 shifts from +605.5′ to −2.3′ under that alternative. Numerical agreement alone cannot settle which calendar the observer used. [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) · [Cached modern places](../examples/four-planet-ephemeris.csv) · [Reviewed row hours](../examples/four-planet-row-hours.csv)

## Recomputing the worked examples

The calculation uses the mean motions in 1,000 Julian years, with the daily motions identifying the whole revolutions. For the superior planets the second of the two initial rows on p. 357 supplies the epoch of Christ. The broken radix label is discussed by the edition, and the text independently gives Saturn’s mean longitude at this epoch as 2 signs 12°32′51″. The first equation and proportional minutes are interpolated at the eccentric anomaly. The equated anomaly of the orb gives the second equation and its excess. The excess is multiplied by the earlier proportion. The calculation retains the printed numerical cells, including those for which the edition suggests a correction in brackets. At a shared boundary between pages it uses the zero-degree row of the new sign. [Epochs and rates](../examples/four-planet-epochs.csv) · [Longitude canons](../examples/four-planet-longitude-canon.csv) · [Superior latitude canon](../examples/superior-planet-latitude-canon.csv) · [Inferior latitude canons](../examples/inferior-planet-latitude-canon.csv)

| Printed example | Longitude in the example | Longitude from the epochs | Difference |
|---|---:|---:|---:|
| Saturn, March 17, 1591 at 7½ p.m. | 82°45′35″ | 82°45′39″ | +4″ |
| Jupiter, April 14, 1591 at 11 p.m. | 224°19′43″ | 224°19′43″ | less than 1″ |
| Venus, April 14, 1607 at 8½ p.m. | 48°19′33″ | 48°19′05″ | −28″ |
| Mercury, same time | 49°32′07″ | 49°43′50″ | +11′43″ |

The Mercury example enters its mean anomaly of the orb as 2 signs 12°48′11″. The printed radix and long-period rate give 2 signs 13°48′40″ at that hour, about one degree farther along the orb. The difference persists when using the epoch without adjusting it to the example. For Saturn the original longitude example says 1591. The later latitude cross-reference gives 1595 for March 17 and repeats the same observed latitude. The comparison here uses the date printed with the longitude worked example.

## The Sun’s distance from Venus in 1610

At Copenhagen Longomontanus used a sextant to compare Venus with the low afternoon Sun while investigating Tycho’s solar perigee. His December 12 reading is timed at 2⅓ p.m. He describes December 13 as about the same time and December 15 as at the same altitude. December 16 has no printed hour. The last three comparisons use the December 12 hour. The table gives angular separations between the directions, including latitude. The modern directions are topocentric at Copenhagen and omit atmospheric refraction. The historical prediction uses its geocentric geometry. On December 12 he gives observed altitudes of about 4° for the Sun and 17° for Venus, and treats refraction in the separate solar reduction. [*Astronomia Danica*, p. 185](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [Sextant readings](../examples/venus-1610-distances.csv) · [Copenhagen ephemeris](../examples/venus-1610-ephemeris.csv)

| December, Julian | Measured separation | Longomontanus minus measured | DE441 minus measured |
|---|---:|---:|---:|
| 12 | 47°02′ | +17.8′ | +8.6′ |
| 13 | 47°01′ | +15.1′ | +6.7′ |
| 15 | 46°59′ | +8.5′ | +1.3′ |
| 16 | 46°55′ | +7.2′ | +0.9′ |

Applying Tycho’s solar refraction and Longomontanus’s mean refraction for Venus shortens the modeled sextant angle by 3.50′ to 3.94′ at the nominal times. The December 12 reduction also preserves the steps from the measured angle to a solar longitude ⅔′ above Tycho’s table. [Copenhagen refraction, clock sensitivity, and the perigee calculation](venus-copenhagen-1610.md)

Run `python examples/four_planets_select.py downloads/tychonides.sqlite` with the repaired catalog to select the readings. Run `python examples/four_planets.py --output differences.csv` for the offline comparison, the worked examples, and the four separations. The optional `--refresh` requests fresh ephemerides. [Selection script](../examples/four_planets_select.py) · [Theory and comparisons](../examples/four_planets.py)
