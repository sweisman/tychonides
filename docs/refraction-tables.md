# Historical refraction tables against modern refraction

**In plain terms.** Air bends light, so everything near the horizon looks
higher than it is. Tycho, Longomontanus, and Riccioli printed tables of how
much to take off. We compare 583 entries at their printed altitudes and trace
which of Tycho’s values appear in the later books. We also work out how
the 3′ parallax Tycho assumed for the Sun relates to his solar table and to
Riccioli’s. The [plain-language guide](plain-language.md) explains the terms.

In June 1589 Tycho’s observers measured the Sun through the day for this very
purpose. At 7° his two sights give 5′11″ and 5′29″ by his own method. The
solar table gives 12′45″. The ten-foot armilla gave declination while the quadrant gave altitude. Tycho added solar parallax to the apparent lift to infer refraction. The companion study works through both sights at 7° and traces two later reductions.
[The solar refraction experiment of June 1589](refraction-solstice.md) · [Where the tables enter other studies and plots](correction-comparisons.md#where-refraction-enters-the-studies)

![Tycho’s solar, lunar, and stellar refraction tables plotted against altitude, alongside Riccioli’s tables and a modern standard-air calculation](figures/refraction-tables.png)

Tycho heads the solar table *Tabula refractionum solarium* on printed p. 79 of the
*Progymnasmata*. The stellar table is *Tabula refractionum fixarum stellarum*
on printed p. 280, under *De refractionibus stellarum*. Both give refraction
in the vertical circle at a stated altitude. The purple circles and blue squares
in the figure come from those respective pages. The black line gives modern standard
air (10 °C, 1010 hPa). The gray band spans warm air (20 °C, 1000 hPa) to cold air
(−10 °C, 1030 hPa). [Solar table, p. 79](https://archive.org/details/bub_gb_CVOItHLenPEC/page/n92/mode/1up) · [Stellar table, p. 280](https://archive.org/details/bub_gb_CVOItHLenPEC/page/n346/mode/1up) · [Solar table in translation](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=102) · [Stellar table in translation](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=448)

| Altitude | Modern, standard air | Tycho, Sun | Tycho, fixed stars | Riccioli, Sun, equinoctial | Riccioli, fixed stars, equinoctial |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0° | 34′29″ | 34′00″ | 30′00″ | 31′00″ | 31′28″ |
| 5° | 9′53″ | 14′30″ | 10′00″ | 11′31″ | 11′57″ |
| 10° | 5′23″ | 10′00″ | 5′30″ | 7′03″ | 7′27″ |
| 15° | 3′38″ | 7′30″ | 3′00″ | 4′36″ | 4′58″ |
| 20° | 2′42″ | 4′30″ | 0′00″ | 1′40″ | 2′01″ |
| 30° | 1′43″ | 1′25″ | | | |
| 45° | 1′00″ | 0′05″ | | | |

## What the comparison shows

- **Tycho’s fixed-star table is close to modern refraction from 4° to 16°.** It
  stays within 1′ of standard air there, and within 7″ at 5° and 10°. It is
  4½′ below it at the horizon. It then falls to zero at 20°, where modern refraction
  is 2′42″.
- **The Sun-minus-star difference is 4′30″ at every whole degree from 1° through 20°.**
  Tycho says his comparisons over several years gave approximately 4½′, then describes subtracting 4½′ when drawing up the stellar table. The [earlier diaries](refraction-diaries.md) let us compare nine solar sights with four northern stars at closely matched altitudes. At 0° the
  entries are 34′ for the Sun and 30′ for the stars, a difference of 4′.
  The stellar table ends at 20°. The solar table sits 4.5′ to
  5.3′ above modern refraction from 5° to 12°, crosses it between 27° and 28°,
  and ends at 5″ at 45°, where modern refraction is 1′00″. [Tycho’s explanation](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=449) · [Source-linked entries](../examples/refraction-tables.csv)
- **The solar excess does not cancel his solar parallax.** Tycho took the Sun’s
  horizontal parallax as 3′, about twenty times the modern value. His
  refraction minus his parallax differs from the modern pair by +1.8′ at 5° and
  10°, −0.9′ at 20°, −2.8′ at 30°, and −2.9′ at 45°.
- **Above 20° his star altitudes carry no refraction correction.** Modern
  refraction there falls from 2′42″ at 20° to 1′00″ at 45°.

### Which rule follows the observations?

[Try the tables on the same stars](refraction-checks.md). At Uraniborg a curve from five mornings predicts the sixth better overall than Tycho’s printed stellar table. At Greenwich, compare the same star high and low. On three stars seen at close dates the observatory’s corrections leave a typical disagreement under 1″. A table can work well at one site and still need a local check at another.

## What a navigator subtracts

At 10° apparent altitude, Bowditch gives about **5.3′** of atmospheric refraction. Tycho prints **10.0′ for the Sun** and **5.5′ for fixed stars**. In a marine sextant sight the navigator first corrects the instrument’s index error and the dip of the visible horizon. Refraction lifts the image, so its correction lowers the altitude. The modern tables use the same mean atmospheric bending for sunlight and starlight at the same altitude. Pressure and air temperature can change the correction.

The *Nautical Almanac* also supplies a combined solar correction. A navigator sighting the Sun’s lower limb adds its apparent semidiameter to reach the center. For an upper-limb sight the navigator subtracts it. Solar parallax is another contribution. Comparing the Almanac’s combined Sun and star columns would therefore answer a different question from comparing Tycho’s two refraction tables. [Bowditch, *American Practical Navigator*, vol. II, §§605–608, 617](https://thenauticalalmanac.com/2024_Bowditch-_American_Practical_Navigator/Volume_2/09_Volume_2_Calculations_For_Navigation/Chapter_6_Sextant_Altitude_Corrections.pdf)

There are also direct modern measurements. In Barbados, observers photographed 14 sunsets over a sea horizon, measured the Sun’s upper limb and the horizon, and estimated variation at 14 apparent altitudes from 0.01° to 4.5°. The authors discuss the measurement uncertainty above 2°. The series measures the Sun alone and ends below the 10° comparison. [Sampson et al., *Applied Optics* (2008)](https://opg.optica.org/ao/abstract.cfm?uri=ao-47-34-H91)

[Compare the printed corrections with the original Spica sights and the Mars observations](refraction-parallax.md). The [lunar horizon row](refraction-parallax.md#what-did-newton-actually-correct) also allows a check on Newton’s description of Tycho’s table.

## Tycho’s tables in the later books

Longomontanus prints 46 solar, 46 lunar, and 21 stellar entries on p. 285.
Riccioli reprints the same three series on p. 57. For the Sun and stars, 65
of Longomontanus’s 67 entries agree with Tycho’s. At 5° he gives 14′13″ for
the Sun against Tycho’s 14′30″. At 19° he gives 1′00″ for the stars against
Tycho’s 0′30″. Riccioli’s reprint agrees with Tycho in all 67 places.
[*Astronomia Danica*, p. 285](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [*Astronomia Reformata*, p. 57](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

Tycho’s lunar table occupies three panels. The catalog edition gives two
readings at 15°, 8′09″ at the foot of the first panel and 8′00″ at the head
of the second. Both later books give 8′00″. At 22°, Tycho and Longomontanus
give 4′35″ and Riccioli gives 4′25″. At 30°, the last figure at the foot of
Tycho’s middle panel is indistinct in the Zürich copy. The third panel starts
with a legible 1′45″, which Longomontanus also gives. Riccioli gives 1′40″.
Each legible edition reading enters the comparison separately. The incomplete
cell keeps its altitude and identity in the exclusions. The catalog leaves
the lunar page field blank. The page number 124 is visible above the table
in the Zürich copy. [Tycho’s printed p. 124](https://www.e-rara.ch/i3f/v20/84335/full/1200,/0/default.jpg) · [Each pair of readings](figures/refraction-tables-transmission.csv) · [Exclusions](../examples/refraction-tables-excluded.csv)

## Riccioli’s seasonal tables

Riccioli’s equinoctial solar table equals Tycho’s solar table less Tycho’s own
solar parallax in altitude. From 0° to 24° the two agree within 1.1″ at every
degree except 7°, where they differ by 6.6″. At 25° and 26°, where that
difference would be negative, Riccioli prints zero. The
[derivation check](figures/refraction-tables-derivation.csv) lists every
altitude. Riccioli states the step himself. He corrects Tycho’s solar
refractions by subtracting the Tychonic parallax and calls the remainder the
simple solar refractions, as distinct from the refraction with
parallax that Tycho tabulated. He credits his Table 40 to observations by
Tycho, other observers, and himself. The numerical comparison alone cannot
identify how he combined them for each entry. [*Astronomia Reformata*, book I, chapters XIV–XV and Table 40](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

For the Sun, his winter values exceed his summer values by 7% at the horizon,
19% at 5°, and 41% at 15°. A 25 °C change in air temperature changes modern
refraction by about 9% at every altitude. The seasonal spread in his tables
therefore grows with altitude in a way temperature alone does not produce. The
[season file](figures/refraction-tables-seasons.csv) gives each pair.

One entry breaks its table’s sequence. The summer fixed-star value at 10° is
7′38″, above the 7′06″ at 9° and the 6′11″ at 11°. It is kept as the catalog
and the final edition give it. [Sequence check](figures/refraction-tables-sequence.csv)

## Limits

- **Observed refraction varies across sessions.** The log supplies separate
  campaigns for Spica in 1586 and for the Sun in March 1587 and June 1589.
  [Spica and the March Sun](refraction-logs.md) · [The June solstice](refraction-solstice.md)
- **The modern values use Bennett’s formula for apparent altitude.** The
  conditions at Uraniborg and Bologna on any night are unknown, and the band
  shows how much they matter. Each table’s argument is taken as apparent
  altitude.
- **The column identifies the altitude.** For 274 cells we matched the printed
  row and panel to the catalog identity of the altitude. The pairs yield 273
  exact corrections and one incomplete reading. Seven further catalog entries
  on these pages describe atmospheric variation, other observers’ results, or
  a rule in the prose. [Argument and correction identities](../examples/refraction-table-arguments.csv)

## Inputs and reproduction

The [selection script](../examples/refraction_select.py) reads
[Tychonides 1.4.10](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.10)
and writes the [table entries](../examples/refraction-tables.csv) with their
catalog identities. The [analysis script](../examples/refraction_tables.py)
writes the [entry-by-entry comparison](figures/refraction-tables-comparison.csv),
the [summary](figures/refraction-tables-summary.csv), the checks linked above,
and the figure. The summary leaves the single-value field at 15° blank for
Tycho’s Moon. The entry-by-entry file gives both readings with their panel
numbers. The script runs offline and needs NumPy for the tables and Matplotlib
for the figure.

Modern refraction is `R = 60 cot(h + 7.31/(h + 4.4))` arcseconds for apparent
altitude `h` in degrees, multiplied by `(P/1010)(283/(273 + T))` for pressure
`P` in hectopascals and temperature `T` in degrees Celsius. Tycho’s solar
parallax in altitude is `asin(1/1146) cos h`, from his solar distance of 1,146
Earth radii. [Bennett’s refraction formula](https://doi.org/10.1017/S0373463300022037)

```sh
python examples/refraction_select.py downloads/tychonides.sqlite
python examples/refraction_tables.py --output docs/figures
```

Only the second command is needed to regenerate the tables and figure.
