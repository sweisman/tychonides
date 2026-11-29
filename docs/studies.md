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
| [The Sun’s size and the Earth’s shadow in Tycho’s tables](#the-suns-size-and-the-earths-shadow-in-tychos-tables) | His printed semidiameters, and those of Longomontanus and Riccioli, against the Sun’s distance and the cone of the shadow | 1602 to 1665 |
| [The obliquity of the ecliptic from Pytheas to Riccioli](#the-obliquity-of-the-ecliptic-from-pytheas-to-riccioli) | The values in Riccioli’s table against the modern obliquity | 324 BC to 1650 |
| [Historical refraction tables](#historical-refraction-tables) | The printed tables of Tycho and Riccioli against a modern formula | 1602 and 1665 |
| [Mars, Jupiter, and Saturn corrections](#mars-jupiter-and-saturn-corrections) | Recorded parallax and refraction against modern values | 1582 to 1599 |
| [Mercury and Venus parallax](#mercury-and-venus-parallax) | Historical reductions and the 1590 Venus test | 1582 to 1610 |
| [The parallax of Mars in 1587](#the-parallax-of-mars-in-1587) | Mars-to-star distances of two nights against the log’s parallax and a modern one | February and March 1587 |
| [Mars from Kassel and from Uraniborg](#mars-from-kassel-and-from-uraniborg) | Distances of Mars from the same stars on the same nights at two observatories | 1593 and 1595 |

Every study is computed from the current catalog,
[release 1.4.3](../resources/catalog/README.md#download).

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
- **What it means.** Where the hour is known, Tycho’s longitudes of Mars are
  good to about an arcminute. A retrograde loop does not decide between a
  moving Earth and a resting one, because every arrangement produces it. The
  constructions differ through their constants and not through their
  arrangement. The Copernican tables of his day ran nearly 2° behind the
  planet, an error far larger than his observations could miss.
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
  Alphonsine and Copernican predictions miss them by up to 4.7° and 4.2°, with
  neither reliably closer. Curves tied to each opposition depart from the log
  by up to 0.6° for the Ptolemaic and Copernican constructions and up to 0.2°
  for the Tychonic one, which was fitted to these oppositions. Longomontanus’s
  fourteen tabulated oppositions reproduce from DE441 within 4′ in longitude
  and three hours in time, and the timing differences follow the 7′ excess of
  his solar equation.
- **What it means.** Over twenty years Tycho’s longitudes of Mars stay within
  a few arcminutes of an ephemeris that owes nothing to them. The Alphonsine
  and the Copernican tables both miss by degrees, with neither reliably
  closer, so Mars could not settle the choice between them. The observations
  were far better than any theory then available to explain them.
  Longomontanus’s table of oppositions is sound to 4′, and its differences in
  time trace to the solar theory and not to the observations of Mars.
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
  places, and the comparison shows the tables failing by a quarter of a degree
  to several degrees. Neither set is better for every planet. The Copernican
  tables follow Saturn well where the Alphonsine do not, and near the
  oppositions of Mars both fail. His observations were accurate enough to show
  each failure plainly.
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
  makes his summer half-year six hours too long and his eccentricity 6% too
  large. His own corrections to a solar altitude, a 3′ parallax and a
  refraction of 44″ at the equinox altitude, displace the equinoxes by 3.4
  hours and give an eccentricity of 0.0362 from the DE441 Sun.
- **What it means.** Tycho’s solar theory is sound as a construction: his
  apogee and eccentricity follow from his equinoxes. Its error is in the
  equinoxes, and the two corrections he applied to the Sun’s altitude account
  for it. The study therefore points to his assumed solar parallax and
  refraction, and not to his instruments, though no instrument reading enters
  it. The excess reaches 7′ in his solar equation, and it shows again in the
  times of the Mars oppositions that Longomontanus tabulated.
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
- **What it means.** Tycho’s readings of the Sun’s noon altitude are accurate
  to a fraction of an arcminute. His obliquity is 2′ too large because of the
  corrections he applied to them, the same parallax and refraction that
  distort his solar theory, and not because of the readings. Reduced with
  corrections that owe nothing to the Sun, his own altitudes rule out a solar
  parallax of 3′. They do not confirm the modern 8.8″, which lies below what
  the method can show.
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

## The Sun’s size and the Earth’s shadow in Tycho’s tables

[Read the study](semidiameters.md)

- **Question.** Does the Sun in Tycho’s table of semidiameters change size as
  its distance requires, and is his printed shadow of the Earth the cone that
  his Moon and his solar parallax give?
- **Result.** His Sun swings 6.7% in size through the year, where the Sun of
  1590 swung 3.4%. The appendix of the same book halves the eccentricity and
  gives 3.3%. His printed shadow is about 4′ narrower than the cone from his
  own lunar parallax and 3′ solar parallax, and read backward his numbers
  imply a solar parallax near −1′. The modern Moon and the real shadow, which
  the atmosphere widens, imply 58″ by the same relation. Longomontanus
  reprints Tycho’s Sun and shadow in 1622, computes the cone himself, and
  finds his table 3½′ to 4′ narrower. Riccioli’s Sun of 1665 swings 3.4%, and
  his shadow runs from 17″ under the cone of his own table to 5′ over it.
- **What it means.** Tycho’s printed sizes do not all agree with his own
  distances. His Sun changes size with the eccentricity of its motion, which
  is twice the eccentricity of its distance. The appendix of his book corrects
  this, Longomontanus does not, and Riccioli does. Tycho’s shadow comes from
  eclipses and not from his distances. Longomontanus knew that it was 4′
  narrower than the cone and blamed the air, where the cause is the parallaxes
  of the Moon and the Sun, both too large. He concluded that eclipses cannot
  give the distances of the Sun and the Moon. None of these tables can test a
  solar parallax through a lunar eclipse. A real test needs the shadow, the
  Moon’s parallax, and the Sun’s size measured together, with an allowance
  for the Earth’s atmosphere.
- **Inputs.** 456 printed values,
  [selected from the catalog](../examples/semidiameters-inputs.csv): Tycho’s
  table of semidiameters, six distances of the Moon, and two statements of
  the appendix from the *Progymnasmata*, Longomontanus’s table, computed
  shadows, and list of authorities from the *Astronomia Danica*, and six
  columns of Riccioli’s table from the *Astronomia Reformata*.
- **Limits.** No observation enters the study. It covers the printed values
  of three authors. Tycho’s lunar parallaxes are computed from his printed
  distances. Longomontanus’s cells take their rows from their order.
  Riccioli’s shadow column is compared and not explained. The modern row is a
  mean with a fixed allowance for the atmosphere.
- **Rerun.** `python examples/semidiameters.py --output docs/figures`
  regenerates the [table](figures/semidiameters-table.csv), the
  [Sun’s sizes](figures/semidiameters-sun.csv), the
  [Moon table](figures/semidiameters-moon.csv), the
  [shadow table](figures/semidiameters-shadow.csv), and the tables for
  Longomontanus. A test regenerates the tables.

## The obliquity of the ecliptic from Pytheas to Riccioli

[Read the study](obliquity-history.md)

- **Question.** Do the obliquities that astronomers reported from antiquity to
  1650, as Riccioli tabulates them, show the decline that modern theory gives,
  and what do Riccioli’s corrections do to them?
- **Result.** From 880 to 1650 the 23 values under an author’s name fall by
  42″ ± 7″ a century, where the modern obliquity fell by 46.5″. The five
  medieval values lie within 1′ of it. The ancient ones scatter by 8′. From
  1416 to 1650 the values show no fall: the early ones lie up to 2½′ low and
  the later ones up to 2′ high. Riccioli’s seven corrected values stay within
  1′ of one another over nineteen centuries. Tycho’s 23° 31′ 30″ stands 115″
  above the obliquity of 1587.
- **What it means.** Riccioli assembled this record to show a fixed obliquity.
  Taken as printed, it shows a changing one, at the modern rate, and his
  corrections are what make it flat. By his account Tycho held that the
  obliquity changes, and on that question the table sides with Tycho. Tycho’s
  own value is the highest of its century in the table. The solstice study
  shows that his altitudes give the modern value once his corrections are
  replaced.
- **Inputs.** 41 values of one table in the *Astronomia Reformata*,
  [selected from the catalog](../examples/obliquity-history-inputs.csv) with
  the author and year of each row, and the modern mean obliquity from a
  published series.
- **Limits.** No observation enters the study. The table is a compilation at
  second hand, and several rows are adopted values. The years are Riccioli’s.
  The fits are unweighted. About 330 other printed obliquities in the catalog
  are not used.
- **Rerun.** `python examples/obliquity_history.py --output docs/figures`
  regenerates the [values](figures/obliquity-history-values.csv), the
  [fits](figures/obliquity-history-fits.csv), the
  [corrections](figures/obliquity-history-corrections.csv), and the figure. A
  test regenerates the tables.

## Historical refraction tables

[Read the study](refraction-tables.md)

- **Question.** How do the refraction tables Tycho and Riccioli printed compare
  with modern refraction at the same altitudes?
- **Result.** Tycho’s fixed-star table stays within 1′ of modern refraction
  from 4° to 16°, then falls to zero at 20°, where modern refraction is 2′42″.
  His solar table runs 4½′ higher, which does not cancel his 3′ solar parallax.
  Riccioli’s equinoctial solar table equals Tycho’s solar table less that
  parallax, within about an arcsecond from 0° to 24°.
- **What it means.** Tycho measured refraction near the horizon well. He ended
  his star table at 20°, so altitudes of stars above that went uncorrected by
  up to 2′ 42″. His larger table for the Sun goes with his 3′ solar parallax
  and does not cancel it, so his solar altitudes carry a net error. Riccioli
  took the solar table over and removed that parallax from it.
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
  planetary models supplied, about twenty times too small. Where such a
  correction is applied it moves a place by arcminutes, and the true parallax
  is a matter of arcseconds. The corrections are no evidence for the scale of
  his system.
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
  distance was about twenty times too small, so every parallax he computed for
  the inner planets is about twenty times too large. The true ones lay below
  the scatter of his readings, so his test could not have found them.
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
  distances, which hides a parallax of 13″ and is as large as the one Tycho
  sought.
- **What it means.** Tycho’s distances of Mars from the stars could not detect
  the planet’s parallax. Whole sessions stand 1¼′ to 4¼′ from the computed
  distances, as much as the 5′ parallax he looked for and far more than the
  true 13″. The campaign neither supports the parallax that his log applies
  nor measures the real one. The distance of Mars stayed out of reach of his
  method.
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
  same distances within about 2′. That bounds the error of the sextant work of
  the time from the observations alone, with no modern theory. On these seven
  nights Uraniborg’s readings lie closer to a modern computation than Kassel’s
  do, so Tycho’s were the better of the two.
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
