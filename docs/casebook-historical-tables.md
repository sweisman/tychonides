# Notation, tables, and diagrams in the historical books

[Historical record casebook](observation-methods.md) · [Review reference](review-reference.md)

## Parallel accounts of the same reading

Greenwich gives left and right micrometer settings for γ Draconis. Main
gives a single value on each of 78 corresponding dates and then a mean for
each group of dates. Match the date, star and printed hour first. Retain
both settings, the published value and the published group mean. The
[June 16 discrepancy](observatories-1859.md#how-does-mains-table-relate-to-the-greenwich-settings)
illustrates why numerical agreement cannot identify the source rows.

An author may also identify an earlier publication directly. Riccioli,
*Almagestum Novum* I.2, pp. 11–12 and 14, gives comet tables attributed
to Brahe. Preserve the printed attribution and cited page. Count a second
publication separately when comparing editions. Establish independence
before combining data from the two accounts in a trajectory fit.

Hevelius gives the Danzig solar eclipse of August 21, 1645 in
[*Selenographia*, pp. 107–108](https://data.onb.ac.at/ABO/%2BZ197066105)
and [*Machina Coelestis* II, pp. 7–8](https://www.digitale-sammlungen.de/en/view/bsb10861030).
Align the 20 increasing and 17 decreasing entries by their printed order.
All 37 sundial readings agree. The later table adds corrected times for
two entries during increasing obscuration. At 2h 26m during decreasing
obscuration, the earlier book gives 38°44′ and the later book 38°46′.
Both give the corrected time as 2h 26m 40s. Preserve the two altitudes
as variants of the same record. Neither the matching time nor the later
publication date establishes which reading to prefer.

## Ordinal degrees with explicit source support

A coordinate described as minutes within a numbered degree can use ordinal rather than completed-degree notation. Preserve the printed ordinal as an `ordinal_degree` component. Conversion requires a reviewed, literal supporting coordinate in the same edition; it must agree in minutes and zodiac sign and explicitly supply one fewer completed degrees. This is a source-bound interpretation, not a general rule for every ordinal expression.

For example, the account of the 1457 Melk eclipse by Peuerbach and Regiomontanus, as Snellius reprints it (*Observationes Hassiacae*, folio 12 recto–verso), gives the computed Sun at 48′ of the 20th degree of Virgo and later states 19°48′ of Virgo. The normalized record retains ordinal 20, 19°48′ within Virgo and 169°48′ from zodiac zero. These are two publication occurrences of the same supplied position, not independent observations.

## Quantities printed across adjacent table cells

When a single time or coordinate spans adjacent physical columns, retain the complete literal span and an explicit ordered `source_columns` list. The compiler checks that the columns are consecutive and that their combined source text exactly matches the expression. Component units come from reviewed table headings. Separate hour and minute columns can therefore form one time without converting the table to prose or treating the components as independent readings. The column list survives the public projection alongside the original components.

## Angular thirds and fourths

Sexagesimal angular places continue below the arcsecond: a third (`‴`) is 1/60 arcsecond and a fourth (`⁗`) is 1/3600 arcsecond. Preserve these as `arcsexagesimal_third` and `arcsexagesimal_fourth` components with exact rational values. A fraction following the final printed unit remains an explicit addend to that component, rather than being dropped or promoted to a new place. These angular places are distinct from sexagesimal fractions of a day.

The printed daily motion in Brahe’s *Progymnasmata*, p. 13, is `0° 59′ 8″ 19‴ 43⁗ ⅔`: the last component is 43⅔ fourths. Its normalized unit is arcseconds per source day. This conversion preserves the printed calculation; it does not establish observational accuracy at the smallest written place.

## Instrument counts and native feet

Instrument dimensions in feet remain source scalars qualified by `instrument_dimension_feet`; no modern length conversion is implied. `instrument_count` identifies a whole-number count of instruments, distinct from component counts and independent observing sessions. Preserve bounds and alternatives in their source context. Stated fractional-minute precision is a historical capability claim, not a standard deviation.

## Reviewed integer digit grouping

A native chord or sine can be printed with irregular spaces between digit groups: `18 22 58 68` denotes the integer 18225868 when the calculation explicitly establishes an integer radius scale. Preserve the literal and declare `source_number_grouping=spaced_integer_digits`; this is never inferred for angular or sexagesimal quantities. `comma_thousands` accepts complete three-digit groups only. These declarations reject mixed fractions, unit marks and partial matches. The reference radius and the source role remain separate metadata.

Whole native lengths can use the same declared comma grouping with a single
`source_part` component. Retain the source's scale and dimensional meaning in
bounded context: a native pace, a construction length and a squared length are
different quantities. Squared terms remain arithmetic scalars, and native paces
or German miles acquire no SI conversion. An uncertain ratio operand such as
`⟦33/53⟧` preserves alternatives, empty components and no scalar; it is not the
rational fraction 33/53. Keep such operands separate from following complete
values and from any attempted reconstruction of the historical calculation.

The Progymnasmata apogee example prints `1068·57 [106857]` for a model distance. The explicit equivalent permits `source_number_grouping=middot_integer_digits`, preserving the native expression and its eccentric-radius scale. This declared integer grouping rejects decimals and fractions. It does not apply to the following perigee example's `52 semidiameters 25′ [52·25]`, whose second component denotes sixtieths of an Earth radius. A middle dot alone does not establish either interpretation.

## Counterfactual distances and native units

Printed corrigenda are separate publication occurrences. Preserve the target
folio, side, line and sub-entry as stated, with the correction unapplied until
a source-supported target link is established. A corrected component need not
supply a complete coordinate. Keep unresolved numerals and field meanings
explicit; a known word numeral does not establish its physical unit. Page
references are not measured quantities, and an index entry is not a new
observation. A section separator can occur within a leaf, so page alignment
must follow the documentary evidence rather than counting separators.

For a correction group, its exported subject summarizes the subjects of its
quantities when they agree; mixed or purely verbal corrections retain no single
group subject. The original review remains available in processing evidence.
Correct extraction classifications through fingerprinted, source-bound decisions,
preserving the literal, components, numerical interpretation and identity.
An unidentified calculation must not acquire a celestial body from nearby prose
or from the expected value of its correction.

Preserve native paces separately from miles. A source that gives a distance in
miles without identifying their convention retains unspecified miles; geography
or agreement with another number cannot establish German or ordinary miles.
Likewise, an exact count of paces establishes no modern physical length.

An explicit three-place slash sequence can be reviewed as postfixed minutes,
seconds and thirds: `19 /6 // 1 ///` then denotes 19′6″1‴. This is an opt-in
interpretation, not a general rule for slashes. Preserve the qualification when
an edition presents it as a construal of irregular spacing. Ordinary fractions
and incomplete slash sequences do not acquire this interpretation.

The technical term “face” can denote a zodiac decan. Preserve the named sign and
ten-degree sector without inventing a point longitude. The first face of Taurus
therefore retains both its within-sign range and its range from zodiac zero;
neither is a statistical uncertainty interval. Literal ordinal wording and
source-bound sign evidence are required. Unsupported scalar conversion does not
mean that the sector itself is uninterpreted.

Historical distance arguments can tabulate what a star's apparent separation
would be at an assumed lunar, solar or Saturnian distance. Read the surrounding
argument before assigning roles: a column headed as an observed distance can
still contain counterfactual calculations. Keep the distance assumptions, upper
and lower transit cases, repeated adopted coordinates and calculated differences
distinct from raw readings. An unchanged instrument setting or a claimed
detectability threshold does not supply a measured zero parallax or a statistical
uncertainty. Preserve source disagreements and explicit editorial alternatives
without correcting one from another.

Native geometric lengths retain the declared radius scale even when a queried
numeral remains unresolved. Degree and minute marks can instead denote linear
parts and sixtieths when the source explicitly defines a length unit; that
definition requires local evidence. Reported year and month counts, including
lunar months, remain native durations without an assumed conversion to seconds.

For lunar-parallax worked examples, preserve upper and lower limbs, horns and
the center as distinct subjects where stated. A limb reading, a center derived
from it, a refraction term and a corrected center are separate quantities. Keep
the recorded clock and date linked to the example without inventing an absolute
epoch. A source comparison with Copernicus can retain a difference in parallax
or angular diameter together with which result is larger; the difference is not
another measurement. Approximate, lower-bound and upper-bound wording survives
the exact conversion of its printed magnitude. A latitude's stated hemisphere
does not establish a declination's hemisphere.

## Overlapping lunar tables and worked eclipse examples

Overlapping table panels retain separate source occurrences at their shared arguments. In the Progymnasmata lunar refraction table, the two entries at altitude 15° give 8′9″ and 8′0″. The queried second-panel entry at 30° remains unresolved even though the following panel supplies a complete value at that argument. Neither continuity nor agreement with another panel supplies missing digits.

The lunar hourly-motion table (printed p.128) records angular rates in arcminutes and arcseconds per source hour. Its paired left and right anomaly arguments and upper and lower panel labels remain distinct. The printed 54′36″ entry and irregular right-margin labels are preserved without smoothing. In the synodic table (printed p.129), adjacent sign and DMS cells form one angular field; the field labeled lunar latitude is a latitude argument. Common/leap-year day counts and synodic durations are supporting calendar and model quantities, not observing epochs. The December argument's 74-second component remains unresolved rather than being carried or replaced.

The apogee and perigee accounts distinguish source-reported parallax inferred from observations from the parallaxes obtained through the tables. Preserve both, their clock qualifications and their different values. Likewise, keep a refraction example's claimed difference even when subtraction of its listed coordinates would give a different final second. Such source calculations do not establish independent raw measurements, modern parallax detections or statistical uncertainty estimates. Later eclipse worked examples are predictions unless the source separately records an observation.

The eclipse examples express obscuration in native digits: `10 digits 55′ 6″` and `9.34′ 52″` have sexagesimal subdivisions. Their exact values remain in `source_eclipse_digit`, with an explicit `source_extent_unit=digit`; the latter expression is not a decimal. A twelve-digit diameter stated as an input remains an input. Angular semidiameters, digit extents, angular motion over an interval and hourly angular rates retain separate meanings.

Clock shorthand also needs its own interpretation. The lunar example's `6 hours 55″` does not establish a missing minute component; preserve the expression without a scalar rather than completing it from the preceding arithmetic. The printed four-day half-month and fourteen-day emendation remain linked alternatives. In the solar example, preserve the recorded Moon label and Scorpio signs beside the proposed Sun and Capricorn corrections. These corrections do not create new observations. Source disagreements in phase times, total durations and diagram radii remain visible alongside any explicitly attributed editorial alternatives.

## Venus as an intermediary for stellar calibration

The Progymnasmata's first three selected determinations pair daytime Sun–Venus measurements with nighttime Venus–star measurements. Each determination includes observing clocks, separations and coordinates, followed by calculated differences of right ascension, parallax/refraction terms and motion between the observing times. Preserve those roles and their shared session dependencies. An equatorial difference is distinct from the measured great-circle separation.

For the February 1582 sequence, the source prints a daily equatorial motion of `0° 0′ 57″`, although its later increment implies minutes. Retain 57 arcseconds per source day alongside the stated increment and discrepancy. Likewise retain both reported altitudes, 27½° and 27⅓°, and leave the separately queried declination fraction unresolved. These are source qualifications, not new findings of translation error.

The final stellar ascensions refer to the completed year 1585. Preserve that native reference epoch and the stated year/month transfer counts without supplying a modern timestamp. More than a hundred observations are mentioned, while fifteen determinations are selected for publication; those counts do not create catalog observing groups. In the preceding clock discussion, Mercury/quicksilver and Saturn/lead denote terrestrial materials and analogies, rather than planetary observations.

The following paired morning/evening collations deliberately omit individual parallax and refraction corrections, on the author's assumption that suitably matched conditions allow the effects to correct one another. Preserve that scenario and the final adopted ascension without treating the corrections as zero. The printed differences and half-differences are parts of this historical comparison, not confidence intervals. Armillary observations of equatorial differences remain `right_ascension_difference` readings; sextant sky separations remain `angular_separation` readings.

Preserve unusual source labels as well as figures. In the second collation the source calls one input right ascension that of Venus, despite its position after the solar longitude; it also explicitly names the Sun in the 53½′ daily equatorial rate. Neither target is reassigned from the subsequent arithmetic. Unpunctuated `AM` and `PM` retain their source spelling and before/after-noon meanings without establishing a clock origin or absolute epoch.

The later Venus collations preserve disagreements between headings, observing
paragraphs and retrospective tables as separate date claims. An observing date
and a stellar reduction's target year serve different roles. Likewise, a printed
degree rate with a minute correction retains both unit interpretations, and a
queried Virgo/Scorpio sign retains both candidates without an absolute longitude.
The fifteen-entry recap reports earlier determinations; its rounded values and
dates remain distinct publication occurrences and do not create new observing
sessions. An equivalent clock notation, such as 8 h 40 m and 8⅔ h, also refers to
one source time rather than two observations.

The following four-, six- and eight-star circuits reuse observed distances and
declinations in historical reductions. A table entry, a triangle input and a
summary angle remain distinct source occurrences even when they describe the
same star pair. Preserve discrepancies between them. A near-complete equatorial
sum, and the author's claim that it establishes instrument reliability, do not
independently establish accuracy or an uncertainty interval.

Keep the six-star table's unresolved distance fraction and the explicitly
unsettled triangle angles without adopted scalars. The closing declination's
printed `28 2/1` and its separate `28½` correction retain their respective
components; neither agreement with the opening row nor the closure calculation
licenses a replacement. Adjacent degree/minute columns retain their physical
column bindings. The subsequent nine-row coordinate table includes the heel of
Gemini from the six-star circuit and is complete as printed; its completed-year
1585 label is a reduction target rather than an observing epoch.

In the ensuing equatorial-to-ecliptic reductions, retain the printed sides,
angles and coordinates without replacing a result by a newly computed
complement. If the prose explicitly adopts one stated angle as the longitude,
that numerical occurrence can carry the coordinate interpretation with its
geometrical meaning retained in context; it is not a second measurement.
Approximate results keep their qualifications, and a bracketed hemisphere
remains distinct from an explicitly recorded hemisphere.

Pollux illustrates why prose, table and correction witnesses remain separate:
the prose gives latitude 6°58′ north, the summary prints 6°58′ south, and the
book's errata give 6°38′ north. The later marginal hand copies that erratum.
These are source occurrences and unapplied corrections, rather than four
observations or permission to replace the printed table. Spica's longitude also
retains its prose fraction and the table's bare minutes as separate readings.

The Spica–Draco investigation reports stellar separations measured repeatedly,
including angles greater than a quadrant. Keep those reports separate from
their restatement as triangle inputs and from the resulting coordinates. An
unnamed instrument's claimed range does not identify it with the astronomical
sextant explicitly named for another pair. The clear-air and near-meridian
qualification belongs to the stated Spica–Draco observations; it does not
establish zero refraction throughout the calculation series.

Draco's first tabulated longitude omits its zodiac sign. Later Virgo-labeled
results do not supply that missing origin automatically. Similarly, “around the
beginning of 1586” dates Spica's altitude report at year-level precision; it
does not date the independent pole calibration or establish a civil midnight.
The author's comparisons in seconds and claim of sub-minute precision remain
historical statements, rather than modern statistical error estimates.

The *Progymnasmata* comparison on pp. 220–223 quotes Copernicus and Werner,
recalculates their reported declinations and longitudes, and compares these
with Brahe's retrospective positions for 1515. Keep the reported observer,
publication author, independent pole calibration and calculation epoch
distinct. Brahe's criticism of Werner is an attributed historical judgment.
Unmarked middle-column latitudes remain unsigned, and the final Southern Pan
latitude's unexpanded S does not acquire a hemisphere from another column.

In the twelve stellar examples on pp. 227–230, two flanking reference stars
provide two separations from the principal star. The row label identifies a
reference, while the adjacent computed ascension belongs to the principal
star. Read those relationships from the block's method, not from row alignment
alone. Declination bands change from north to south and back; explicit letters
within a cell override the band. Preserve the source's adopted ascension even
when it differs from the exact mean of the two computed values. The prose,
example tables and twenty-one-star recap are distinct publication occurrences,
not independent observing sessions.

Scope direction conventions to their evidence. The recap on p. 232 explicitly
uses S for northern latitude and M for southern latitude. This does not resolve
the unexpanded S in the earlier Werner comparison. Keep the recap's printed
Virgo sign for the Northern Pan beside its unapplied Scorpio correction, and
the Gemini-foot example's printed two-degree longitude beside its separate
three-degree correction. Later-hand entries copying the book's errata retain
that relationship and any uncertainty about the underlying print; numerical
agreement does not make them independent witnesses.

Native sexagesimal lengths retain only the components printed. A length ending at a fractional part-minute is normalized exactly without adding a recorded part-second; `least_component_unit` identifies its last written place. Missing places contribute zero to arithmetic only, without adding source components or implying finer precision. A difference stated only in native seconds retains that single component; it is not an angular arcsecond.

Degree and minute marks can also express sexagesimal lengths. In the *Progymnasmata*, printed p.632, the gnomon calculation writes a shadow as 76°43′ on a scale with the gnomon equal to 60 parts. Preserve it as 76 length parts and 43 first sexagesimal places, using `source_sexagesimal_length`; it is not a sky angle. Keep the separately stated shadow/gnomon ratio and fractional excess even when they disagree. The source's scale and attribution determine the quantity, rather than the shape of its unit marks alone.

Higher angular sexagesimal places extend through `arcsexagesimal_tenth`, which is 1/60⁸ of an arcsecond. These are written computational digits, not claims of observational precision. When column heads are absent and their units are undetermined, retain the ordered numerical components without assigning those places or producing a scalar. An incomplete printed page numeral likewise remains unset: retain the source PDF page and distinguish the literal print from a later handwritten page label.

A printed degree component beyond the 30° endpoint within an explicitly counted or named zodiac sign is retained with `normalization_issue=degree_outside_sign` and no adopted scalar. This includes a degree component of 30 with positive lower components. The known components remain available. An exact 30° endpoint remains valid: 30° Aries retains its within-sign magnitude and separate 30° zodiac-zero longitude, and 30° Pisces retains a full longitude of 360°. Queried editorial readings are preserved separately.

House tables can supply astronomical coordinate calculations without supplying
observations. Preserve their latitude, obliquity, house designation and column
sign conventions. Their time-from-noon lookup arguments and interpolation
durations are separate calculation quantities, without invented observing
epochs. A sign-only cell records a column transition; it does not supply a
written zero-degree magnitude. A queried interpolation duration retains its
literal expression and time unit without an adopted scalar.

In worked house calculations, distinguish the observing site's latitude from
the constructed polar elevations of individual house circles and from the
integer latitudes used to enter a table. A value called a latitude in that
lookup is not necessarily another site's latitude. Keep right and oblique
ascensions, ecliptic coordinates, angular interpolation increments and time
arguments separate. Native sine integers retain the stated whole-sine scale;
they are not angular readings or unit-radius trigonometric values.

A diagram label and its translated expansion represent one printed numerical
occurrence. Capture one value and retain the parallel notation as context.
Separate figures depicting different methods remain separate calculation
occurrences, with no implication of independent observations. Preserve
unattached glyphs and doubtful label associations explicitly. A crowded run of
four numerals does not establish either two coordinate pairs or four
sexagesimal places; leave its grouping unresolved. A parallel calculation must
not supply missing diagram components or settle a questioned digit.

A written fractional hour such as “hour 1 with a sixth part” can use the shared
word-number and component-addend rules. Preserve that literal alongside its
exact conversion and any separately printed equivalent clock expression.
Agreement between the two forms does not create another observation. When a
unit abbreviation conflicts with the surrounding explanation, preserve the
literal and an unresolved interpretation; the expected arithmetic result does
not establish the missing unit or authorize a correction.

An attached editorial footnote number is not a numerical component. Bind the
coordinate or interval literal separately from its note marker, retain the
attachment, and capture the note's relevant numerical claims separately.
Neither the marker nor a proposed correction may silently enter the recorded
value's arithmetic.

The *Progymnasmata* lunar table headed *In Horis et Minutis*, printed p.14,
uses the same left-panel figures twice: H/G-M-S for hour arguments and
Mi/M-S-T for minute arguments. The catalog's primary left-panel view follows
the hour band; its contexts retain the alternate argument unit and component
mapping, including angular thirds. These uses do not create additional
measurements. The right panel is a minute continuation with M/S values,
as its native heading establishes. Blank or faint places remain unfilled.

In the lunar prosthaphaeresis tables, retain the column operations separately
from the tabulated magnitudes. Bare-integer elongation and eccentric columns
whose headings establish neither a physical unit nor a scale remain native
table scalars; numerical resemblance to a model parameter does not supply a
unit. Preserve an entry written `00` as such, even when its exact native value
is zero. Interstitial differences belong to the interval between adjacent
arguments; their placement against the lower row does not make them point
measurements. A queried component remains unresolved, and apparent arithmetic
inconsistencies do not authorize replacement from adjacent rows.

A proposed correction to a native lunar table scalar remains linked to its
printed original and explicitly unapplied. A queried proposal such as `97938?`
retains no adopted scalar. A printed angular expression containing 81 seconds
likewise remains unresolved; the catalog does not silently carry it into
minutes or substitute a suggested 18 seconds.

A historical calculation time written in days, hours and minutes can retain
that native day count with the role `calculation_epoch` and explicit
non-observing qualifications. Its exact conversion to seconds does not identify
a calendar date, day origin or absolute epoch. Keep the observing date and clock
as separate source claims, including conflicting clocks in repeated accounts.
The lunar example of 1587 August 18 prints both 17h25 and 7h25 after midday;
neither account silently supplies a corrected timestamp for the other.

Keep a lunar position in its own orbit distinct from its subsequent ecliptic
reduction. A written sign name can establish a narrowly bound coordinate frame
without a zodiac glyph. A letter-shaped numeral such as `398S` remains
unresolved; retain its proposed replacement separately and unapplied. A
replacement seconds component is not a complete corrected longitude when the
original full expression remains unresolved.

An edition can complete a digit within a numerical token, as in `5[4]′ 23″`.
Declare that literal completion explicitly: it supplies 54 in the stated
component while preserving the brackets in the original expression. This rule
does not accept queried digits, replacement numbers or partial matches inside
larger tokens. Compilation and export independently check the resulting
components and their units. Proportional minutes remain coefficients on their
stated sexagesimal scale, including the endpoint 60′ 0″; they are distinct from
angular and clock minutes.

A latitude table may reuse one unsigned entry under different north/south
banners and forward/reverse arguments. Retain the printed banners and their
editorial interpretation separately; selecting a signed coordinate requires
selecting the applicable branch. In the *Progymnasmata* table, the expansions
of A/D as adding/subtracting and of bare banner numbers as sign arguments are
editorial qualifications. Preserve a correction interrupting a numerical cell
through ordered source fragments, keeping the original components and the
linked, unapplied replacement distinct.

Keep native sine integers separate from decimal display glosses in an edition.
The lunar triangle example prints a whole-sine radius of 1,000,000 alongside
integers that its editorial note relates to a different scale. Preserve both
the printed radius and the integers without inserting a zero or silently
rescaling them. A printed argument error can still have an exact numerical
representation; an out-of-range lower sexagesimal component, such as 0′ 85″,
remains a literal unresolved expression rather than an adopted correction.

The first written angular component can exceed 60 in its stated unit: 66′ 6″
is exactly 3966 arcseconds, with the original components retained. Lower written
sexagesimal places remain bounded, so 0′ 85″ is not silently carried. Likewise,
an Earth-radius distance can contain sexagesimal minutes: the author explicitly
defines these as sixtieths of a semidiameter in the discussion of solar distances
on printed p.97. Preserve the component precision and the named reference body;
this does not supply a distance in kilometers.

The same leading-component rule applies to native length counts. An isolated
`120 minutes` of an Earth semidiameter denotes two Earth semidiameters, retaining
the written component 120. Longomontanus uses this count for Earth's diameter
in the comet-size calculation (*Astronomia Danica*, appendix p.37). A lower
component in a multi-part expression must still be below 60; an explicit zero
whole component does not authorize carrying an overflowing following place.

Computed charts preserve each printed coordinate label once. A coordinate
shared by braced bodies retains the joint label; an English expansion is not
another reading. Distinct positions printed for the same body remain distinct.
In Longomontanus's appendix charts, p.41, the edition's chart descriptions
read the Sun's and Moon's printed `9.47` labels as 9°47′. Those labels therefore use reviewed
degree/minute components; a dot alone supplies no general decimal or
sexagesimal rule. Chart epochs, conjectured appearance times and recorded
observing clocks remain separate, even where their dates coincide.

Where a model-comparison table omits component-unit marks, retain the ordered
numbers and their stated quantity without selecting a numerical angle from
physical expectations. A queried distance likewise retains its expression and
native unit without an adopted scalar. These interpretation limits differ from
uncertainty in the transcribed digits and from the accuracy of the historical
model.

Historical mile conventions remain distinct. In the *Progymnasmata*, p. 95 uses German miles for atmospheric path lengths; pp. 97–98 state ordinary miles and a scale of 860 per Earth semidiameter. Preserve `source_german_mile` and `source_ordinary_mile` without assuming a kilometer equivalent. Exact rational conversion preserves the number under that interpretation; source qualifications such as “scarcely,” “about” and “nearly” remain attached context. A model table's Earth-radius column and its eccentric-radius column are separate assertions, even when a stated proportion relates them. Retain each printed value without forcing numerical agreement.

Calculated solar-ingress dates retain the printed year, month and day separately from the time quantity. A model-prediction date may take its attribution from an explicitly linked row context within the same source and review, provided the date components agree and the attribution is unique. `solar_ingress_on_named_day` identifies the predicted event; it does not establish an observing date, clock origin, calendar conversion or absolute epoch. Preserve each model's printed timing difference and comparison sense even when the table is internally inconsistent.

An attributed historical angular parameter can retain `unclassified_angle` with the role `historical_input` when its coordinate meaning remains unresolved. Its exact magnitude is not a signed coordinate, and it is explicitly flagged as no additional raw reading. Do not promote such a parameter to an observed position merely to satisfy an export type.

`source_component_omitted` marks a printed partial expression whose missing whole component has not been supplied from another passage. Any scalar describes only the written components, not a complete coordinate; analyses requiring the full coordinate must exclude it until an explicit interpretation is established.

## Parts and first sexagesimal places

Some printed notation uses `P. 2. 1. 10` for two whole parts and ten first sexagesimal places. A source-bound review may declare `source_unit_notation=parts_1_minutes`. The complete expression is checked against its components, including an optional counted-sign prefix. The literal `1.` remains in the original expression; it is a unit marker in this declared format, not an extra measured numeral. Native lengths and angular values remain distinct, and counted signs do not establish a coordinate origin.

## Source-specific points in stellar latitudes

Origanus's stellar-table introduction explicitly makes a point in Tycho's
latitude column worth 30 arcseconds. The shared normalizer applies this only
under `dms_latitude_terminal_half_minute`; the same punctuation in another
column receives no such conversion. Retain following latitude qualifiers and
the stated catalog epoch independently of this numerical convention.

Comparative catalog rows identify printed entries. Paired author columns and
different historical star descriptions do not by themselves establish modern
stellar identities or independent observing sessions. Preserve the source names,
author attributions and individual publication occurrences. A magnitude label
printed between two rows retains its shared or uncertain scope. Bare longitudes
do not acquire a zodiac sign from numerical rollovers.

## Angular ascensions and native factors

The `Temp.` columns of Origanus's right-ascension canons contain angular
degrees, minutes and seconds. Their headings do not turn them into observing
clocks; the accompanying definition equates an equal hour with 15 equatorial
degrees. Keep angular interpolation differences separate from elapsed time.

The general declination canons also carry native sine multipliers. Their stated
whole sine is 100000, while other worked examples use 10000000. Preserve each
local scale and the literal differences. A single unmarked angular-difference
figure retains an unresolved component unit until source evidence establishes
its denomination; numerical agreement does not choose the unit.

Origanus's oblique-ascension canons on pp.220–223 also use angular `Temp.`
columns. The two successive canon pairs have separate publication identities
even though their split titles give the same latitude and Tychonic obliquity.
Preserve both stated parameter sets and their differing entries; do not relabel
one as Copernican from its numerical behavior. `Diff. A` and `Diff. S` in these
canons label interpolation increments, distinct from the ascensional-difference
function tabulated separately.

The stellar tables on pp.225–233 distinguish rising amplitude, ascensional
difference, oblique ascension and oblique descension for each calculation.
Only the amplitude columns carry the local `B`/`M` direction labels. An
unlabeled amplitude retains an unsigned magnitude, including a nonzero
amplitude near the equator; a neighboring row does not establish its direction.
Missing entries remain missing. A value above 360° and its stated editorial
alternative remain separate; ingestion does not reduce or replace the original.

When a worked example's explicit unit conflicts with nearby headings, retain
each literal interpretation and the discrepancy. On p.216 the Frankfurt latitude
is written with a seconds mark where neighboring headings use minutes. This
does not authorize changing either expression or assigning the discrepancy to
the printed book or its edition without specific evidence.

The true-rising and setting table beginning on p.241 gives the **Sun's** ecliptic
longitude when the named star rises or sets. Its two coordinate columns retain
the Copernican and Tychonic attributions. They are calculated event conditions,
not measured stellar positions. Here `M` and `V` label morning and evening;
they do not supply a coordinate's hemisphere. The doctrine describes how events
in the other half of the zodiac exchange those dayparts. Preserve that rule
without generating additional source observations or adopting unstated zodiac
origins from numerical rollovers.

Printed folios can repeat. The final leaf of this table is recorded as folio 256
after folio 257; the identity of its source leaf distinguishes it from the earlier
folio 256. Retain an established pagination exception instead of forcing every
leaf to follow the usual offset. See the [edition findings](edition-findings.md).

Repeated scan exposures are additional images of the same printed occurrence.
They do not add table rows or independent observations. Map the continuation
after a repeated run separately; an earlier PDF-to-folio offset no longer
applies there. Page-boundary processing must retain empty slots for exposures
whose text is intentionally not repeated.

## Native sine tables and interpolation increments

Origanus's sine-table instructions explicitly distinguish whole units and tenths
in the narrow interpolation channels, per single source second. Preserve this
as `sine_increment_per_source_second` with the source's stated radius and the
declared notation `paired_decimal_tenths`. The two-place field is a native
interpolation scalar; punctuation alone does not establish an angular unit or
authorize a decimal interpretation elsewhere. Packed or queried fields remain
unresolved rather than being partitioned using expected sine differences.

Bind table entries by their physical columns and printed argument labels.
Keep minute-row uncertainties and corrections in the argument context, and
retain repeated boundary rows as distinct printed occurrences. Neither blank
channels nor dashes supply missing increments. Preserve printed values and
explicit editorial alternatives separately; modern trigonometric evaluation
must not replace either during ingestion. Interleaved worked calculations need
their own review and are not completed merely by extracting the tables.

Angular fifths, sixths and sevenths are retained as `arcsexagesimal_fifth`, `arcsexagesimal_sixth` and `arcsexagesimal_seventh`: respectively 1/60³, 1/60⁴ and 1/60⁵ of an arcsecond. They describe written calculation precision, not instrument accuracy. The reviewed parts/minutes format also admits the explicit angular label `G.` and the comma boundary in `P. 338, 1. 23`; `G.` is not used to infer a native length.

The longer series in the *Progymnasmata*, p. 44, uses `1.`, `11.`, `111.`, `1111.`, `V.`, `V1.` and `V11.` as successive sexagesimal place labels. A review declares `roman_sexagesimal_places`; the parser consumes the complete expression in order and rejects repeated or reversed places. A counted-sign annual displacement remains as printed, including a bissextile remainder with zero signs; no complete revolution is added silently.

In a duration expressed in days, hours, minutes and seconds, a following third (`time_third`) is 1/60 of a clock second. It is distinct from a sexagesimal third of a day (`day_third`, 2/5 second). Table headings and the surrounding discussion establish which system applies. The stated sidereal-year duration and its differences from other authors are historical calculations, not observing timestamps.

The same reviewed angular notation admits `part.` for whole parts, `l.`, `min.` or `minut.` for minutes, and `ll.` for seconds. These labels are interpreted only under an explicit notation declaration. They do not change the recorded expression or establish whether a value was observed, reduced or calculated.

## Solstice summaries and successive corrections

Brahe’s *Progymnasmata*, pp. 46–48, compares Walther’s Nuremberg and Rothmann’s Kassel solstice material. Preserve the native chord readings, reported angular values, parallax-adjusted values and refraction-adjusted values as distinct source quantities. A summary selected from several years does not establish an individual observing date. Repetition of a summer altitude during a later reduction does not add an independent observation. The author’s transfer of a refraction estimate between sites and his confidence in the resulting pole altitude remain attributed historical decisions, not modern corrections or measured uncertainties.

Tables may omit the outer vertical bars while retaining separators between columns. When a review explicitly supplies consecutive `source_columns`, the compiler includes the first and last cells and checks the complete literal span. This declaration identifies a table binding; a vertical bar inside prose does not by itself establish table columns.

A trailing numeric `[recte: …]` annotation in the last cell may be excluded from the original value’s bound expression. The entire preceding numeric span must still match the declared columns. Store the proposed correction separately, linked to the original; inherit unchanged components explicitly rather than replacing the printed value.

When a correction interrupts an original expression, bind the original's surviving parts as ordered source fragments and retain the complete cell in its context. Bind the proposed correction separately, with unchanged components inherited from the original. This also applies when an edition supplies a bracketed zero at a zodiac ingress and gives a different degree as an alternative. A supplied zero must remain distinguishable from a printed numeral.

A fragment repeated elsewhere on the same line requires an explicit character interval. The compiler checks that interval against a complete literal match and requires the first fragment to agree with the primary quantity's binding. Unpositioned fragments must still be unique; an explicit position does not permit partial numerical matches, reversed fragments, or overlap.

Daily solar ephemerides are computed positions, not additional observations. An explicit sign ingress can establish the zodiac origin for subsequent entries in the same reviewed monthly column. Leave earlier entries without an established sign unless source evidence supplies it; do not infer their sign from expected solar motion. A tabular date alone supplies neither a calendar convention nor an absolute daily epoch.

An elapsed duration’s highest written component can exceed its usual clock range: a table argument of 60 minutes remains 60 minutes and converts exactly to 3,600 seconds. Lower components still obey their sexagesimal bounds, and this provision does not relax clock-reading validation.

The same distinction applies to explicitly identified angular rates. In the *Progymnasmata* daily-motion table, 61′21″ per source day is exactly 3,681 arcseconds per source day; its printed components remain unchanged. The degree figure beside that rate is the distance-from-apogee argument, not a whole-degree component of the rate. Bind both quantities separately even where the edition presents them in one text cell.

## Stellar coordinate demonstrations

Superscript Roman place marks are numerical units: `v` in superscript denotes
the fifth sexagesimal place and `vi` the sixth. Preserve those marks before
Unicode compatibility conversion, which otherwise turns them into ordinary
letters. A qualifier such as “whole” does not remove the unit in “six whole
hours.” Conversion checks must retain the binding between each number and its
printed unit. These checks establish the stated numerical interpretation, not
the accuracy of a historical measurement or model.

Use the shared staged expression's source position when a short angle recurs
inside longer expressions. For example, a standalone degree value must not be
bound to the same digits within an earlier compound angle. Native chronology,
quoted coordinate epochs and hypothetical corrections remain separately
qualified; none establishes an absolute observing timestamp by itself.

Historical coordinate tables can attribute a single printed value to several
authorities. Preserve that occurrence once, with all stated authorities and the
source-bound table or narrative label. Keep predictions and comparisons distinct
from instrumental readings. A quotation of a reduced coordinate does not recover
the original unreduced measurement. Where a source says “us,” retain that literal
authorial reference with the cited work rather than silently assigning the result
to a different astronomer mentioned nearby.

Bind attribution evidence through the quantity's review-scoped context links.
Compiling this binding establishes where the attribution was read; it does not
independently prove the source's claim. Printed coordinate epochs, observation
dates and quoted clocks remain separate. Conflicting years, seconds or closure
sums survive as printed, without choosing the version that best fits a prediction.

In the *Progymnasmata*, pp. 282–294, the Cassiopeia demonstrations distinguish measured reference-star distances, adopted calibration coordinates, triangle sides and angles, and final ecliptic coordinates. The completed year 1572 is their calculation target; it does not date the measured distances. Keep the source's point labels and cross-references with each calculation. Where an abbreviated example refers back to a figure or first triangle, preserve that reference without manufacturing another set of numerical inputs.

A measured distance can appear first in explanatory prose and again as an adopted input in a formal demonstration. Preserve both publication occurrences and their relationship without counting the repetition as another observation. Similarly, retain contradictory printed triangle values separately: Schedir's side BC differs between triangles on p. 284, and star XXV's side CA differs between triangles on p. 294. Exact conversion of each expression does not settle which value should enter a reconstructed calculation.

Reviewed G.M. and G.M.S. headings establish angular components even where figures carry terminal points or occupy separate columns. Keep those literals and physical column bindings. If an editorial correction interrupts a coordinate before its final unit mark, ordered source fragments preserve the original coordinate while the proposed correction remains a separate, unapplied variant.

## Appearance reports and local star numbering

The *Progymnasmata* New Star account, pp. 297–304, combines native magnitude classes, comparisons with Venus and Jupiter, color descriptions and disappearance reports. Preserve the reported month or season without inventing a day or clock. A comparison can supply a bound or remain qualitative; it does not supply a modern magnitude. When a later clause explicitly resumes an earlier reference class, retain that source relationship and its temporal scope. Color, scintillation and visibility remain recorded information even when they supply no numerical quantity.

The twenty-six entries in the Cassiopeia demonstrations and the twenty-six labels of the plates on pp. 314–315 use different orders. Keep their identities separate and establish any correspondence from names and source descriptions. The separation tables on pp. 344–346 use the plate numbering; a disagreement between a row numeral and its star caption must remain visible rather than being resolved from the measured angle. Their adopted intervals follow instrumental cautions and limiting procedures. The associated instrument parallax concerns the observer's eccentric eye position, not a celestial-distance measurement.

The sextant description on pp. 336–343 supplies construction dimensions in
cubits and finger breadths, fractions of a circle and a brace position relative
to ruler length. Preserve these native quantities with their stated purpose;
the width of a degree division is a linear breadth. The proposed subdivision
into thousandths is an illustrative scale, and the rear correction table's
entries are not printed. Retain the correction instructions and missing inputs
without reconstructing that table. Similarly, the altitude procedure on
pp. 347–351 [printed 331] specifies level checks and correction directions,
without supplying an individual applied correction for every reading.

## Altitude series and stellar calibration

The *Progymnasmata*, pp. 360–365, distinguishes Paul Hainzel's maximum and minimum altitudes near Augsburg from the differences, polar distances and pole elevations calculated from them. Tycho's own Pole Star series at Hven has a separate observing context. Instrument design, ownership and publication do not establish the identity of the observer. Repeated source summaries and adopted means remain distinct from individual readings.

In this altitude series, “lowest declination” describes the star's lowest elevation above the horizon. It does not turn the value into celestial declination. Before- and after-midday clock labels retain their native convention; a complete hour/minute expression alone establishes neither a calendar nor an absolute epoch. Bracketed parallel renderings of an altitude are not additional measurements.

Preserve disagreements within calibration tables. The preceding star in the Lesser Bear's flank has a printed polar distance of 14°5⅙′, which must not be replaced by half its tabulated altitude difference. The middle-tail star's disputed fractional mark remains unresolved, with the edition's 32°46½′ alternative separately unapplied. Explicit hemisphere abbreviations in a comparison row do not establish hemispheres for the other rows.

The Cassiopeia comparison on pp. 366–376 [recte: 367] separates meridian transit intervals, adopted right ascensions, derived right ascensions, observed declinations and equatorial-armilla ascensional differences. A transit interval is not a clock reading; an ascensional difference is not a great-circle separation. Preserve published inconsistencies and the proposed epoch transfer without performing an unprinted reconstruction during ingestion. Erroneous printed page numbers retain their labels alongside the verified PDF-page locator.

## Repeated position calculations and table notes

The seven New Star determinations in *Progymnasmata*, pp. 372–388, reuse
reference-star measurements and geometric inputs. Retain each printed
occurrence, intermediate result and summary without counting the calculations
as independent observations. Preserve a nominal coordinate and its stated
shortfall separately; a later summary need not agree with the prose.
Out-of-range components, such as 22°61′40″, remain literal and unresolved.
Explicit corrections remain linked, unapplied alternatives.

A table's sign declaration may follow its rows. Bind that note to its reviewed
table scope rather than inventing a sign in the numerical cells. A brace marking
northern latitudes applies to the stated column; it does not establish the
hemispheres of earlier unmarked inputs. Calculations using Copernican or
Alphonsine reference coordinates retain that attribution and their printed
results, independently of the author's adopted position.

A final-edition paragraph can cross a leaf turn between numerical expressions.
Bind each expression to its own documented leaf, retaining the paragraph and
calculation context across the turn. Printed page numbers can also repeat in
error: the leaf at PDF page 449 prints 389 in sequence position 393. Preserve
the printed label and the verified PDF locator together; a fixed offset alone
cannot resolve these cases.

Coordinate tables can place a stellar longitude beside several solar
longitudes associated with that star's rising and setting. Preserve the
different subjects and the source's phenomenon labels: a co-rising solar point
is not the star's longitude. A date after a semicolon remains separate calendar
evidence, including any unexplained trailing component. Computed calendar
entries do not become observed events.

Hemisphere abbreviations require a local convention. Latin B/A in coordinate
columns can denote north/south, while A/S in an annual equation table can mean
add/subtract. Retain each table's stated operation and never apply one mapping
to the other. An explicit corrected zodiac sign remains a linked, unapplied
alternative to the printed coordinate.

Catalog populations, naked-eye counts and telescopic counts describe
different selections. Riccioli's *Almagestum Novum*, Book VI, chapter VI,
pp. 410–413, compares catalog entries before reporting counts by Mästlin,
Galileo, Šírek and Zupi. Preserve each authority, region, instrument description
and lower or upper bound. A reported count is not a count of independent
observing sessions. “About as many” remains a relative claim rather than a
second exact numeral.

Keep a population extrapolation separate from a counted population. Riccioli's
estimate for Orion uses an area in square degrees and the side of a smaller
square in degrees. The area retains unit `square_degree`; it is neither a
linear angular extent nor a star count. His calculated and deliberately
rounded population estimates retain calculation roles and approximation
qualifications. Historical visual magnitude ranks likewise retain their
attributed disagreements and do not become modern photometric magnitudes.

New-star reports can combine positions, appearance dates, evolving brilliance
and conditional size estimates. Keep these claims separately scoped: an
appearance date does not establish the epoch of an accompanying coordinate,
and a comparison with first-magnitude stars can describe several periods with
different qualifications. Preserve “greater than” and “scarcely exceeded”
without turning the comparison class into an exact measured brightness.
Likewise, “no sensible parallax” is a source conclusion, not a numerical zero.
If a size multiplier has a missing denominator, retain the entire mixed
fraction without a scalar. Do not infer whether “greater” describes diameter,
area or volume when the passage does not establish that convention.

Riccioli's *Astronomia Reformata*, Book IV, chapter VIII, p. 219, distinguishes
quoted measurements from distances calculated using stellar coordinates.
`ex Tych. da.` uses Tycho's declination and difference of right ascension;
`ex Tych. LL.` uses longitude and latitude. Neither label denotes a new
instrumental reading. `Nobis` marks Riccioli's adopted or corrected values;
the individual reduction state must be established separately. Repetition
marks retain their authority and frequency wording without creating unwritten
observations.

Blank pair labels can inherit a preceding explicit pair within the same
reviewed table block. An observer name printed in a label cell is not a new
stellar endpoint. A caption can also carry a numerical distance without
establishing its comparison star: the Capella/Gassendi entry on p. 221 is
retained with an unresolved reference. The [native ETH scan](https://www.e-rara.ch/i3f/v20/142000/full/full/0/default.jpg) confirms the edition's
arrangement; it supplies no basis for selecting an endpoint by numerical
agreement. Keep the known angle and the unresolved relationship separate.

Riccioli's universal catalog in *Astronomia Reformata*, Book IV,
pp. 265–279, separates four source certainty classes from visual magnitude
classes. The former describe observational and reduction lineages; they are
not statistical confidence intervals. Its 1700 coordinate target is a
calculation epoch. Quoted new-star entries bearing 1572 or 1604 need their own
timing qualifications rather than an automatic assignment to that target.
Constellation-qualified native labels retain source entries without asserting
modern stellar identities. Repeated descriptive names remain distinct at
their cited locations.

Read each table's precision from its heading. A complete degree–minute pair
in a two-place table differs from an incomplete degree–minute–second entry
whose seconds cell is empty. Neither case supplies an invented seconds
reading. A latitude-only alternative creates no additional longitude, and a
blank magnitude is absent rather than zero. A nebulous classification or star
symbol in the magnitude column need not have a numerical class.

The Schiller/Bayer/Bartsch catalog quoted on p. 242 has a 1625 calculation
target and a navigators' observational lineage. Its right ascensions are in
angular degrees and minutes, not time units. Its Greater Cloud longitude has
no written zodiac sign; the other coordinates cannot supply that missing
origin.

## Apparent disks, image scales and stellar size estimates

Riccioli's *Astronomia Reformata*, Book X, pp. 353–360, distinguishes
Saturn's globe width, globe height and full span with the ansae. Preserve
the named feature with each quantity. A Venus crescent's horn-to-horn
span likewise retains that description. Angular diameters, angular
semidiameters and source-derived physical sizes are separate quantities.

Projected-image parts, paper-circle divisions and ratios between apparent
disks retain their native scales. Record which body or interval supplies
the denominator. A disk-area ratio differs from a linear-diameter ratio;
an Earth-diameter ratio differs from a length in Earth semidiameters.
Keep the printed calibration and reduction separately, without replacing
the author's result with newly computed arithmetic.

The planetary synopsis on p. 359 is another publication occurrence of
the attributed values. Its Hortensius Mars perigee diameter is 1′40″,
whereas the preceding prose gives 1′4″. Preserve both readings and their
locations. Agreement or disagreement between such occurrences does not
establish another independent observation.

The stellar tables on p. 360 use seconds and sexagesimal thirds for
apparent diameters and ordinal visual classes for brightness. Preserve
their calibration, observing method and collective star labels. These
are historical apparent-size estimates; ingestion does not establish
physical stellar diameters or modern photometric magnitudes. One value
reported for several dates remains one printed numerical occurrence,
with all stated dates retained in its context.
