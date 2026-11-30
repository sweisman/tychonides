# Studies

Finished analyses built on the [Tychonides catalog](../resources/catalog/README.md).
Each entry gives the question, the result, what the result means for Tycho’s
observations and for the models of his day, the inputs, and how to rerun it.
The [status page](status.md) shows how these fit the wider objectives.

What Tycho recorded is the reference in these studies. Each account of a
planet’s motion, whether a sixteenth-century table or the modern JPL DE441
ephemeris, is measured by how far it falls from the recorded place. DE441 uses
none of Tycho’s observations, so his logs test it. Where a study has no
observation to measure from, its entry says so. The
[plain-language guide](plain-language.md) explains the terms and this rule.

| Study | Subject | Period |
| --- | --- | --- |
| [Mars reverses direction in 1595](#mars-reverses-direction-in-1595) | Four model geometries against Tycho’s reductions | September to December 1595 |
| [Mars at the oppositions of 1580 to 1600](#mars-at-the-oppositions-of-1580-to-1600) | A modern ephemeris, three constructions, and printed table predictions against Tycho’s longitudes | 1580 to 1600 |
| [Printed predictions for the Moon and planets](#printed-predictions-for-the-moon-and-planets) | Table and ephemeris positions printed in the logs against Tycho’s own values, with a modern ephemeris held to the same test | 1563 to 1601 |
| [Tycho’s solar theory](#tychos-solar-theory) | His equinoxes, apogee, and eccentricity against a modern ephemeris and his own altitude corrections | 1584 to 1588 |
| [The Sun at noon on the solstices](#the-sun-at-noon-on-the-solstices) | The obliquity and the Sun’s parallax from Tycho’s meridian altitudes | 1586 to 1595 |
| [Tycho’s solar theory from his noon altitudes](#tychos-solar-theory-from-his-noon-altitudes) | His equinoxes, intervals, apogee, and eccentricity rebuilt from the Sun’s logged noon altitudes under his corrections and under modern ones | 1586 to 1595 |
| [The Sun’s noon altitude through the year](#the-suns-noon-altitude-through-the-year) | Every meridian altitude of the Sun in Tycho’s logs against a modern ephemeris, and the correction that carries the readings to it, beside his and the modern one | 1586 to 1595 |
| [The Sun’s size and the Earth’s shadow in Tycho’s tables](#the-suns-size-and-the-earths-shadow-in-tychos-tables) | His printed semidiameters, and those of Longomontanus and Riccioli, against the Sun’s distance and the cone of the shadow | 1602 to 1665 |
| [The Sun’s apparent diameter from Aristarchus to Cassini](#the-suns-apparent-diameter-from-aristarchus-to-cassini) | The Sun’s size by author in Riccioli’s tables, and three measurements at Bologna, against the modern Sun | Antiquity to 1656 |
| [The Earth’s shadow measured in lunar eclipses](#the-earths-shadow-measured-in-lunar-eclipses) | The shadow from Tycho’s listed eclipse magnitudes and from the timings of the eclipse of 1642, against his table and the modern shadow | 1578–1642 |
| [The obliquity of the ecliptic from Pytheas to Riccioli](#the-obliquity-of-the-ecliptic-from-pytheas-to-riccioli) | The values in Riccioli’s table against the modern obliquity | 324 BC to 1650 |
| [Historical refraction tables](#historical-refraction-tables) | The printed tables of Tycho and Riccioli against a modern formula | 1602 and 1665 |
| [Mars, Jupiter, and Saturn corrections](#mars-jupiter-and-saturn-corrections) | Recorded parallax and refraction against modern values | 1582 to 1599 |
| [Mercury and Venus parallax](#mercury-and-venus-parallax) | Historical reductions and the 1590 Venus test | 1582 to 1610 |
| [The parallax of Mars in 1587](#the-parallax-of-mars-in-1587) | Mars-to-star distances of two nights against the log’s parallax and a modern one | February and March 1587 |
| [Mars from Kassel and from Uraniborg](#mars-from-kassel-and-from-uraniborg) | Distances of Mars from the same stars on the same nights at two observatories | 1593 and 1595 |

Every study is computed from the current catalog,
[release 1.4.6](../resources/catalog/README.md#download).

## Mars reverses direction in 1595

[Read the study](mars-apparent-motion.md)

- **Question.** How closely do Ptolemaic, Copernican, Tychonic, and modern
  constructions follow Mars through one retrograde passage as Tycho’s
  reductions record it, and how close were the table predictions he printed?
- **Result.** All four constructions produce the reversal. Where the log prints
  a usable hour, the JPL DE441 ephemeris lies about one arcminute from Tycho’s
  reductions. Historical curves tied to one opposition longitude differ from
  the log by 0.27° (Tychonic), 0.50° (Ptolemaic), and 0.67° (Copernican). That
  order changes with the assumed apsidal direction, so it does not rank the
  systems. From September 30 the printed Alphonsine predictions stay within 10′
  of the log, and the printed Copernican ones run 106′ to 119′ behind.
- **What it means.** Where the hour is known, Tycho’s longitudes of Mars and
  the modern ephemeris stand about an arcminute apart. A retrograde loop does
  not decide between a moving Earth and a resting one, because every
  arrangement produces it. The constructions differ through their constants
  and not through their arrangement. The Copernican tables of his day ran
  nearly 2° behind his places of the planet, far more than the scatter of his
  observations.
- **Inputs.** Twenty-one longitude reductions on 16 dates from *Opera Omnia*
  XII, pp. 443–460, [selected from the catalog](../examples/mars-observations.csv)
  by a written rule. The opposition anchor and Tychonic parameters come from
  Longomontanus’s *Astronomia Danica*. Modern positions are cached from JPL
  Horizons.
- **Limits.** One passage, with residuals that are correlated from night to
  night and carry no uncertainty. The Tychonic parameters were derived from a
  set of oppositions that includes this one. Nine rows have no usable hour and
  are evaluated at local noon.
- **Rerun.** `python examples/mars_1595.py --output docs/figures` regenerates
  the [results](figures/mars-1595-results.csv), the summary, sensitivity,
  validation, and prediction tables, and all three figures. The tables need
  NumPy and the figures need Matplotlib. A test regenerates the tables.

## Mars at the oppositions of 1580 to 1600

[Read the study](mars-oppositions.md)

- **Question.** Across the oppositions Tycho’s logs cover, how close does a
  modern ephemeris come to his reduced longitudes, how do the historical
  constructions follow each passage, and how close were the table predictions
  he printed?
- **Result.** At nine oppositions, where the log prints a usable hour, the JPL
  DE441 ephemeris lies 0.5′ to 4.6′ from Tycho’s longitudes. The printed
  Alphonsine and Copernican predictions stand up to 4.7° and 4.2° from them,
  with neither reliably closer. Curves tied to each opposition depart from the log
  by up to 0.6° for the Ptolemaic and Copernican constructions and up to 0.2°
  for the Tychonic one, which was fitted to these oppositions. Longomontanus’s
  fourteen tabulated oppositions reproduce from DE441 within 4′ in longitude
  and three hours in time, and the timing differences follow the 7′ by which
  his solar equation exceeds the modern heliocentric one.
- **What it means.** Over twenty years Tycho’s longitudes of Mars and an
  ephemeris that owes nothing to them stay within a few arcminutes of each
  other. The Alphonsine and the Copernican tables both stand degrees from his
  places, with neither reliably closer, so Mars could not settle the choice
  between them. The observations were far finer than the tables then
  available. Longomontanus’s table of oppositions and DE441 agree within 4′,
  and their differences in time follow the difference between the two solar
  theories and not the observations of Mars.
- **Inputs.** 149 longitude reductions and 125 printed predictions from
  *Opera Omnia* X–XIII, selected from the catalog by the rule written for 1595,
  with Longomontanus’s opposition table and cached JPL Horizons positions.
- **Limits.** The 1600 opposition is set aside because the catalog does not
  record the calendar of its entries. Sixty rows have no usable hour. Two rows
  far from the ephemeris are kept and listed for review. Nothing is refitted
  or withheld, so this is not a predictive test.
- **Rerun.** `python examples/mars_oppositions.py --output docs/figures`
  regenerates the [summary](figures/mars-oppositions-summary.csv), the other
  tables, and both figures.
  `python examples/mars_opposition_table.py --output docs/figures` regenerates
  the [opposition table comparison](figures/mars-opposition-table.csv). Tests
  regenerate the tables.

## Printed predictions for the Moon and planets

[Read the study](printed-predictions.md)

- **Question.** How close were the table and ephemeris positions that Tycho’s
  logs print for the planets, measured from his own values, and how does a
  modern ephemeris fare by the same measure?
- **Result.** On 31 dates near the oppositions of Mars where the log prints
  its hours, JPL DE441 lies a median of 0.8′ from Tycho’s longitude. The
  Copernican longitudes of Mars have a median difference from the log of 17′
  more than 60 days from opposition and 1.9° near it. The Alphonsine medians
  are 1.4° and 3.6°. For Saturn, the sixteen Alphonsine longitudes of 1586 to
  1595 run 2.2° to 3.2° ahead of the log, and the fourteen Copernican ones of
  1585 to 1594 stay within 12′ of it. The study has no log latitude for
  Saturn. Measured from DE441, the Copernican latitudes of 1591 lie about 1°
  south.
- **What it means.** Tycho printed the tables’ predictions beside his own
  places, and the comparison shows the tables standing a quarter of a degree
  to several degrees from them. Neither set is closer for every planet. The
  Copernican tables follow Saturn closely where the Alphonsine do not, and
  near the oppositions of Mars both stand degrees away. Each difference is far
  larger than the scatter of his observations.
- **Inputs.** 612 printed predictions from 1563 to 1601 and 458 values of the
  log on the same dates, [selected from the catalog](../examples/printed-predictions.csv),
  with cached JPL Horizons positions.
- **Limits.** The log prints an hour for 232 of the 505 comparisons. The other
  273 use local noon. The 107 predictions of the Moon are listed and
  not compared. Forty-two predictions of 1599 to 1601 are set aside because
  their calendar is not recorded. Samples for Mercury, Venus, and Jupiter are
  small. Seventeen more predictions carry a label that names no table, 76
  have no single complete date, and 64 latitudes have no printed direction,
  so they enter no comparison. The log’s values for Saturn carry no hour, so
  DE441 is measured against them at noon only. For September 27, 1591 the log
  prints two longitudes of Venus 3° apart, and both are counted. In May 1564
  the log and DE441 differ by 91′ to 107′.
- **Rerun.** `python examples/printed_predictions.py --output docs/figures`
  regenerates the [summary](figures/printed-predictions-summary.csv), the
  [results](figures/printed-predictions-results.csv), the
  [ephemeris check](figures/printed-predictions-ephemeris-check.csv), and the
  figure. A test regenerates the tables.

## Tycho’s solar theory

[Read the study](solar-theory.md)

- **Question.** Do Tycho’s printed equinoxes and intervals give his solar
  apogee and eccentricity, how do they compare with a modern ephemeris, and
  what explains the difference?
- **Result.** His construction reproduces: the printed intervals give an apogee
  of 95.5° and an eccentricity of 0.03585, as he prints. His equinoxes fall
  about three hours from JPL DE441, early in spring and late in autumn, which
  makes his summer half-year six hours longer than DE441’s and his
  eccentricity 6% larger. His own corrections to a solar altitude, a 3′
  parallax and a refraction of 44″ at the equinox altitude, displace the
  equinoxes by 3.4 hours and give an eccentricity of 0.0362 from the DE441
  Sun.
- **What it means.** Tycho’s solar theory holds together as a construction:
  his apogee and eccentricity follow from his equinoxes. Its difference from
  the modern heliocentric theory lies in the equinoxes, and the two
  corrections he applied to the Sun’s altitude are of the size that accounts
  for it. The study therefore points to his solar parallax and refraction,
  where they differ from the modern ones, and not to his instruments, though
  no instrument reading enters it. The difference reaches 7′ in his solar
  equation, and it shows again in the times of the Mars oppositions that
  Longomontanus tabulated.
- **Inputs.** Ten printed equinoxes and thirteen printed elements and
  constants from the *Progymnasmata*,
  [selected from the catalog](../examples/solar-theory-inputs.csv), Tycho’s
  solar refraction table from the refraction study, and cached JPL Horizons
  positions of the Sun.
- **Limits.** No instrument reading enters the study, so the ephemeris is its
  only measure of the equinoxes. The equinox table is a smoothed series with
  one vernal and one autumnal instant. The reduction models one exact meridian altitude in
  standard air. The pole altitude of the 1588 work is not printed in the
  chapter. The entries into the middle of Taurus and Leo are printed only as
  intervals.
- **Rerun.** `python examples/solar_theory.py --output docs/figures`
  regenerates the [equinoxes](figures/solar-theory-equinoxes.csv), the
  [intervals](figures/solar-theory-intervals.csv), the
  [elements](figures/solar-theory-elements.csv), and the figure. A test
  regenerates the tables.

## The Sun at noon on the solstices

[Read the study](solstice-altitudes.md)

- **Question.** How good are Tycho’s noon altitudes of the Sun at the
  solstices, what obliquity do they give, and what do they say about the Sun’s
  parallax?
- **Result.** On 81 days of 1586 to 1595 the altitudes lie 1″ from JPL DE441
  on average, with a scatter of 25″ in summer and 62″ in winter. With Tycho’s
  3′ parallax and his solar refraction they give an obliquity of 23° 31′ 26″,
  beside his printed 23° 31½′. With modern refraction and parallax they give
  23° 29′ 27″, beside DE441’s 23° 29′ 29″. With a refraction and a pole
  altitude taken from the stars, the two solstices agree when the Sun’s
  parallax is between −32″ and +31″.
- **What it means.** Tycho’s readings of the Sun’s noon altitude and the
  modern Sun agree to a fraction of an arcminute. His obliquity stands 2′
  above the modern one through the corrections he applied to the readings,
  the same parallax and refraction that separate his solar theory from the
  modern heliocentric one, and not through the readings. Reduced with
  corrections that owe nothing to the Sun, his own altitudes agree at the two
  solstices only for a solar parallax between −32″ and +31″. His 3′ lies
  outside that range. The modern 8.8″ lies inside it, and the method cannot
  tell 8.8″ from none.
- **Inputs.** 212 meridian altitudes of the Sun from *Opera Omnia* XI and XII,
  [selected from the catalog](../examples/solstice-altitudes.csv) by their
  labels and dates, Tycho’s printed constants and refraction tables, and
  cached JPL Horizons positions of the Sun.
- **Limits.** The method resolves the parallax to about half an arcminute. It
  separates 3′ from 8.8″ and cannot detect 8.8″. Standard air. The Sun’s
  longitude on each day is DE441’s. One winter day lies 3.7′ from DE441 and is
  kept as printed. Another 438 altitudes whose labels do not name the meridian
  are left out.
- **Rerun.** `python examples/solstice_altitudes.py --output docs/figures`
  regenerates the [days](figures/solstice-altitudes-days.csv), the
  [obliquities](figures/solstice-altitudes-obliquity.csv), the
  [parallax table](figures/solstice-altitudes-parallax.csv), the other tables,
  and the figure. A test regenerates the tables.

## Tycho’s solar theory from his noon altitudes

[Read the study](sun-seasons.md)

- **Question.** Do the Sun’s noon altitudes in Tycho’s logs give his printed
  equinoxes and his eccentricity, and what do the same altitudes give under
  modern corrections?
- **Result.** On 175 days of 1586 to 1595 the altitudes, reduced with his 3′
  parallax and his solar refraction, give the six printed equinoxes of 1586 to
  1588 within 4 minutes on average and 25 minutes at most. They put the vernal
  equinox 2.97 hours before JPL DE441 and the autumnal equinox 2.78 hours
  after it, and his construction then gives an eccentricity of 0.0357 beside
  his 0.03585. With modern refraction and parallax the same altitudes reach
  his four places within 0.33 hours of DE441 and give 0.0335, where DE441
  through the same construction gives 0.0338. His parallax accounts for 5.0 of
  the 5.5 hours by which his summer half-year exceeds DE441’s.
- **What it means.** Tycho’s solar theory is 6% more eccentric than the modern
  heliocentric one through one number, the Sun’s parallax of 3′, and not
  through his instruments or his method. With the modern parallax and
  refraction in its place, his own altitudes and his own construction give
  the Sun’s seasons within a fraction of an hour of DE441 and its
  eccentricity within 1%. Near the equinoxes the altitudes stand about 12″
  lower than his pole altitude and the modern Sun allow, and the study does
  not explain that.
- **Inputs.** 503 meridian altitudes of the Sun from *Opera Omnia* XI and XII,
  [selected from the catalog](../examples/sun-seasons-altitudes.csv) by their
  labels and dates, Tycho’s printed constants, equinoxes, intervals, and solar
  refraction table, and cached JPL Horizons positions of the Sun.
- **Limits.** DE441 serves as the clock: each arrival is stated against it.
  The three intervals rest on five to eight years of the log, not on the years
  of the printed ones. Standard air. Three days stand 5′ to 60′ from the
  others and are kept as printed; each window gives the median of its days.
  Which observations Tycho himself used is not known. Another 516 altitudes
  are left out by their labels.
- **Rerun.** `python examples/sun_seasons.py --output docs/figures`
  regenerates the [days](figures/sun-seasons-days.csv), the
  [arrivals by year](figures/sun-seasons-crossings.csv), the
  [intervals](figures/sun-seasons-intervals.csv), the
  [elements](figures/sun-seasons-elements.csv), the other tables, and the
  figure. A test regenerates the tables.

## The Sun’s noon altitude through the year

[Read the study](sun-year.md)

- **Question.** Through the whole year, how far do Tycho’s noon altitudes of
  the Sun stand from a modern ephemeris, and what correction for refraction
  and parallax carries them to it?
- **Result.** On 674 days of 1586 to 1595 the median reading is 23.5″ below
  the JPL DE441 Sun seen through modern refraction and parallax, with a
  scatter of 35″, and 581 days are within 1′. Above 50° the readings agree
  within 10″. From 12° to 42° they stand 24″ to 39″ below it. The correction that
  carries them to the DE441 Sun is within 47″ of the modern one at every
  altitude and 1′ to 2¾′ from Tycho’s, which raises the Sun above 25° where
  that correction lowers it.
  The departures change with the instrument and the year: the revolving
  quadrant reads 43″ below DE441 in 1590 and 1″ below it in 1591. Tycho’s eccentric circle
  and the modern ellipse differ by 15″ in noon altitude at most, and all but
  3.6″ of that is the same in spring and in autumn at one altitude. The share
  of the circle that the days show runs from −0.57 ± 0.13 to +1.23 ± 0.61
  with the form given to the offset in altitude.
- **What it means.** Tycho’s noon altitudes of the Sun and the modern Sun,
  seen through modern refraction and parallax, agree to about half an
  arcminute in every season. His readings stand much closer to the modern
  corrections than to the ones he printed: his parallax of 3′ and his solar
  refraction lie 1′ to 2¾′ from what his own readings show. What remains,
  about ½′ below 45°, shifts with the instrument and the year, which a
  difference in the modern place of the Sun would not do. The altitudes
  cannot tell his circle from an ellipse, because the Sun’s apogee lies near
  the solstice and the difference has the form of a difference in refraction.
  The Sun’s size can tell them apart, and the two studies of it do.
- **Inputs.** 1,838 meridian altitudes of the Sun from *Opera Omnia* XI and
  XII, [selected from the catalog](../examples/sun-year-altitudes.csv) by
  their labels, Tycho’s printed parallax, pole altitude, and solar refraction
  table, and cached JPL Horizons positions of the Sun.
- **Limits.** The latitude is the modern one, and Tycho’s pole altitude raises
  every figure by 17″. Standard air. Each reading is placed at apparent noon.
  The cause of the departures is not identified. Sixteen days stand more than
  3′ from DE441 and are kept as cataloged; on ten of them the gap is the Sun’s
  motion in one or two whole days. Another 1,495 altitudes are left out by
  their labels.
- **Rerun.** `python examples/sun_year.py --output docs/figures` regenerates
  the [days](figures/sun-year-days.csv), the
  [bands of altitude](figures/sun-year-bands.csv), the
  [instruments](figures/sun-year-instruments.csv), the
  [days for a check](figures/sun-year-candidates.csv), the other tables, and
  the figure. `python examples/sun_path_shape.py --output docs/figures`
  regenerates the
  [comparison of the circle with the ellipse](figures/sun-path-shape.csv).
  Tests regenerate the tables.

## The Sun’s size and the Earth’s shadow in Tycho’s tables

[Read the study](semidiameters.md)

- **Question.** Does the Sun in Tycho’s table of semidiameters change size as
  its distance requires, and is his printed shadow of the Earth the cone that
  his Moon and his solar parallax give?
- **Result.** His Sun swings 6.7% in size through the year, where the modern
  Sun of 1590 swings 3.4%. The appendix of the same book halves the eccentricity and
  gives 3.3%. His printed shadow is about 4′ narrower than the cone from his
  own lunar parallax and 3′ solar parallax, and read backward his numbers
  imply a solar parallax near −1′. Copernicus’s shadow in *De revolutionibus*
  stays within 1½′ of the cone of his own distances. The modern Moon and the
  modern shadow, widened for the atmosphere, imply 58″ by the same relation. Longomontanus
  reprints Tycho’s Sun and shadow in 1622, computes the cone himself, and
  finds his table 3½′ to 4′ narrower. Riccioli’s Sun of 1665 swings 3.4%, and
  his shadow runs from 17″ under the cone of his own table to 5′ over it.
- **What it means.** Tycho’s printed sizes do not all agree with his own
  distances. His Sun changes size with the eccentricity of its motion, which
  is twice the eccentricity that the modern heliocentric theory gives its
  distance. The appendix of his book halves it, Longomontanus does not, and
  Riccioli does. Tycho’s shadow comes from eclipses and not from his
  distances. Longomontanus knew that it was 4′ narrower than the cone and
  ascribed the difference to the air. Tycho’s parallaxes of the Moon and the
  Sun are both larger than the modern ones, which makes his cone wider than
  the modern one. Longomontanus concluded that eclipses cannot give the
  distances of the Sun and the Moon. None of these tables can test a solar
  parallax through a lunar eclipse. Such a test needs the shadow, the Moon’s
  parallax, and the Sun’s size measured together, with an allowance for the
  Earth’s atmosphere.
- **Inputs.** 456 printed values,
  [selected from the catalog](../examples/semidiameters-inputs.csv): Tycho’s
  table of semidiameters, six distances of the Moon, and two statements of
  the appendix from the *Progymnasmata*, Longomontanus’s table, computed
  shadows, and list of authorities from the *Astronomia Danica*, and six
  columns of Riccioli’s table from the *Astronomia Reformata*. Copernicus’s
  distances, sizes, and shadows are constants from *De revolutionibus*, Book
  IV, checked against a scan of the first edition.
- **Limits.** No observation enters the study. It covers the printed values
  of four authors. Tycho’s lunar parallaxes are computed from his printed
  distances. Longomontanus’s cells take their rows from their order.
  Riccioli’s shadow column is compared and not explained. The modern row is a
  mean with a fixed allowance for the atmosphere.
- **Rerun.** `python examples/semidiameters.py --output docs/figures`
  regenerates the [table](figures/semidiameters-table.csv), the
  [Sun’s sizes](figures/semidiameters-sun.csv), the
  [Moon table](figures/semidiameters-moon.csv), the
  [shadow table](figures/semidiameters-shadow.csv), and the tables for
  Longomontanus. A test regenerates the tables.

## The Sun’s apparent diameter from Aristarchus to Cassini

[Read the study](sun-diameter.md)

- **Question.** Does the Sun’s apparent size change through the year by the
  amount that the eccentricity of its motion gives, or by half of that, and
  what did the first careful measurements show?
- **Result.** In Riccioli’s tables of 1665 eleven rows of authors imply an
  eccentricity of the Sun’s distance between 0.015 and 0.018, and fourteen
  imply one between 0.031 and 0.046. The modern value is 0.0169. The table
  gives Tycho 0.032 and Longomontanus 0.034. Three measurements that Riccioli
  and Grimaldi made in 1654 and 1656 show a winter Sun 3.2% to 3.3% larger
  than the summer Sun, where the modern Sun was 3.4% larger on the same days
  and the whole eccentricity requires 7.1%. Each measured diameter is 22″ to
  26″ smaller than the modern Sun.
- **What it means.** The Sun’s size is direct evidence of its distance. Every
  author from Ptolemy to Longomontanus let the distance change by the whole
  eccentricity of the Sun’s motion, and Tycho’s Sun belongs with theirs. From
  Kepler on, the tables give half of it, which is the modern heliocentric
  amount. The
  measurements at Bologna decide between the two by more than ten times their
  own disagreement, and Riccioli concluded from them that the eccentricity
  must be bisected. The test needs only the Sun’s diameter in summer and in
  winter, each good to a few arcseconds, so it can be repeated with a camera.
- **Inputs.** 101 printed values of two tables, three measurements, and two
  eccentricities in the *Astronomia Reformata*,
  [selected from the catalog](../examples/sun-diameter-inputs.csv), and the
  modern Sun’s distance from a published series.
- **Limits.** The table is Riccioli’s compilation and gives no years. The
  three measurements are the ones he chose. Their deficit against the modern
  Sun is not explained. Tycho’s own measurements of the Sun’s diameter are
  not in the study.
- **Rerun.** `python examples/sun_diameter.py --output docs/figures`
  regenerates the [authors table](figures/sun-diameter-authors.csv), the
  [measurements](figures/sun-diameter-measured.csv), the
  [ratios](figures/sun-diameter-swing.csv), and the figure. A test
  regenerates the tables.

## The Earth’s shadow measured in lunar eclipses

[Read the study](eclipse-shadow.md)

- **Question.** How wide is the Earth’s shadow in eclipses that were actually
  observed, and does it match Tycho’s printed table or the modern shadow?
- **Result.** The digits that Tycho lists for four partial eclipses from 1578
  to 1598 give a shadow of 39′ 43″ on average. The modern shadow on those
  nights averages 39′ 51″, and his own table gives 43′ 02″. With the table’s
  shadow the eclipse of 1598 would have been total, and his list records
  11½ digits. Riccioli’s timings of the eclipse of April 14, 1642 by fourteen
  observers give 43′ 32″ with a standard error of 29″, where the modern shadow
  was 43′ 05″, Riccioli’s table gives 43′ 44″, and Tycho’s gives 44′ 42″. The
  length of the partial eclipse and the length of the total phase disagree by
  2′ 41″.
- **What it means.** Tycho’s own listed eclipses contradict his table of the
  shadow by more than 3′ and agree with the modern shadow within their
  scatter. An eclipse seen by eye fixes the shadow to about 1′ at best. The
  Sun’s parallax enters the shadow arcsecond for arcsecond, and the modern
  account widens the shadow by about 50″ for the atmosphere, so no eclipse of
  that age can show a parallax as small as the modern 8.8″. Tycho’s 3′ would
  need a shadow more than 2′ wider than his four eclipses show.
- **Inputs.** Four magnitudes from Tycho’s list of eclipses in the
  *Progymnasmata* and 54 contact times in the *Astronomia Reformata*,
  [selected from the catalog](../examples/eclipse-shadow-inputs.csv), with
  [cached positions](../examples/eclipse-shadow-ephemeris.csv) of the Moon and
  the Sun from JPL Horizons.
- **Limits.** Four eclipses carry the result for Tycho’s table, and one night
  carries the timings. The list does not say how the digits were found. The
  Moon’s path and size are modern. Tycho’s logs are not used. The catalog
  holds the phases of the eclipses he timed, and this study does not yet use
  them.
- **Rerun.** `python examples/eclipse_shadow.py --output docs/figures`
  regenerates the [table of digits](figures/eclipse-shadow-digits.csv), the
  [table of observers](figures/eclipse-shadow-1642.csv), the
  [summary](figures/eclipse-shadow-summary.csv), and the figure. A test
  regenerates the tables.

## The equation of time in Tycho’s eclipses of the Moon

[Read the study](equation-of-time.md)

- **Question.** Do the hours that Tycho printed for his eclipses of the Moon
  show the Sun’s uneven time, and does his table of the equation of time match
  the modern one?
- **Result.** For 15 eclipses timed on Hven from 1576 to 1596, the printed
  hour of the middle less the modern middle rises by 0.92 ± 0.18 minutes for
  each minute of the modern equation of time. Taking the equation of time off
  reduces the scatter from 11.1 minutes to 6.4. The printed middles then stand
  46.2 ± 1.7 minutes ahead of Universal Time, where the longitude of Uraniborg
  is worth 50.8. The 179 legible cells of his table stand a constant 7.6
  minutes above the modern equation of time and differ from it otherwise by
  0.44 minutes in the root mean square. Three of the 21 rows of his list match
  no eclipse as printed and are left out.
- **What it means.** Tycho’s clocks kept the Sun’s time, and his own eclipses
  show the equation of time that his table gives. The table has the modern
  shape to within a minute, and its constant is a choice of starting point.
  One eclipse timed by eye scatters by about six minutes, so 15 of them fix a
  longitude to about half a degree and cannot tell his table from the modern
  one. The equation of time is the same for a Sun that
  circles the Earth and an Earth that circles the Sun, so the test bears on
  his solar theory and his clocks, not on his arrangement of the planets.
- **Inputs.** 180 cells of the table and 21 hours of the list of eclipses in
  the *Progymnasmata*,
  [selected from the catalog](../examples/equation-of-time-inputs.csv), with
  [cached positions](../examples/equation-of-time-ephemeris.csv) of the Moon
  and the Sun from JPL Horizons.
- **Limits.** The hours are those of the printed list, not the beginnings and
  ends in the logs. The list does not name the place of each hour. The printed
  middles stand 4.6 minutes before the modern ones, and the study does not
  explain it. The
  tables of Origanus, Longomontanus, and Riccioli are not compared.
- **Rerun.** `python examples/equation_of_time.py --output docs/figures`
  regenerates the [eclipses](figures/equation-of-time-eclipses.csv), the
  [cells of the table](figures/equation-of-time-table.csv), the
  [summary](figures/equation-of-time-summary.csv), and the figure. A test
  regenerates the tables.

## The obliquity of the ecliptic from Pytheas to Riccioli

[Read the study](obliquity-history.md)

- **Question.** Do the obliquities that astronomers reported from antiquity to
  1650, as Riccioli tabulates them, show the decline that modern theory gives,
  and what do Riccioli’s corrections do to them?
- **Result.** From 880 to 1650 the 23 values under an author’s name fall by
  42″ ± 7″ a century, where the modern obliquity fell by 46.5″. The five
  medieval values lie within 1′ of it. The ancient ones scatter by 8′. From
  1416 to 1650 the values show no fall: the early ones lie up to 2½′ below
  the modern obliquity and the later ones up to 2′ above it. Riccioli’s seven
  corrected values stay within 1′ of one another over nineteen centuries.
  Tycho’s 23° 31′ 30″ stands 115″ above the modern obliquity of 1587. The shorter table that Riccioli printed in
  1651 gives 44.5″ ± 7.6″ a century from 880 to 1643. Sixteen of the 24
  values that the two tables share are the same. Between the books he raised
  his own value from 23° 30′ 00″ to 23° 30′ 20″ and changed three of his
  corrections by 5″ to 70″.
- **What it means.** Riccioli assembled this record to show a fixed obliquity.
  Taken as printed, it shows a changing one, at the modern rate, and his
  corrections are what make it flat. By his account Tycho held that the
  obliquity changes, and on that question the table sides with Tycho. Tycho’s
  own value is the highest of its century in the table. The solstice study
  shows that his altitudes give the modern value when modern corrections
  take the place of his. The table of 1651 repeats the medieval values and so cannot
  confirm the fall. It does show that Riccioli’s corrections were not fixed:
  his correction of Lansbergen stood 4″ below the modern obliquity in 1651
  and 66″ above it in 1665.
- **Inputs.** 41 values of one table in the *Astronomia Reformata* and 36 of
  one in the *Almagestum Novum*, selected from the catalog
  ([1665](../examples/obliquity-history-inputs.csv),
  [1651](../examples/obliquity-earlier-inputs.csv)) with the author and year
  of each row, and the modern mean obliquity from a published series.
- **Limits.** No observation enters the study. The tables are compilations at
  second hand by one author, and several rows are adopted values. The years
  are Riccioli’s. The fits are unweighted. 301 other printed obliquities in
  the catalog are not used, because their records give author and year in no
  single form.
- **Rerun.** `python examples/obliquity_history.py --output docs/figures`
  regenerates the [values](figures/obliquity-history-values.csv), the
  [fits](figures/obliquity-history-fits.csv), the
  [corrections](figures/obliquity-history-corrections.csv), the same three
  for the table of 1651, the
  [values that both tables give](figures/obliquity-history-both.csv), and the
  figure. A test regenerates the tables.

## Historical refraction tables

[Read the study](refraction-tables.md)

- **Question.** How do the refraction tables Tycho and Riccioli printed compare
  with modern refraction at the same altitudes?
- **Result.** Tycho’s fixed-star table stays within 1′ of modern refraction
  from 4° to 16°, then falls to zero at 20°, where modern refraction is 2′42″.
  His solar table runs 4½′ higher, which does not cancel his 3′ solar parallax.
  Riccioli’s equinoctial solar table equals Tycho’s solar table less that
  parallax, within about an arcsecond from 0° to 24°.
- **What it means.** Near the horizon Tycho’s refractions for the stars and
  the modern ones agree within 1′. He ended his star table at 20°, where
  modern refraction is still 2′ 42″, so above that his star altitudes carry
  no correction where the modern account applies one. His larger table for
  the Sun goes with his 3′ solar parallax and does not cancel it, so his
  corrected solar altitudes differ from modern ones by the net of the two.
  Riccioli took the solar table over and removed that parallax from it.
- **Inputs.** 310 table entries from the *Progymnasmata* and the *Astronomia
  Reformata*, [selected from the catalog](../examples/refraction-tables.csv)
  with their altitude arguments.
- **Limits.** Printed tables, not observed refraction. Modern values come from
  Bennett’s formula over a stated range of air conditions. Tycho’s lunar table,
  Longomontanus’s tables, and Riccioli’s reprint of Tycho lack recorded
  altitudes in the catalog and are left out.
- **Rerun.** `python examples/refraction_tables.py --output docs/figures`
  regenerates the [summary](figures/refraction-tables-summary.csv), the other
  tables, and the figure. A test regenerates the tables.

## Mars, Jupiter, and Saturn corrections

[Read the study](planetary-parallax-comparisons.md)

- **Question.** What diurnal-parallax corrections do Tycho’s records apply to
  the outer planets, and how do they change under modern distances and
  refraction?
- **Result.** The printed corrections reproduce from the distances Tycho
  adopted. For Mars in December 1582, 721 Earth radii gives the printed 3′39″
  at 40° altitude. Those distances come from the planetary models. Modern
  distances make the same corrections roughly twenty times smaller. None of
  the cited records is a parallax measured across a terrestrial baseline.
- **What it means.** The parallaxes in Tycho’s reductions of Mars, Jupiter,
  and Saturn are computed and not observed. They come from distances that his
  planetary models supplied, about one twentieth of the modern heliocentric
  distances. Where such a correction is applied it moves a place by
  arcminutes, where the modern parallax is a matter of arcseconds. The
  corrections follow from the scale of his system and do not measure it.
- **Inputs.** Reductions in *Opera Omnia* X–XIII and the *Progymnasmata*,
  Riccioli’s table of model parallaxes, and JPL Horizons distances for the
  recorded dates.
- **Limits.** The recorded geometry is held fixed while distance and refraction
  vary one at a time. Modern distances are taken at noon, independent of the
  source clocks.
- **Rerun.** `python examples/planetary_parallax.py --output docs/figures`
  regenerates the [outer-planet table](figures/parallax-outer-planets.csv) and
  every other table on the page from committed inputs. A test regenerates the
  tables.

## Mercury and Venus parallax

[Read the study](mercury-venus-parallax.md)

- **Question.** What parallax did Tycho calculate for Mercury and Venus, what
  did his March 1590 Venus test show, and what would modern distances give?
- **Result.** The printed corrections reproduce from the printed distances and
  altitudes, apart from one Venus reduction whose triangle discrepancy remains
  open. Tycho judged Venus’s parallax imperceptible where the Ptolemaic
  hypothesis led him to expect about 4′. His solar distance of 1,146 Earth
  radii makes horizontal parallaxes about 20.5 times the modern values.
- **What it means.** Tycho looked for the parallax of Venus and judged that he
  saw none, where the Ptolemaic hypothesis led him to expect about 4′. His solar
  distance is about one twentieth of the modern one, so every parallax he
  computed for the inner planets is about twenty times the modern value. The
  modern values lie below the scatter of his readings, so his test could not
  show them.
- **Inputs.** The *Progymnasmata*, *Opera Omnia* XII, and Longomontanus’s
  *Astronomia Danica*, with JPL Horizons distances for comparison.
- **Limits.** Scenario calculations from recorded readings. They show the
  sensitivity to each assumption and do not estimate a parallax. Across the
  seven Venus pairs the residuals scatter by 55″ to 80″, more than the 34″
  between the historical and modern parallax scales. The study assigns the
  days of the pairs in page order. They agree with the catalog’s dates and
  with the ephemeris.
- **Rerun.** `python examples/planetary_parallax.py --output docs/figures`
  regenerates the [seven-pair table](figures/parallax-venus-pairs.csv) and
  every other table on the page from committed inputs. A test regenerates the
  tables.

## The parallax of Mars in 1587

[Read the study](mars-parallax-1587.md)

- **Question.** Do Tycho’s distances of Mars from fixed stars on the nights of
  February 23 and March 10, 1587 show the 302″ horizontal parallax his log
  applies, or the 13″ of a modern ephemeris?
- **Result.** They show neither with any certainty. Five pairs of sessions give
  −312″, 289″, 259″, 47″, and 28″, with a mean of 62″ ± 108″. All distances
  fitted together give −13″ ± 33″ and scatter less about the modern parallax
  than about the log’s. Three whole sessions stand 1¼′ to 4¼′ from the computed
  distances, which is far more than a parallax of 13″ and as large as the one
  Tycho sought.
- **What it means.** Tycho’s distances of Mars from the stars do not fix the
  planet’s parallax. Whole sessions stand 1¼′ to 4¼′ from the computed
  distances, as much as the 5′ parallax he looked for and far more than the
  modern 13″. The campaign neither supports the parallax that his log applies
  nor shows the modern one. These two nights leave the distance of Mars
  open.
- **Inputs.** 48 distances with their printed clocks and recorded altitudes,
  [selected from the catalog](../examples/mars-parallax-readings.csv), modern
  positions of six stars, and cached JPL Horizons positions of Mars.
- **Limits.** Two nights and six stars. Standard air for both nights. The
  grouping of the fit was settled after a first look at the residuals, so every
  case is shown. The campaign of 1582 and 1583 is not covered.
- **Rerun.** `python examples/mars_parallax_1587.py --output docs/figures`
  regenerates the [distances](figures/mars-parallax-1587-readings.csv), the
  [pairs](figures/mars-parallax-1587-pairs.csv), the
  [fits](figures/mars-parallax-1587-summary.csv), the
  [clock check](figures/mars-parallax-1587-clocks.csv), and the figure. A test
  regenerates the tables.

## Mars from Kassel and from Uraniborg

[Read the study](mars-kassel.md)

- **Question.** On nights when Jost Bürgi at Kassel and Tycho’s observers at
  Uraniborg measured Mars from the same star, do the two sets of sextant
  distances agree?
- **Result.** In 14 pairs on seven nights of 1593 and 1595 they agree within a
  median of 1.7′, and 12 of the 14 within 3.1′. Kassel’s distances run 1.8′
  longer on average. Distances computed from JPL DE441 and modern star
  positions lie at most 1.4′ from Uraniborg’s readings and up to 5.5′ from
  Kassel’s. One further pair differs by 7° and is set aside: the log’s printed
  distance is in question.
- **What it means.** Two observatories working independently measured the
  same distances within about 2′. That bounds the disagreement of the sextant
  work of the time from the observations alone, with no modern theory. On
  these seven nights Uraniborg’s readings lie closer to a modern computation
  than Kassel’s do.
- **Inputs.** 22 distances from Snellius’s *Observationes Hassiacae* and 65
  from *Opera Omnia* XII with their printed clocks,
  [selected from the catalog](../examples/mars-kassel-readings.csv), modern
  positions of five stars, and cached JPL Horizons positions of Mars.
- **Limits.** Fourteen pairs, ten of them resting on a single Kassel reading.
  Kassel prints its hours to the half hour. Standard air for every night. The
  motion of Mars between two readings of a night comes from DE441, so the
  readings are also given as read. One reading is left out because its printed
  altitude contradicts its printed hour, by a rule added after the first run.
- **Rerun.** `python examples/mars_kassel.py --output docs/figures`
  regenerates the [readings](figures/mars-kassel-readings.csv), the
  [pairs](figures/mars-kassel-pairs.csv), the
  [summary](figures/mars-kassel-summary.csv), the
  [altitude check](figures/mars-kassel-altitudes.csv), and the figure. A test
  regenerates the tables.
