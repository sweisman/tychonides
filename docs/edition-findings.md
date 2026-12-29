# Edition findings

These findings document discrepancies in the [published editions](sources.md) and their printed-source witnesses. Corrections remain separate from the recorded readings. The [review policy](edition-issues.md) distinguishes edition problems, printed-source variants and pipeline defects.

Browse findings for [Origanus](#origanus), the [Progymnasmata](#progymnasmata),
the [Thesaurus Observationum](#thesaurus-observationum),
[Riccioli](#riccioli), [Longomontanus](#longomontanus), [Flamsteed](#flamsteed) and
[Snellius](#snellius). Each entry retains
its source scope and interpretation limits; inclusion here does not imply a
confirmed translation error or an automatically applied correction.

## Flamsteed

On p. 396 of *Historia Coelestis Britannica*, I, the refraction table headed 1698
has two panels. The edition queries the units digit in two seconds columns.
The [first Munich copy](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=470)
and the [second](https://www.digitale-sammlungen.de/en/view/bsb10866142?page=466)
both show open zeroes. In the right panel, at 59° from the zenith, the
seconds cell marked `2[?]″` reads 20″, giving 1′20″. In the left panel at
75°, `0[?]″` reads 00″, giving 3′00″. These are high-confidence readings
of the print. The [study table](../examples/flamsteed-refraction.csv) keeps
the queried expressions, blank catalog values and witness readings in
separate fields. The [diurnal parallax comparison](diurnal-mars.md) uses
the witness readings for interpolation.

### Solar refractions in June 1678

Four rows on printed pp. 369–373 disagree when the observed zenith distance and the printed refraction are subtracted from the computed zenith distance. The Munich witness shows the numerals in question.

| Page and edition line | Observed | Computed | Printed refraction | Remainder |
| --- | ---: | ---: | ---: | ---: |
| [369](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=443), 23430 | 89°50′ | 90°25⅚′ | 34½′ | +1′20″ |
| [371](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=445), 23530 | 78°00′ | 78°00½′ | 2½′ | −2′ |
| [373](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=447), 23618 | 89°10′ | 49°33′ | 23′ | −40° |
| [373](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=447), 23647 | 85°00′ | 85°08⅔′ | 18⅔′ | −10′ |

The subtraction alone cannot determine which field to change. The [row audit](figures/optical/solar-reductions.csv) retains the discrepancies. The [comparison with the later table](refraction-checks.md#a-second-record-from-greenwich) also gives the result using only complete rows whose subtraction checks.

## Origanus

### Origanus: proportional-table coverage

The published rendering of the folded proportional-motion table, inserted
after printed p.140, supplies four rows of the upper triangle, the lower-left
groups 1–8 and the final row across all thirty groups. These are the panels
available for numerical ingestion; the other interiors remain unrepresented.
This is a coverage limitation, not evidence that the supplied numerals are
inaccurate. Structural blanks, queried entries and the overlap between panel
renderings remain distinct. No missing cell is reconstructed from a numerical
pattern. See the [published source directory](sources.md).

### Origanus: differences within worked predictions

Part II, chapter III contains several statements that remain distinct in the
catalog. The hourly-motion example ends with 13 June, although the preceding
example uses 13 August; the edition's note identifies the printed month as
June. In the September example, the first lunar table entry carries Libra,
while its header and the later working use Virgo. The Vienna example proposes
15 April but closes by referring to the “5th day.” These are documented
differences within the supplied edition. No numeral, zodiac sign or date is
silently replaced, and the catalog does not assign a settled cause to every
difference. See the [published source directory](sources.md).

### Origanus: two lunar-latitude calculation results

Part II, chapter IV gives a direct lunar-latitude calculation followed by a
prosthaphaeresis calculation of the same example. The first prints the sine
485475 and latitude 2°46′57″; the second prints 486475 while calling its result
“as before.” Both numerical occurrences remain unchanged. This is a difference
within the supplied edition; its cause has not been established, and no
transcription correction or reconstructed replacement has been adopted.
See the [published source directory](sources.md).

### Origanus: ascensional-radix headers

Part II, chapter VI, printed p.199 labels the first two ascensional-radix
columns ♈ and ♉. The edition's notes identify the corresponding rows as ♎
and ♏. The catalog preserves both printed headers and their qualifications;
it does not replace the numerical entries or infer their argument signs from
the size of the values. See the [published source directory](sources.md).

### Origanus: a correction without its seconds, p.221

In a table on printed p.221 the edition gave one cell as “311° 25′ 55″
[recte: 311° 29′]”. The mark stated the corrected degrees and minutes and
left out the seconds. The corrected difference in the row above and the
difference beside the cell both lead to 311° 29′ 55″. The catalog does not
take a figure that the mark does not state, and release 1.4.2 kept
311° 25′ 55″. The edition of November 29, 2026 gives the corrected figure in
full, “311° 25′ 55″ [recte: 311° 29′ 55″]”, and no longer queries the
difference of 58′ 53″ beside it. Release 1.4.3 holds 311° 29′ 55″ for the
cell and gives the difference its value.

## Progymnasmata

### Ptolemy’s interval for Spica on page 254

The edition gives 21°21′ for the advance of Spica from Ptolemy to Tycho. The Zürich copy prints 21°23′. The two end positions on pp. 253–254 also subtract to 21°23′. The precession study retains the edition reading and identifies the printed witness beside it. [Printed p. 254](https://www.e-rara.ch/zut/content/pageview/84465) · [Calculation](precession.md)

### Progymnasmata: minute panel described as hours

In the *In Horis et Minutis* table, printed p.14, the English description,
right-panel caption and index label describe 31–60 as hours. The
[printed heading](https://www.e-rara.ch/i3f/v20/84309/350,360,1600,300/full/0/default.jpg)
places that panel in the minute band with angular M/S columns. The left panel
explicitly supports both H/G-M-S and Mi/M-S-T readings. The proposed correction
is to label the right panel minutes 31–60, including the reference to minute45.
This is a confirmed descriptive-unit issue; no numerical transcription change
is indicated. The catalog records the right-hand arguments in minutes and
retains both uses of the left-hand figures.

### Progymnasmata: two interval and attribution clarifications

The edition's note 685 identifies two wording limitations in the discussion of
Gemma's observations. On printed p.560, “the difference between the polar and
the polar distance” obscures two distinct intervals: the New Star–Pole Star
separation and the Pole Star's distance from the pole. On p.561, “by his paternal
contrast” is left in the text where the note explains the sense as “from his
father's observation.” These are documented translation qualifications, not
numerical transcription errors. The proposed clarifications remain separate
from the edition's wording. See the [published source directory](sources.md).

### Progymnasmata: suspected Hainzel identification discrepancy

On printed p.566, the bracketed identification of the Augsburg consul names
Johann Baptist Hainzel when recalling the 7 November sighting. The earlier
account quotes that testimony in Paul Hainzel's letter, signed with his name
on p.538. This is an internal attribution discrepancy requiring clarification;
neither name is silently substituted, and no date or numerical reading changes.
See the [published source directory](sources.md).

### Progymnasmata: unit question in a recalled parallax bound

On printed pp.701–702, the English account twice recalls a limit as “three
seconds”; the earlier Kassel discussion gives a bound in minutes. The relation
between these statements and the printed unit wording remains unresolved. This
is a suspected unit ambiguity requiring a targeted source check. Retain the
edition's wording and qualify its interpretation; no correction is adopted.
See the [published source directory](sources.md).

### Progymnasmata: suspected month of a Venus observation, p.182

Printed p.182 dates a distance between the Sun and Venus “In the year 1588, on
26 September.” The same passage gives the Sun’s right ascension as 220° 41′ 5″
and its declination as 15° 50½′ south, and the edition marks the Sun’s sign as
uncertain between Virgo and Scorpio. On p.103 the second solar example, dated
“26 October of this same year 1588,” has the Sun near the middle of Scorpio
with a right ascension of 220° 41′ 47″. The two passages agree on the Sun’s
place and differ in the month. The scan reads *Die 26 Septemb.* at the foot of
p.181, where the sentence begins, as the edition does. On p.182 the passage
goes on to the observation of “the next day following, 27 October” (*Die
autem proximè sequenti 27 Octob.*). This is a slip of the month in the print.
The catalog keeps 26 September as printed. See the [published source directory](sources.md).

### Progymnasmata: readings corrected in the edition after ingestion

The edition has changed the numerals of thirteen readings since the catalog
was made. Every reading of the book was compared with the current edition at
its own place. The working catalog holds the edition’s reading of each and
keeps the earlier one in its review record.

| Locus | Reading at ingestion | Reading in the edition now |
| --- | --- | --- |
| Description of the title figure, longitude beside the latitude 55 55 | 36 41 | 3⁰6 4′5 |
| p.26, excess of the interval from Aries to Libra over the assumed value | 2 minutes | 11 minutes |
| p.28, greatest declination once adopted | P.23.M.31½ | P.23.M.31 |
| p.35, excess of the polar altitude of Frauenburg over Copernicus’s value | 22′¾ | about 2¾ minutes |
| p.51, the Sun’s apogee in Cancer | 4° 5′ | 4¼° |
| p.61, table of the Sun’s equation, row 29 | 1° 5′ 36″ | 1° 5′ 26″ |
| p.64, ephemeris of the Sun for 1572, February 29 | 20° 5′ 28″ | 20° 5′ 38″ |
| p.65, ephemeris of the Sun for 1572, December 7 | 25° 43′ 35″ | 25° 43′ 36″ |
| p.206, latitude of the star at the end of the reckoning | 5° 30⅝′ | 5° 30⅚′ south |
| p.208, complement of the star’s declination | 76° 59¼′ | 76° 59⅓′ |
| p.227, difference of ascension of two stars | 41°.41¼′ | 41°.41⅓′ |
| p.461, observed diameter of the Moon | 32⅓ minutes | 32½ minutes |
| p.764, a diameter concluded by another author | 46 miles and 49⅔ minutes | 46 miles and 49⅓ minutes |

The edition’s notes at most of these places say that the edition formerly
read the old figure. They are corrections of the edition’s transcription, not
variants of the print. The changes in the title figure, on p.35, and in the
three table cells have not been traced to a note. The catalog keeps the title
figure as written, without a value. See the
[published source directory](sources.md).

### Progymnasmata: the edition rebuilt on November 27, 2026

The edition was rebuilt with repaired tables and with its editor’s
corrections set beside the printed figure, as in “4° 5 [recte: 15]′ 34″.” Every
reading of the book was compared with the rebuilt edition at its own place,
and release 1.4.1 gives 70 readings the expression that their line now
prints. In 61 the line carries such a correction. The value follows the
corrected figure, the expression keeps the printed figure with its mark, and
the review record keeps the value of the printed figure. Six more are
longitudes whose sign of the zodiac the editor corrects, and they are counted
from the corrected sign. In three the edition has changed the numerals.

The catalog does not apply every mark.

- A correction that the editor queries, as in “[recte: 25?]”, is not applied.
  The reading keeps the printed figure.
- 22 marks give Dreyer’s recomputation of a figure that Tycho published. 20
  are positions in Tycho’s catalog of fixed stars, which Dreyer ascribes to
  an error of calculation or a slip of the pen, among them
  the place of α Persei. The other two are the end of a lunar eclipse on
  p.136 and a longitude in the demonstration for Cassiopeia on p.288. The
  catalog keeps the published figure as the value and holds Dreyer’s figure
  as a separate record beside it.
- On p.517 the mark corrects “two degrees” to “twenty-two degrees” in words.
  The reading keeps 2° and a separate record holds 22°.
- On p.123 a mark gave the Sun’s place in another form, a count of signs for
  degrees within Aries. The scan prints ♈ 5° 7′ 26″. The edition rebuilt on
  November 29 withdraws the mark, and the record of its figure left the
  catalog.

Release 1.4.1 left five places open: the letters that stand for figures in
“34 / 1S [recte: 18] //” (p.23) and “106° c [recte: 0]′” (p.546), the queried
figures of “172° 39′ 1[?]25 [recte: 25]″” (p.88) and “25 [recte: 52]′ 35 [?]″”
in the table of lunar parallaxes, and the alternative “⟦⅘/⁴⁄₃⟧” on p.632.

The edition was rebuilt again on November 29, 2026, after its queried
corrections and these places were read on the scan. Release 1.4.2 gives 32
readings the line as it now stands. 11 change their value, 16 gain one, and
5 keep theirs. Twelve follow a correction that the edition no longer
queries, as in “8 | 72 [recte: 22] | 46 | 36”. Two of the five places are
read. The cell on p.88 is 172° 39′ 25″, where a stray stroke stood before
the 25, and the cell of the table of lunar parallaxes is “25 [recte: 52]′
35″.” Six records of a figure that the edition no longer gives beside its
reading left the catalog. Seven corrections stay queried.

Three places stay open. The type prints letters for the figures on p.23 and
p.546. Their marks stand, and the catalog cannot yet set a correction
against a letter. The scan does not settle the alternative on p.632. Each
keeps its expression and no value.

### Progymnasmata: unit marks in the hourly table of the Sun’s mean motion, p.59

The table *In Horis* on printed p.59 gives the Sun’s mean motion in 1 to 24
hours. Until November 27, 2026 the edition set each row in one cell and marked
its three numbers as hours, minutes, and seconds of time, as in “6^h^ 14^m^
47^s^”. The second
and third numbers are the motion in minutes and seconds of arc: in 24 hours
the row gives 59 8, the daily motion of 59′ 8″. The scan heads the three
columns *H.*, *M.*, *S.* under the title of the Sun’s mean motion in
longitude, and the table of days beside it *D.*, *G.*, *M.*, *S.* This was an
error in the unit marks of the edition. The rebuilt edition sets the hours in
a column of their own and marks the motion as arc, as in “14′ 47″.” No numeral
changed. The catalog holds the hours and the motion apart and records the
motion as an angle.

## Thesaurus Observationum

### Suspected incomplete glyph note: XI p.232

The editorial note explaining the uncertain sign after “lower head” ends
mid-comparison, after “like”, with an opening quotation mark. Its explanation
appears truncated. The tentative Gemini identification remains qualified;
no missing wording is supplied and no numerical reading is changed.
See the [published sources](sources.md), XI p.232.

### Unresolved solar zodiac signs: XII p.413

The solar longitudes 2°14⅓′ and 2°6¼′ retain unresolved signs in the edition.
The printed glyphs suggest Scorpio, recorded as a candidate identification for
further witness review. Both numerical angles remain unchanged, with no accepted
zodiac origin or corrected coordinate. The solar right ascension is not used to
supply a missing sign. See the [published edition and original scan](sources.md),
XII p.413.

### Suspected lunar-altitude header ambiguity: XII p.411

The Moon–Mars table is continuous in the print, with a local “upper limb”
annotation for 58°20′. The edition splits the table and repeats a “lower horn”
header above the later 57°35′ altitude. That added header may overstate the
later reading's limb association. The catalog preserves 57°35′ as a lunar
altitude with an unresolved limb, alongside the explicitly labeled lower-horn
57°45′ and upper-limb 58°20′ readings. This is a suspected layout ambiguity;
neither a numerical correction nor a settled limb identification is adopted.
See the [published edition and original scan](sources.md), XII p.411.

### Daily-motion wording: XII p.298

The December 19 comparison says “reduced by the daily motion for 34 M.” The
Latin attaches 34 M. to the daily motion; parallel passages use the same
terminology for angular daily rates. The catalog therefore records 34′ per
source day, separately from the calculation epochs. The English “for” is
documented as a suspected quantity ambiguity because it may suggest a
34-minute elapsed interval. A proposed clearer rendering is “reduced using a
daily motion of 34′.” No numeral or source edition has been changed. See the
[published edition and original scans](sources.md), XII p.298.

### Repeated endpoint header: XII p.293

In the section headed October 3, the edition repeats an Aries-distance header
above the 8h0⅔m row. The printed page continues the Vulture sequence across the
column break and returns to Aries only at the subsequent *Rursus* label. The
catalog therefore identifies the 51°40′ separation as Mars–Vulture, preserving
the numeral and documenting the misleading added header separately. The same
heading's footnote reports October 1 in the manuscript; that is a source date
variant, without an adopted correction to the heading. See the
[published editions and scans](sources.md).

### XI p.335: internal numerical mismatch

| Locus | Status | Finding and treatment |
| --- | --- | --- |
| *Opera Omnia* XI, p.335, 3 December 1589 evening table, second row of the declination column | Confirmed internal numeric mismatch | The English rendering gives 17°23¾′; the bracketed transcription and printed page show 17 23 with a stacked 8/4 fraction. The literal readings differ by 75 arcseconds. Preserve both and disclose the variant; an intended historical value or typographical emendation has not been established. Shared normalization remains unresolved. |

This finding concerns a record outside Pafko's workbook subset. It does not alter the completed workbook reconciliation. The bracketed transcription preserves the printed fraction; the issue is the unmarked numerical difference in the English rendering. No correction is adopted merely because the printed fraction is unusual.

### XII p.45: lost Spica-column association

The simplified three-column transit tables leave two values without their original column label. Native scan geometry places both in the continuing **Spica west** column:

| Source locus | Value | Recovered quantity |
| --- | --- | --- |
| 20 December 1590, Mars transit row | 15°30′ | Spica's west meridian distance |
| 28 December 1590, Mars transit row | 20°6′ | Spica's west meridian distance |

This is a confirmed loss of layout information, not a numerical transcription correction. Add the Spica-west label while retaining the separate Mars transit clock and the original numeral. The research catalog records the recovered quantity through scan-bound review; the original numeral remains preserved. The two affected loci retain separate citations. See the [public source registry](../src/data/public_sources.json) for volume XII.

The same page's longitude arithmetic differs by five arcseconds under exact subtraction of the stated correction. The printed source and final edition agree on those numbers. That arithmetic difference is retained as a historical audit result, without attributing an edition error or inferring a rounding procedure.

### Orion direction header: XII p.221

In the 18 February 1592 sequence, the repeated Orion column header says east even though the printed observing sequence has already switched to west before the later Aldebaran table. The catalog retains the angles 3°18′ and 4°25′ and identifies their westward direction from that continuation. The proposed correction concerns the repeated header, not the numbers. See the [published sources and original scan](sources.md).

The same scan confirms the printed Aldebaran distances of 24°46¾′ on 18 February and 33°24′ in the later sequence on 20 February. Their astronomical interpretation requires further analysis; these figures are preserved without a numerical transcription correction.

### Suspected altitude fraction: XII p.269

In the solar observations of 24 August 1593, explicitly collected for the Sun and
Mars, the edition gives the second mural-quadrant altitude as **41°40⅛′**. The
available scan appears to show **41°40⅓′**, but its small denominator has not been
settled confidently. This is a suspected transcription discrepancy requiring a
sharper independent witness. The catalog retains the edition’s one-eighth
fraction with a review flag; no numerical correction has been adopted. These are
solar altitudes, not Mars coordinates. See the [published sources](sources.md).

### Codex-qualified figures: XII p.279

Mars’s stated right ascension, 346°44⅓′, minus the stated ascension difference of
57°49′40″ gives 288°54′40″. The source instead prints Jupiter’s result as
288°54′20″, marked “thus in the codex.” The edition matches that printed value.
The catalog preserves the 20-arcsecond subtraction discrepancy as a historical
arithmetic check; no transcription correction is adopted. The same codex note
also qualifies the alternative Jupiter longitude of 17°21′15″ in Capricorn.
Its historical calculation procedure remains uncomputed. See the
[published editions and scans](sources.md).

### Morning and evening labels: XII p.285

The August 18 heading says morning, while the qualitative Mars–Jupiter diameter
comparison says “this evening.” Both labels agree with the original print.
Their relationship and the relevant day-count convention remain unresolved;
the catalog preserves both source claims without proposing an edition
correction, assigning an absolute observing time or inventing an angular size.

### Suspected declination terminology: XII p.286

The August 21 morning calculation renders **Declin. ♂ Merid.** as “Meridian
declination of Mars.” The print confirms the abbreviation. The following
calculation on p.287 renders the same qualifier “Southern”; another Mars passage
also renders *Decl. Merid.* as “southern declination,” making “South
declination of Mars” a candidate reading here. The terminology remains under
review: the catalog preserves 12°9½′ as an unsigned magnitude and does not
alter the edition or assign a hemisphere from that hypothesis. The following
comparison-star declination is explicitly south and retains that separate label.

### Missing clock denominator: XII p.288

The August 23 clock expression leaves the denominator unresolved in
10h47 2/[?]m. The printed page legibly gives **10h47²⁄₈m**. The proposed reading
preserves the literal two-eighths fraction; the canonical record remains
incomplete with a null numerical time until a correction is explicitly adopted.
See the [published editions and scans](sources.md).

### Repeated folio: Origanus's true-rising and setting table

The last leaf of the table beginning on p.241 is recorded with the printed
folio 256, following folio 257. The same leaf opens chapter IX and is native
source leaf 372. Its source locator retains this repeated folio separately from
the earlier folio 256. The usual folio offset is not applied to this exception.
This is a pagination finding, not a correction to an astronomical quantity.

### Clock pair and stated rule: XII pp.288–289

The August 24 middle clock pair is printed as 10h49½m to 10h40m corrected, a
9½-minute difference. The source later states an 8½-minute clock-fast rule,
which agrees with the first pair and the transit correction. The edition matches
the printed numerals and brace. The catalog retains the one-minute arithmetic
discrepancy without proposing an edition correction or changing recorded clocks.

### Printed motion comparison: XII pp.283–284

The source reports 4¾′ of direct motion from July 22 to July 25. Its printed
corresponding longitudes, 17°45′45″ and 17°51′20″ in Pisces, differ by 5′35″.
The final edition agrees with the original print at all three loci. The catalog
retains the 50″ arithmetic discrepancy without proposing an edition correction
or identifying the author's intended procedure. See the
[published editions and scans](sources.md).

### Displaced Mars altitude: XII p.294

In the October 30 sequence, the final edition puts **26°41′** in the Vulture-west
column and interleaves “altitude of Mars” and “by the steel instrument” with the
declination pair. The native page's side annotation identifies the figure as
Mars's altitude measured with that instrument, aligned with the 7h40m30s row.
The catalog preserves the number as an altitude and keeps the declinations
separate, without assigning them the steel instrument. This is a layout and
association problem; no numeral is changed. See the
[published editions and scans](sources.md).

### Proportional instrument table: X pp.19–20

The sixty argument/correction pairs are imported unchanged from the final
edition. Its stated anchor is 1°50′ at 48°. A direct proportional check makes
arguments 1–50 exact or half an arcsecond below that rule; arguments 51–60 are
10 or 10½ arcseconds below it. Equivalently, the last ten entries are 10″ below
integer truncation of the stated proportion.

This is an arithmetic consistency finding. Its origin remains unassigned
pending comparison of the table and anchor with the higher-resolution witness;
a numerical error in the final edition has not been established. Both the
recorded amounts and the diagnostic results are retained separately. See the
[public edition](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-primus/).

### Repeated calibration header: XII p.445

The October 12 row containing Aldebaran's 16°20′ altitude has a 46°42′ angular
indication in the last column. The English table repeats a mouth-of-Pegasus-west
header there, but the native continuous column remains labeled Vulture west.
The catalog retains the number with the native reference and records the
header discrepancy separately. No numerical correction is made. The final
9h44½m clock and 15°40½′ stellar declination agree with the sharp printed witness.
See the [published editions and scans](sources.md).

### Suspected year of two Jupiter sessions: XII pp.39–40

In the section of 1590 headed for the observations of Jupiter, 44 values stand
under “29 January, evening” and “30 January.” They give Jupiter a declination
of about 7° north and an azimuth of 100° east at an altitude of 1°, with a
clock of 7h 19½m. A modern ephemeris has Jupiter 5.6° south of the equator on
January 29, 1590, rising near 22h, and 7.0° north a year earlier, rising near
19h. Agreement with an ephemeris cannot settle a question about a source. The
scan of p.39 reads as the edition does, under the running head 1590, and the
page itself shows the difficulty. Its session of 24 January puts Jupiter about
33½° from the tail of Leo and 26¾° from the northern Scale. Its session of 30
January puts Jupiter about 21½° from the heart of Leo and 32½° from Spica.
Jupiter does not move so far in six days. This is a suspected problem of the
year section in the print. The catalog follows the printed heading and year.
No date is chosen from the agreement. See the
[published editions and scans](sources.md).

### Suspected readings met in the audit: volumes X to XII

The audit of the log records met nineteen readings that their own page or a
neighboring one puts in doubt. The scan of each page reads as the edition
does, so the doubt lies in the print or in the observation itself. The
catalog keeps each as printed, and no reading is chosen from agreement with
an ephemeris.

| Page | Printed | Doubt |
| --- | --- | --- |
| X p.321 | “Declination of ♂ 13 54 B,” by the armillae, 13 November 1584, after midnight | The reckoning of the place of Mars beneath it takes the same distance from the lower head of Gemini, 35 53, and gives “Declination of ♂ B. 15 54.” The degrees differ by 2. |
| XI p.51 | “Declination of ♄ 8° 21½′,” 26 December 1586. The line beneath repeats it as 8° 21¼′. | The same page gives Saturn’s declination as 7° 32¾′ on 6 December and as 7° 34½′ to 7° 34¾′ on 16 December. Saturn’s declination changes by less than half a degree in ten days. |
| XI p.111 | Longitude of the bright star of the Vulture by the zodiacal armillae, “26° 2′ ♒” and “again 26° 2⅔′ ♒” | The same star stands at 26° 0′ ♑ on p.89 and at 26° 1′ ♑ in the evening table on p.112. The sign differs. |
| XI p.188 | “♂ passed the meridian and had an altitude by the revolving quadrant 51° 43½′,” 13 April 1587 | The entry opens with the declination of Mars, 7° 39½′ north. At Uraniborg that declination belongs to a meridian altitude near 41° 45′, and the entry of 1 April on the same page gives 41° 40⅙′ with a declination of 7° 35′. The degrees differ by 10. |
| XI p.267 | “Latitude 17° 4′ 0″” of the Moon, under 23 May 1588 | The Moon’s latitude stays within about 5°. The unlabeled row beneath adds 0° 5′ to the value, and the sum, 17° 9′ of Virgo, is given as the Moon’s true place. |
| XI p.273 | “Declination of ♃ 21° 23′,” 2 March 1588, at 12h 5m | The line above gives Jupiter a meridian altitude of 53° 20⅓′ on the same day, and the altitudes of the two days before run from 53° 18⅚′ to 53° 20′. At Uraniborg that altitude belongs to a declination near 19¼°. |
| XI p.275 | “Declination of ♂, south 4° 45⅙′” and “4° 45′,” 12 February 1588, evening | The reckoning for the same day beneath, from another codex, takes the observation of 6h 20m with the same distance from the bright star of Aries, 39° 51′, and gives the declination of Mars as 3° 15⅓′ south. |
| XI p.293 | “Declination of ☿ 20° 14½′,” 16 April 1588 | The note beneath the table says: “I think the preceding observation was on the star ☿; a test can be made from the observations of the preceding days and ephemerides.” The log leaves the identification open. The catalog keeps the body that the column names. |
| XI p.326 | “The declination of ♄ was 7° 24′” and “7° 24⅙′,” 28 October 1589, evening | The same page gives Saturn’s declination as 18° 3½′ on 27 March and as 20° 28⅚′ on 14 November. |
| XI p.330 | “Declination of ♂ 13° 33⅙′” and “13° 32½′,” 12 February 1589, morning | The line beneath, from another codex, says that the meridian altitude gives a declination of 12° 27′. |
| XI p.330 | Declination of ♃ “10° 44½′,” “10° 45′,” “10° 42⅚′,” and “10° 42⅓′,” 27 May 1589 | The same page gives 9° 8½′ on 15 March, with Jupiter 38° 2′ from Spica, and 9° 41½′ on 31 March, at 39° 28½′ from Spica. On 27 May the distance from Spica is 38° 43′ to 38° 44′, between the two. |
| XII p.41 | Declination of ♃ “16° 44′ south,” “16° 44′,” and “16° 44½′,” 25 November 1590, morning | The print’s own footnote says “Thus in the codex” and gives 12° 59′ from modern tables. The entry of 14 November on the same page gives 12° 17′ to 12° 19⅓′. The log adds that the observations are not to be trusted far, because of the dawn and the clouds. |
| XII p.125 | “Latitude 28° 3′ south” of the Moon, in the repeated calculation for 22 March 1591 | The Moon’s latitude stays within about 5°. The first calculation on the page gives 0° 28′ south. |
| XII p.127 | “Declination of Saturn, north 45° 30′ with both pinnules” and eight more readings from 45° 27′ to 45° 31′, 17 February 1591 | The print’s own footnote says that both pinnules seem to have been moved, since the declination of Saturn was about 22° 16′. The entries of 9 and 25 February on the same page give about 22° 15′ and 22° 19′. |
| XII p.153 | “Southern declination of Venus, with one pinnule 2° 28¾′,” 27 September 1591, evening | The row above gives Venus an altitude of 1° 45′. The four declinations before it on the page run from 23° 33′ to 23° 30′. |
| XII p.214 | Declination of Jupiter “22° 10′” and, beneath it in the same column, “10° 9½′,” 19 February 1592 | The second row of such a pair gives the reading of the other pinnule. The degrees differ by 12. |
| XII p.271 | “Observed declination of Venus 17° 7½′ north,” in the calculation of the Moon’s place for 8 September 1593 | The entry for Venus on the same morning (p.300) gives its declination as 15° 8′, 15° 7½′, and 15° 6⅚′. The degrees differ by 2. |
| XII p.334 | Declination of ♄ “13° 56⅓′” and, beneath it, “13° 55½′,” 9 October 1594, morning | The entry of 19 October on the same page gives 14° 50½′. Saturn’s declination changes by less than half a degree in ten days. |
| XII p.395 | Declination of the Moon’s limbs “26° 12′” and, beneath it, “12° 39′,” 15 September 1595 | The column is headed for the upper and the lower limb, which differ by the Moon’s diameter. The pairs beside it read 26° 12′ with 25° 37½′ and 26° 12½′ with 25° 39½′. |

### Suspected readings met in the Kassel study: XII pp.443–446

The [comparison with Kassel](mars-kassel.md) met three places in the Mars
entries of 1595 that the same pages or the Kassel book put in doubt. The scan
of each page reads as the edition does, so the doubt lies in the print or in
the observation. The catalog keeps each as printed, and no reading is chosen
from agreement with an ephemeris or with Kassel.

| Page | Printed | Doubt |
| --- | --- | --- |
| XII p.443 | Distances of Mars under “Vice versa, from the eye of ♉,” 16° 32½′, 16° 32⅔′, 16° 32⅔′, and 16° 33′, 11 September 1595, morning | The same page gives the distance of Mars from the eye of Taurus as 9° 43′ to 9° 43½′ on the morning of 10 September, and p.444 gives 9° 1½′ at a later entry. |
| XII p.444 | Distance of Mars under “Vice versa, from Aldebaran,” 16° 29′ at 4h 37⅓m, 12 September 1595, morning | Kassel gives the distance of Mars from the eye of Taurus as 9° 29′ on the evening of 11 September. The two differ by 7°. |
| XII p.446 | Clock “5h 35⅙m” beside a distance of Mars from the bright star of Aries, with the altitude of Mars 44° 44′, 16 October 1595, morning | The row stands between rows of 3h 31⅔m and 3h 37m. The altitudes of Mars beside the distances fall from 45° 15′ at 3h 27¾m to 43° 4′ at 3h 48m. |

### Suspected readings met in the solar studies: XII p.270 and *Progymnasmata* pp.114 and 119

The [solstice study](solstice-altitudes.md), the
[semidiameter study](semidiameters.md), and the
[study of the equation of time](equation-of-time.md) met places that the same
book or the log puts in doubt. The scan of each page reads as the edition does
in these places. The catalog keeps each as printed.

| Page | Printed | Doubt |
| --- | --- | --- |
| XII p.270 | Meridian altitudes of the Sun 10° 57¼′, 10° 57′, and 10° 56¾′ under 4 December 1593 | In 1589, the same year of the leap cycle, the log gives about 10° 57′ on 3 December and 10° 54′ on 4 December (XI p.324). The readings of 1593 fit the day before their heading. |
| *Progymnasmata* p.119 | Horizontal parallax “61 39” for the Moon nearest the Earth at conjunction and opposition, beside a distance of 54 52 | The table of lunar parallaxes on p.121 gives 62′ 30″ at 55 radii and 63′ 39″ at 54. A distance of 54 52/60 radii gives 62′ 40″. |
| *Progymnasmata* p.114 | Three rows of the list of eclipses of the Moon: 1585, March 2, 15h 2m, total; 1594, October 19, 19h 26m; 1598, February 9, 18h 7m | A modern ephemeris has no full Moon within four days of the first and puts the other two about a day from an eclipse. The row of 1585 stands between the rows of 1587 and 1590, and the log describes an eclipse on March 2, 1588. |

One cell of the table on p.119 reads differently in the edition and on the
scan. For Ptolemy’s most remote Moon the edition gives an apparent diameter of
29 8. On the scan the last figure is round and filled with ink, without the
waist of the 8 in the row beneath it, and reads 29 0. The row of differences
gives 26 0, and the row of the nearest Moon gives 55 0. The catalog follows
the edition. No study uses the cell.

### Noon altitudes of the Sun met in the study of the year: XI and XII

The [study of the Sun’s noon altitude](sun-year.md#days-that-stand-apart)
met sixteen days whose readings stand more than 3′ from a modern ephemeris.
One is 4 December 1593, in the table above. The scan of each page reads as
the edition does, in the date of the heading and in the figures. The catalog
keeps each as printed, and no date is chosen from agreement with an
ephemeris. The last column gives what the same page has beside the entry.

| Page | Printed | On the same page |
| --- | --- | --- |
| XI p.134 | 24 March 1587: five altitudes from 38° 52⅚′ to 38° 53½′, declination 4° 46½′ and 4° 46¾′ | 22 March has 38° 30′ to 38° 31′, and 25 March has 39° 38¾′ to 39° 39¼′. The entry stands 22′ from the first and 46′ from the second. |
| XI p.140 | 29 September 1587: five altitudes from 27° 36½′ to 27° 37¹⁄₁₂′ | 1 October has 27° 13½′ to 27° 14¼′, and 2 October has 26° 50⅔′ to 26° 51½′. Each step is 23′. |
| XI p.244 | 13 January 1588: 14° 31′, 14° 31⅙′, 14° 32¾′, and 14° 31′ | 10 January has 13° 52′ to 13° 54′, and 19 January has 16° 2′ to 16° 4½′. |
| XI p.322 | 15 August 1589: 45° 14⅚′ to 45° 15¼′. 16 August 1589: 44° 54⅙′ to 44° 55′ | 2 August has 49° 7½′ and 49° 8′, and 23 August has 42° 3′ to 42° 3⅔′. |
| XI p.323 | 8 September 1589: 35° 34½′, 35° 35′, and 35° 35⅓′, declination 1° 29½′ and 1° 28⅓′ | 5 September has 37° 7⅚′ to 37° 8⅓′, and 6 September has 36° 44⅓′ to 36° 45′. The altitude falls 23′ from the 5th to the 6th and 70′ from the 6th to the entry. |
| XI p.323 | 6 November 1589: 14° 48½′, 14° 48′, and 14° 45½′, declination 19° 16¼′ and 19° 17′ | 28 October has 17° 44¾′ to 17° 46⅓′, and 11 November has 14° 7½′ to 14° 8⅙′. |
| XII p.6 | 19 May 1590: 55° 51½′, 55° 50⅔′, 55° 51⅓′, and 55° 51½′ | 26 May has 56° 38⅓′ to 56° 38⅚′. |
| XII p.11 | 16 August 1590: 44° 17⅙′, 44° 17⅚′, 44° 17′ 35″, and 44° 17′ 25″, declination 10° 12′ and 10° 12½′ | 15 August has 44° 59′, 44° 59⅙′, 45° 0′, and 45° 4′, the last two marked uncertain, with a declination of 10° 54′ and 10° 53⅔′. The two days stand 42′ apart. |
| XII p.116 | 17 July 1591: 54° 20½′ and 54° 21⅓′, declination 20° 15¾′ and 20° 16′ | 12 July has 54° 32¼′ and 54° 32⅙′, with a declination of 20° 27½′ and 20° 27′. The two entries stand 12′ apart over five days. |
| XII p.188 | 29 October 1592: 20° 30½′ and 20° 30⅔′, declination 13° 36⅓′ and 13° 36½′ | 8 November has 14° 45⅚′ and 14° 47′, with a declination of 19° 21⅙′ and 19° 21⅓′. The two entries stand 5° 44′ apart over ten days. |
| XII p.266 | 17 March 1593: 37° 47⅓′ and 37° 46⅙′, declination 2° 42¼′ and 2° 42½′ | 16 March has 36° 23′ and 36° 22¾′, with a declination of 2° 18′ and 2° 18½′. The altitude rises 84′ between the two days and the declination 24′. |
| XII p.269 | 1 October 1593: 26° 17′ and 26° 16⅔′, declination 7° 50′ and 7° 49⅓′ | A note “written in afterwards” says that this declination requires a place of the Sun of about 19° 52′ ♎, “such as it was on the third day of October.” |
| XII p.368 | 20 September 1595: 31° 22¼′ and 31° 22⅔′, declination 2° 42½′ and 2° 43′, “among clouds” | 21 September has a declination of 3° 3½′ and 3° 4′ at 11h 54⅔m. |
| XII p.373 | 29 October 1595: 17° 31⅙′ by the steel instrument and 17° 35′ by the revolving quadrant, declination 16° 30½′ and 16° 31′ | The two instruments stand 3⅚′ apart. 27 October has 18° 11⅔′ and 18° 10⅚′, and 30 October has 17° 18¼′ and 17° 20′, marked doubtful. |

### Places of Venus printed twice: XII pp.153 and 156

The entry for 27 September 1591 on p.153 and the collected table on p.156
give the same places of Venus, and two of them differ between the pages. The
scan of each page reads as the edition does, so the two pages differ in the
print or in the log. The catalog keeps each as printed, and the
[printed predictions study](printed-predictions.md) counts both of each pair.

| Page | Printed | Doubt |
| --- | --- | --- |
| XII p.153 and p.156 | The log’s own longitude of Venus, 0° 31′ 43″ ♐ on p.153 and 3° 31′ 43″ ♐ on p.156 | The two differ by 3° and agree in the minutes and seconds. The latitude beside each is 3° 30′ 53″. |
| XII p.153 and p.156 | Copernican latitude of Venus, 0° 43′ south on p.153 and 2° 43′ south on p.156 | The two differ by 2°. Both pages give the Alphonsine latitude as 2° 17′ south. |

## Riccioli

### The January date in Huygens’s Saturn forecast

Riccioli’s summary gives January 12, 1671. Huygens gives January 12, 1672 for Saturn reaching 20½° Pisces as seen from the Sun. He gives separate July or August windows for the disappearance and return of the handles as seen from Earth. [Riccioli, p. 367](https://www.e-rara.ch/zut/content/pageview/142146) · [Huygens, p. 74](https://www.e-rara.ch/download/pdf/965528.pdf#page=92) · [Dated observations and forecasts](saturn-appearances.md#sightings-after-huygens-published-in-1659)

### The Taurus column in the 1650 clock example

Precept 16 quotes a subtractive equation of 3 min 05 s at Taurus 16° in the almanac for 1736. The 1665 table puts that value at Gemini 16° and gives 6 min 35 s at Taurus 16°. Interpolating the two Taurus entries gives a subtraction of 6 min 39.82 s for 1650. The prose concludes with 5 min 31 s. [Precept 16, p. 4](https://www.e-rara.ch/zut/content/pageview/142165) · [Table 13, p. 8](https://www.e-rara.ch/zut/content/pageview/142205) · [Reconstruction](riccioli-almanacs.md#the-worked-example-for-1650)

### Two solar longitudes for September 24, 1656

The San Petronio gnomon table prints Libra 1°54′57″. Riccioli’s summary prints Libra 1°54′17″ for the same noon, alongside a prediction of 1°55′29″ and an excess of 32″. The first longitude gives that excess. The summary’s own columns give 72″. Both readings occur in the 1665 print. [Gnomon table, p. 28](https://www.e-rara.ch/zut/content/pageview/141805) · [Summary, p. 62](https://www.e-rara.ch/zut/content/pageview/141839) · [Ten-date comparison](san-petronio.md)

### Astronomia Reformata: suspected year of Tycho’s Mercury observations, pp.346–347

The edition prints “In the year 1589 Mercury was observed by Tycho” on 1, 2,
3, 4, 6 and 11 April, and the catalog dates the tables that follow 1589.
Tycho’s own log holds the same readings, among them the declinations 18° 34′,
19° 21½′ and 20° 37′, under April 4, 6 and 11 of 1595
(*Opera Omnia* XII, pp.477–478). The two witnesses differ in the year. The
scan of p.345, where the sentence stands, reads *Anno 1589*, as the edition
does. This is a suspected slip of the year in Riccioli’s print or in the copy
sent to him. Both records stay as printed.
See the [published source directory](sources.md).

### Astronomia Reformata: suspected month in the eclipse example of 1659

The worked example in the precepts, which are paged separately, is headed “Of
the eclipsic new moon of the year 1659, November 14” (p.20). Two of its result
rows print October: *Nouilunium ergo verius Octobr. 14. p. m.* and *Verum
Nouilunium Octobris 14.* The example’s own place of the Sun is 7 signs 22° 11′,
or 22° of Scorpio, which belongs to the middle of November. The scan of p.20
reads *Octobr.* and *Octobris* in the two rows and *Nouemb.* in the heading
and the conclusion, as the edition does. This is a slip of the month in the print. The
catalog records both dates on the two values and November 14 on the rest of
the example. See the [published source directory](sources.md).

### Astronomia Reformata: lunar longitudes in the libration tables, pp.185–188

The tables of Hevelius’s and Gassendi’s libration observations give the Moon’s
longitude in whole degrees. Several lie 10° to 94° from the Moon’s place on
the printed date by a modern ephemeris. On p.185 the row of April 29, 1646,
marked as an opposition, prints 1° of Cancer. The scan of p.185 reads 1 ♋ in
that row, as the edition does. This is a suspected problem of the table in the
print, or of the meaning of its column. No value is changed.
See the [published source directory](sources.md).

### Almagestum Novum: suspected day of the Mars opposition of 1580, p.551

Riccioli reprints Longomontanus’s table of the oppositions of Mars. Its first
row reads 1580, November 28, 1h 30m, Gemini 6° 27½′. Longomontanus’s own table
in the *Astronomia Danica* prints November 18 with the same hour and place,
and the table of Tycho’s oppositions on the same page of the *Almagestum
Novum* prints November 18, 1h 31m, Gemini 6° 28′ 35″. The scan of p.551 reads
*Nou. 28* in the reprinted table and *Nou. 18* in the other, as the edition
does. This is a slip of the day in Riccioli’s reprint. The catalog keeps 28
as printed. See the [published source directory](sources.md).

## Longomontanus

### Astronomia Danica: readings corrected in the edition after ingestion

The edition has changed the numerals of fourteen readings since the catalog
was made, and has reworded one sentence so that it prints a count of signs.
Every reading of the book was compared with the current edition at its own
place. The working catalog holds the edition’s reading of each and keeps the
earlier one in its review record.

| Locus | Reading at ingestion | Reading in the edition now |
| --- | --- | --- |
| p.280, table of the parallaxes of the Sun and Moon, row 44, columns 58 to 60 | 43 12, 42 23, 41 41 | 43 8, 42 24, 41 43 |
| p.280, row 45, columns 58 and 59 | 42 28, 41 44 | 42 23, 41 41 |
| p.280, row 48, columns 58 to 60 | 40 9, 39 24, 38 44 | 40 11, 39 29, 38 50 |
| p.280, row 49, columns 59 and 60 | 38 38, 37 58 | 38 44, 38 5 |
| p.331, the sum “aggregated from the mean motion” | 6° 24¼′ | 6° 24⅓′ |
| p.331, place of the fixed star from the mean equinox | 9°9′25″ | 5s 9° 9′ 25″ |
| p.352, true place of the Sun from the mean equinox | 24°38½′ | 9 sig. 24°38⅙′ |
| p.412, correction of the anomaly drawn from the Prutenic Tables | 3 degrees | ¾ of one degree |
| p.448, latitude of Mercury | 2°4¾′ | 2° 4⅔′ north |

None of these changes has been traced to a note of the edition. See the
[published source directory](sources.md).

### Astronomia Danica: the edition rebuilt on November 27, 2026

Every fraction of the edition was checked before it was rebuilt, its tables
were repaired, and its editor’s corrections now stand beside the printed
figure, as in “2 signs 69° [recte: 29°] 30′ 39″.” Every reading of the book
was compared with the rebuilt edition at its own place, and release 1.4.1
gives 211 readings the expression that their line now prints. In 125 the
edition has changed the numerals, most often a fraction, as in the
longitude of Mars at the opposition of 1585, ♌ 21 35½ before and ♌ 21 35⅙
now. In 86 the line carries an editor’s correction. For 82 the value follows
the corrected figure, the expression keeps the printed figure with its mark,
and the review record keeps the value of the printed figure. Four cells take
the mark and keep no value. A correction that the editor queries is not
applied.

The catalog did not hold 20 readings that the rebuilt edition prints. Release
1.4.1 adds them. Five are an observation of Saturn at Uraniborg on March 17,
1591 (p.380): its distances from Aldebaran and Pollux, its declination, and
the longitude and latitude found from them. Nine are worked times and arcs of
an eclipse (p.311). The others are single values on pp.175, 188, 228,
297, and 309, and on p.40 of the appended tract on comets.

The edition was rebuilt again on November 29, 2026, after its queried
corrections and the places that release 1.4.1 left open were read on the
scan. Release 1.4.2 gives 19 readings the line as it now stands. 11 change
their value, 7 gain one, and one keeps its value. Nine follow a correction
that the edition no longer queries, as in “353 69 [recte: 353 59]” (p.72).
On p.263 the page prints three cells with slipped spacing. They are now 2 42
21, 2 37 51, and 2 33 18, where the catalog held 24 2 21, 23 7 51, and 23 3
18. The interval that p.180 prints as *178 hor. 10 min. ⅖* is now “178 hours
10 minutes ⅖ [recte: 178 days 10⅖ hours]”, with its value unchanged. Four
records of a figure that the edition no longer gives beside its reading left
the catalog, and 15 corrections stay queried.

Three places are open.

- Row III of the table of oppositions (p.342, January 30, 1585) gives the
  observed longitude as ♌ 21 35⅙, the computed one as ♌ 21 37, and their
  difference as “0⅚ +”. The two longitudes differ by 1⅚. The scan prints all
  three cells as the edition has them, and every other row of the table
  subtracts correctly. The page does not show which cell is wrong, and the
  catalog keeps all three as printed.
- On p.297 the attenuation of the shadow’s diameter is given as “about 8⅚
  gr. of the Earth’s semidiameter”. The scan reads *8⅚ gr. semid. terræ*.
  The unit is not established, and the reading keeps no value.
- On p.254 the Sun’s place “3° ⅗ of Pisces” is held as two records, 3° and
  ⅗.

On p.185 the scan prints *H. 4⅔*, as the edition translates it. The Latin
that the edition quoted, “H. 4¼”, was wrong and is corrected.

### Astronomia Danica: an interval stated twice, p.179

The edition gives a corrected interval as “45 days, 3 hours, 42 minutes” and
notes there that it reads the page as *d. 45 hor. 3*. Its next sentence
repeats the interval as “45 days 3 minutes 42 [seconds]” and gives the Sun’s
mean motion in it as 44° 30′ 22″. That motion fits 45 days 3 hours 42 minutes.
The scan settles it. At the head of printed p.180 the first statement reads
*d. 45 hor. 3 minut. 42* and the second *d. 45 hor. 3 min. 42*. The second
statement of the edition had lost the hours. This was an error of the edition,
not of the print. The edition rebuilt on November 27, 2026 restores them, and
release 1.4.1 holds the second statement as 45 days 3 hours 42 minutes. The
first kept the edition’s wording, with its note, and no value. The edition
rebuilt on November 29 gives it in full as well, and release 1.4.2 holds
both statements.

### Astronomia Danica: suspected unit of a lunar motion, p.317

On printed p.317 a difference of 9 hours 43 minutes is turned into the Moon’s
motion from the Sun at “14 degrees 14 minutes” a day, and the text gives “5
degrees 46 seconds.” The stated rate gives 5° 46′ in that time. The scan
reads *5 gr. 46 sec.*, as the edition does. This is a slip of the unit in the
print. The catalog keeps 5 degrees 46 seconds as printed.

### Astronomia Danica: the precession column of the fourteen oppositions of Mars, p.342

On printed p.342 the table of fourteen oppositions of Mars has a column headed
*Præc. æq.* Beneath the heading stands the unit line *o I II*, for degrees,
minutes, and seconds, level with the unit lines of the columns beside it. The
edition read that line as the value of row I, “0 · 1 11”, and set each
printed value one row lower. The value of row XIV was absent from it. The scan
shows one value in each of the fourteen rows. The edition was corrected on
December 24, 2026.

| Row | Year | Printed | Edition before the correction |
| --- | --- | --- | --- |
| I | 1580 | 27 57 50 | 0 · 1 11 |
| II | 1582 | 27 59 10 | 27 57 50 |
| III | 1585 | 28 1 5 | 27 59 10 |
| IV | 1587 | 28 3 0 | 28 1 5 |
| V | 1589 | 28 5 0 | 28 3 0 |
| VI | 1591 | 28 6 45 | 28 5 0 |
| VII | 1593 | 28 8 40 | 28 6 45 |
| VIII | 1595 | 28 10 25 | 28 8 40 |
| IX | 1597 | 28 12 20 | 28 10 25 |
| X | 1600 | 28 14 5 | 28 12 20 |
| XI | 1602 | 28 15 55 | 28 14 5 |
| XII | 1604 | 28 17 50 | 28 15 55 |
| XIII | 1608 | 28 21 45 | 28 17 50 |
| XIV | 1610 | 28 23 50 | 28 21 45 |

The largest step of the printed column, 3′ 55″, falls between the rows of
1604 and 1608, the longest interval between two oppositions of the table.
This was an error of the edition, not of the print. Releases through 1.4.12
hold the column as the edition had it, and release 1.4.13 holds the printed
values. The [theory of Mars](longomontanus-mars.md) and the pages that take
the direction of the apsides from this table were computed again with them.
In the rows after the first the direction moves by 1′ 20″ to 3′ 55″. With the printed column
the [coded first inequality](mars-apparent-motion.md#checks-against-printed-values)
comes within 0.6′ of Longomontanus’s computed longitude on thirteen rows and
1.9′ below it for 1580. With the earlier column it stood 0.6′ to 4.1′ below
on every row.
[Printed p.342](https://archive.org/details/astronomiadanica00long/page/n357/mode/1up)

## Snellius

### Observationes Hassiacae: day of a lunar eclipse in a table, p.21

The prose on p.21 places the opposition “on April 21, when 12h 59m after noon
were complete.” The table under it gives the middle of the eclipse as *Die 12*
of April at 12h 59m. The two digits of the day are exchanged between the
prose and the table. The scan reads *die 21. Aprilis* in the prose, at the
foot of p.20, and *Die 12* in the table, as the edition does. The catalog
keeps each as printed and corrects neither. See the
[published source directory](sources.md).
