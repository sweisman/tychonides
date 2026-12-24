# Readings, notation, and table roles

[Historical record casebook](observation-methods.md) · [Review reference](review-reference.md)

## Keep the evidence layers separate

Word-valued numbers require complete, unit-qualified occurrences. A parser must
not select “six thousand” inside “thirty-six thousand”, or “two miles” at the end
of a longer written number. Retain a complete unsupported expression when its
scalar cannot be established; an Arabic restatement and its written equivalent
do not create independent observations. Markdown escaping of a table bar can be
recognized for literal validation while the original escaped expression remains
unchanged and its numerical meaning remains unresolved.

An annual calendar of stellar risings and settings is a collection of recurring
phase claims, rather than a sequence of independently dated observing nights.
Keep its horizon, reference-year limits, comparative dates and named authorities
explicit. A zodiac degree rising or setting with a star describes an associated
horizon point; it must not silently become the star's intrinsic ecliptic
longitude. Retain phase entries that have no printed angle, and preserve symbolic
sign boundaries without inventing a recorded numerical zero.

A zodiac glyph can form part of a star's name rather than identify the origin
of its numerical longitude. Interpret the complete label and its source context
before adopting a sign. A historical name also need not identify the modern
star with the same name: Origanus explicitly calls his chart's Scheat the right
shin of Aquarius. Preserve that description without substituting a Pegasus
identification. In diagram descriptions, original labels can resume after an
English explanation; select the actual label occurrences throughout the
description and count a translated repetition only once.

An ecliptic longitude within a named zodiac sign retains its native magnitude
and a separate longitude from zodiac zero. Bind a printed sign directly to the
expression, or bind its inherited origin to a reviewed context with explicit
scope. Resolve that context within its source review. A nearby sign belonging to
another body, expected planetary motion or numerical agreement cannot supply
the origin. Preserve ambiguous signs and unresolved expressions without choosing
an absolute longitude. A source-bound metadata correction must preserve the
literal, components, native magnitude and identity, with its prior interpretation
retained separately. The same origin evidence must survive CSV and SQLite export.

Computational tables retain their row and column arguments, component units and
the author's names for their results. A lunar mean center, anomaly or tabulated
common angle is not automatically an observed ecliptic longitude. Keep a
proportional part distinct from the corrected equation to which it is added.
Printed worked examples preserve the stated inputs, lookup results, intermediate
values and rounding instructions; ingestion does not require reproducing their
algorithm. A repeated root in an example is another publication occurrence,
not another observation. Queried entries remain unresolved and bracketed
editorial replacements remain unapplied alternatives.

A queried native model length retains its literal expression and
`source_length_part` unit without an adopted scalar. It does not become an angle
because the table uses sexagesimal notation. An editorial length replacement
must link to its unchanged original and remain explicitly unapplied. Where an
editorial insertion interrupts adjacent degree/minute/second columns, bind the
original component sequence as ordered literal fragments under the reviewed
column headings; preserve the inserted proposal as a separate alternative.

Longomontanus's lunar correction tables distinguish angular corrections, native
model lengths and proportional minutes. The latter express a ratio to a whole
of 60 proportional minutes, rather than clock or angular minutes. Preserve
head/foot reading directions and printed add/subtract rubrics as operations,
not coordinate hemispheres. His altitude-parallax tables retain lunar distance
columns in Earth semidiameters; they supply historical model corrections, not
parallax detections. His refraction synopsis attributes its values to Tycho's
Uraniborg tables. Retain the stated pole elevation and atmospheric qualifications,
and leave blank stellar cells absent rather than extrapolating zeros.

Riccioli's planetary latitude procedures also distinguish a sine on a radius of
60 from the angular latitude obtained in a later lookup. In the *Astronomia
Reformata*, Precept 117, steps 5–6, states that distinction; Precepts 120 and 123
apply the same procedure to Jupiter and Mars; Precepts 126 and 129 likewise
distinguish the sine from the final latitude for Venus and Mercury. The native
latitude-sine entries retain proportional coefficients. The adjacent
reduction and curtation columns retain their separately stated angular units.
Degree-like place headings do not alone make every entry an angular coordinate.
Keep the table arguments, conditional north/south sign headings and unapplied
correction rules with each value. Likewise, the tables' “parallaxes of the annual
orb” are model equations and must remain distinct from observed diurnal parallax.

In his Venus and Mercury canons, differences of proportional scruples printed
under an S heading are proportional seconds of the same whole, rather than
arcseconds. A standalone S component does not require an invented minute place.
Queried coefficients retain the ratio unit without an adopted value; editorial
coefficient replacements remain linked and unapplied. If a printed heading and
the number of components conflict, preserve the full expression without choosing
units from neighboring values or expected smoothness.

Mean-motion tables can share one printed increment between longitude and anomaly,
or one elapsed argument among several planets. Preserve that occurrence once
with its stated applications. A shared elapsed argument can name the planetary
calculation collectively; it does not create separate clocks or observations.
Retain world/Christ epoch labels and month names without inventing absolute
observing timestamps. A field with fewer component places than its heading
remains unresolved when the omitted place is not established.

Astronomical calculations within astrological discussions retain their numerical
roles: chart positions, ephemeris inputs, ascensions, geometrical corrections and
tabulated angular/time correspondences. A calculated natal chart is not an
astronomical observing session. Preserve the source's clock qualifications and
direction-to-age rules without treating claims about life events as measurements.
Horary times written in degrees and minutes are equatorial arcs per unequal hour;
their angular units must survive export. Distinguish a physical body's position
from a constructed aspect point and retain shared chart magnitudes once, with
their stated applications.

An explicitly counted unequal-hour quotient uses `temporal_hour_count`, with
its exact value in `source_temporal_hour`. Its sexagesimal minute and second
places divide that native count; they do not establish an ordinary-clock or SI
duration. Keep the angular horary times used in the calculation separately.

Keep compartment labels and glyphs without attached numbers as diagram context.
When distinct zodiac signs flank one magnitude, preserve that magnitude and
leave its origin unadopted unless the source establishes the binding.

Morning and evening identify dayparts, not the origin of the historical day.
Keep unusual chart hours and their A.M./P.M. labels as written. A morning date
in prose and a preceding-day chart label remain separate claims until their
clock conventions are established. Differences between a chart and its prose
explanation likewise retain both printed values; agreement with a prediction
cannot select or repair either occurrence.

An explicit chart heading such as “Day, Hour, Minute” establishes separate
calendar and clock fields: retain the day in its date claim and the literal
hour/minute pair in the clock record. Do not convert the calendar day into an
elapsed duration. A temporal hour is a division of the stated day or night;
it is not automatically 3,600 seconds. Distinguish it from ordinary time used
in the author's conversion. Equatorial “times” take their angular units from
the local explanation, rather than from a general interpretation of that word.

A duration printed across adjacent table columns can retain one complete
expression with explicit consecutive column bindings. An editorial replacement
of one component inherits only the unchanged components of its linked original;
it remains unapplied. When a coordinate crosses a page turn, bind its literal
fragments and retain both source pages. A diagram description that refers to an
absent label list establishes a coverage question: retain the available caption
fields and flag the missing companions rather than importing them from apparatus.

Native size statements require their comparison measure and endpoint order.
A bulk factor, a diameter ratio and a fraction of the apparent solar diameter
are different claims. Preserve inverse wording such as "smaller by39times"
with its stated factor; keep ratio operands and fractional supplements separate.
Likewise, a physical diameter and a radial distance can share Earth-radius units
without describing the same quantity. Retain the source length role and any
explicit editorial alternative. A source's calculated size remains distinct from
its reported apparent diameter.

A comparison table can juxtapose earlier and revised source versions without
providing independent observations. Retain each attributed distance column and
the source's stated differences. A printed `plus` or `minus` label, including
the contraction `min⁹`, describes that comparison, not celestial hemisphere.
Bind the complete label before parsing its magnitude. Preserve discrepancies
between the printed differences and subtraction of the inputs. Where a compiler
explicitly selected readings closest to his own, retain that selection statement;
the resulting agreement cannot independently validate his accuracy.

Preserve the original record, its transcription, any translation, and each derived numerical representation separately. The final publication text is the authoritative comparison input. Bibliographic references and scans establish the printed location; they do not supply missing figures without a separately documented source reading.

Three independent questions govern validation:

1. Does the final edition agree with the independent transcriber's quotation?
2. Does that quotation agree with the transcriber's numerical conversion?
3. What does the printed source actually show?

Agreement between two transcriptions does not prove that either reproduces the print. A disagreement can involve the quotation, conversion, contextual interpretation, or source matching. Record which check failed before proposing a correction.

Link a corrigendum to an existing reading or correction state rather than
counting its repeated numbers as another measurement. Keep changes to targets,
dates, clock scope and diagrams alongside numerical replacements.

Dreyer states on X p.431 that none of codex L is in Tycho's hand, and that he
obtained access to the 1585 volume of codex V after most of that year's
observations had been typeset. Preserve these witness qualifications with
their scope. They do not supply a numerical transcription-error rate. See the
[published volume](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf).

An annotation's marker identifies its attachment point. A note describing a
whole page may have a broader scope; the attachment page alone does not settle
that scope. Keep edition annotations distinct from the historical observer's
comments and preserve unresolved scope explicitly.

An edition's collected footnotes may have no printed-page location of their
own. Retain the note marker, its definition and its attachment to the cited
passage. An annotation-only review checks those literal links without creating
an observing event or assigning an invented page. Editorial arithmetic and
suggested readings remain qualifications or separate alternatives; they do not
replace the historical numbers automatically.

Numerical endnotes use the same literal attachment checks. Each value keeps
its editorial role, note marker and link to the original quantity. A marker
citation permits an unpaged editorial value; it does not permit an unpaged
observation. Keep partial components partial, and distinguish readings reported
from another copy from values suggested by arithmetic or a table progression.
Both kinds of proposed replacement remain unapplied.

Editorial calculations can also supply native scalar terms, such as a column
step or a proposed sine-table value. Retain the stated table scale and the
editorial role, with a link to the affected source quantity. A supplied arithmetic
operand is not automatically a proposed replacement. Keep an approximate range
distinct from discrete alternatives joined by “or,” and leave the inclusivity of
bounds unstated when the note does. Partial minute or second fields retain their
component scope; they do not become complete coordinates by borrowing unchanged
components from the table.

Automated page indexes are provisional claims. A date number in a running
header can be mistaken for a page number. Keep an accepted, source-reviewed
citation when it conflicts with such an index, and retain the conflicting
claim separately. This is a provenance problem, not evidence of inaccurate
numerical transcription. Do not interpolate an unknown page from nearby
records or equate an annotation's attachment with its physical location.

Resolve contextual clock and instrument references within their stated source
scope. Equal local labels in different passages do not establish identity.
Supplementary quantities from an already cataloged session reuse its observing
group through an explicit source-bound association. The compiler checks the
edition and target and retains that group's clock and epoch links; adding a
missed quantity does not create another observation.
An explicitly reviewed clock in that same source statement may fill a group's
previously empty observing-clock link. It cannot replace an existing link.
Lower and upper clock bounds attach to the group as interval evidence and leave
the point-clock link unset; no midpoint or absolute epoch is inferred.

Structured dates already recorded in source contexts can also appear in the
date tables. These are named source labels, with the original date expression,
context type and clock qualification retained where stated. A calculation's
date does not become an observation date. Relative-night wording and incomplete
components remain explicit; neither a calendar nor an absolute epoch is supplied
from the numeric components alone. The underlying context records remain intact.
Complete clock components derived from an explicit earlier hour remain
separate from the components printed in the row; they establish no absolute
timestamp. A later column identification can revise an angle's interpreted
quantity type while preserving its original classification, numbers and
remaining instrument uncertainty.

A missing catalog/control link is not evidence of an omitted observation.
Prose may contain several readings on one line, and an older extraction may
use a different logical column convention. Bind such cases explicitly by
reviewed source location, printed order and instrument or pinnule qualifiers.
Preserve both original identities and all numerical fields. Neither numerical
agreement nor the number of currently unlinked rows establishes an omissions
count.

A chapter's planet does not determine every measurement's subject. XI p.84
places a Spica refraction table inside the Mercury observations. Its columns
give declination and right-ascension components, which must retain their own
geometry rather than becoming universal vertical-refraction corrections.
Resolve topical scope from the heading's words as well as its level: XI's
fixed-star sections begin under fourth-level headings after Mercury. A nearby
third-level planet heading does not make those stellar observations planetary.

## Angles and clocks

Calendar and era are separate. In his dedication, Origanus explicitly equates
the Julian year 1654 with 1609 of the Christian Dionysian era. Preserve both
labels; a different era count is not evidence of a mistranscribed year. His
instructions on time also distinguish current years from completed years.
Establish the local era and counting convention before assigning an absolute
epoch, and do not transfer an offset to every occurrence of “Julian.” See the
[published edition](https://arsastronomica.com/works/david-origanus-ephemerides-brandenburgicae/).

Eclipse extents written in points with sexagesimal minutes retain their own
native unit. For example, 13 points 27′ becomes exactly 269/20 points. The prime
here subdivides a point; it does not make the value an angle. A conversion to a
fraction of the eclipsed body's diameter requires separate evidence for the
point scale. Tabular extents remain predictions, even when adjacent to an
observed eclipse report.

Dates belong to their source and observing group. Bürgi's planetary series in
Snellius explicitly identifies the Julian calendar; its before-noon,
after-noon and evening labels remain separate from the numerical clocks.
An omitted daypart remains unknown, and two clocks preceding several readings
do not establish which clock belongs to each reading. Preserve out-of-order
dates and the edition's qualifications without repairing chronology.
Source-date claims expose these recorded components without asserting an
absolute observing epoch. Cross-source date links are rejected.

A staged clock match can cover only the leading field when a heading repeats
a unit before superscript notation, as in `Hour 0^h^ 44^m^`. Bind the complete
marked sequence through the shared materializer; the leading zero alone does
not represent the recorded clock. Preserve genuinely absent minute or second
fields as absent. A central-box Day/Hour tuple also keeps its calendar day
separate from the clock components.

A repeated unit mark can be a source-level notation question. On XIII p.181,
the native print and final text both give the December 31 longitude as
17°38′9′ in Leo. Preserve all three numerals and their visible marks while
leaving the scalar interpretation unresolved. The matching print establishes
no transcription discrepancy, and does not by itself establish that the final
component means seconds. Keep a source notation question distinct from an
edition error. Similarly, a solid quadrant retains its own instrument label
without being renamed a steel or mural quadrant.

A following-night or preceding-night label keeps its named day and explicit
relation. Do not advance or retreat the date before establishing the calendar
and day origin. Alternating planetary separations and comparison-star altitudes
retain their own targets and stated pointing associations; the stellar altitude
does not become a Mars altitude or a numbered clock. A generic quadrant label
does not establish a mural, rotating or steel instrument subtype.

Twilight and sunrise are different time anchors. Preserve an interval stated
before twilight without choosing a modern twilight definition, solar altitude,
weather condition or absolute observing time. A visual offset expressed as a
planet's own body diameter retains its relative scale and direction; it does
not supply the body's angular diameter. Source statements that the comparison
stars still need identification qualify their descriptive labels and must not
be resolved from proximity or a later observation alone.

A visual separation ratio has two angular pairs: the planet–star separation
and the comparison baseline. Retain both pairs, the dimensionless number and
its approximate, by-eye character. “About double” does not give an absolute
angle or justify adopting a modern catalog separation. Likewise, “three or
four hours before sunrise” retains two approximate duration alternatives linked
to one observation, rather than a midpoint or two observing sessions. Stellar
meridian conditions remain qualitative unless a numbered time is recorded.

Use `angular_offset` for a directional angular displacement whose coordinate
axis is unestablished. Preserve the reference, direction and exact magnitude
alongside the source geometry. For example, Walther's reported displacement
west of Regulus also has a southward component (Riccioli, *Astronomia
Reformata*, book VIII, chapters III and IX, pp.331 and 340). The westward
component alone supplies neither an absolute coordinate nor the total
great-circle separation. Assign a longitude or latitude difference when the
source establishes that particular coordinate component.

Paired observing tables can print an original clock, a corrected clock and
companion coordinates within one observing group. Preserve their association
without counting the correction as another observation. An omitted hour stays
unstated unless source evidence establishes its inheritance; a printed minute
alone does not supply a complete clock. A comparison-star column labeled
only by its western position does not establish altitude or azimuth. These
distinctions occur together in Riccioli's Mercury tables (*Astronomia
Reformata*, book IX, chapter III, pp.345–347).

Keep a source's stated count of observing days separate from the printed dated
rows. Riccioli describes nine days of Mercury observations in February 1651
but supplies eight dated rows (*Astronomia Reformata*, book IX, chapter VI,
p.350). Preserve both facts without supplying a ninth observation.

Repeated separations retain each printed numerical occurrence. An explicit
“repeated twice” attached to one occurrence is a repetition claim, not permission
to synthesize another numerical record. A twilight qualification applies to the
reading it marks, without making every reading in the series doubtful.

When one written magnitude qualifies several coordinates, retain one numerical
occurrence and state all of its applications in the supporting context. For
example, a single approximate full-degree discrepancy applying to both longitude
and latitude does not supply two independently written values. Use shared
relationships rather than duplicating the occurrence or labeling an identical
copy as an alternative reading.

A preceding-transit interval is not an observing clock. For example, “a minute
and a half before” can normalize to 90 seconds while its approximate label and
relative anchor remain explicit; it supplies no exact derived transit timestamp.

An exact fraction can still lack a physical unit. Preserve its numerator,
denominator and original expression without choosing degrees, arcminutes or
body diameters from context alone. A qualitative comparison with a body's
diameter is not a measured numerical diameter. Keep a marginal reduction untimed
when no calculation epoch is supplied, and distinguish identically numbered
footnotes on different pages by their actual targets.

Distinguish the edition's disclosed interpretation from explicit printed marks.
On XI p.72, a bare figure is construed as seconds because the row sum closes;
on p.76, an altitude's degree unit is supplied from context. On p.69 the edition
explicitly substitutes ¾ for a printed 8/4 fraction. Preserve the reported print
and the supplied interpretation separately. A disclosed editorial choice is
neither a new observation nor, by itself, a transcription error.

The books use sexagesimal notation, including fractional minutes and seconds. Pafko's workbook preserves quotations and numerical components as well as signed decimal degrees. Comparing only the decimal column loses information needed to diagnose differences.

| Form | Exact interpretation | Pitfall |
| --- | --- | --- |
| 11°18⅙′ | 11 degrees, 18 minutes, 10 seconds | A fraction of a minute is not a fraction of a degree. |
| 1°23⅓′ | 1 degree, 23 minutes, 20 seconds | Small printed fractions can be confused in either transcription. |
| H. 3 27⅙ | 3 hours, 27 minutes, 10 seconds, when the clock schema supports it | Bare components need a labeled or otherwise established context. |
| H. 1¾ | 1 hour, 45 minutes | A fraction attached to hours has a different scale. |

A raised ending can change an abbreviation's meaning. In the Mercury–Jupiter
comparison, `Mtis` abbreviates *minutis*, a minute unit, rather than naming Mars.
Retain the local expansion without applying it to every similar abbreviation.

Use rational numbers for normalized arcseconds and clock seconds. Preserve the original expression, explicit precision, fraction, and unit. Keep sign or hemisphere separate from magnitude. A sign on an instrument orientation or comparison star cannot establish the planet's hemisphere. An omitted hemisphere remains unknown even when a decimal column supplies a sign.

Published periods may continue below seconds into thirds, fourths and fifths of
time. Establish their dimension from the complete day/hour/minute/second
sequence, rather than treating prime-like marks as angular by default. If a
source explicitly reuses previously named days and hours, bind those exact
occurrences and the new lower components with source fragments and the stated
continuation. This preserves shared parameters without inventing another raw
observation. Keep an interposed corrigendum separate from the original period;
unchanged places may pass to its linked editorial variant, with the correction
explicitly unapplied.

Origanus also expresses a lunation in days followed by sexagesimal fractions
of a day through a sixth place. Preserve the day scale for all six places,
separately from a neighboring expression in hours, minutes and seconds of
time. A table headed only “minutes” or “Scrup.” does not by itself establish
the denominator: preserve a native value and the unresolved scale rather
than choosing a base from the sequence of numbers.

Calendar tables can use Roman numerals for native counts and letters for
indexing in adjacent fields. Establish the column or prose role first;
reviewed numeral aliases such as `IIII`, `XIIX` and `XXIIX` retain their written
form while using the shared native-count conversion. An indexing letter is
not converted merely because it resembles a numeral. Preserve star symbols,
blank cells and paired conditional epact labels separately. When equal labels
occur more than once in one cell, retain both the physical column and the
reviewed character interval for each occurrence. A correction that changes a
whole set of labels does not establish a one-to-one correction of its members.

In day-length calculations, prime marks on differences or proportional parts
can denote minutes, seconds and thirds of time. Establish their dimension from
the stated calculation: an angular interpolation argument and its corresponding
time increment remain separate quantities. A printed intermediate clock above
24 hours retains that value until the source's own rollover step; do not wrap
it during ingestion. Day-length table entries may serve several stated purposes,
such as a semidiurnal interval and a setting hour. Retain one source occurrence
with those applications. At polar latitudes, blanks explicitly explained as
continuous daylight or darkness are not numerical zeroes.

Equation-of-time tables require their stated conversion direction. In Origanus,
the solar and syzygy tables convert mean time to apparent time, while the lunar
instructions also describe the reverse conversion. Preserve the printed A/S or
Ad/Sub labels and their row and column scope, including labels inserted inside
a table. Their operation reverses with the conversion direction; S here is a
subtraction instruction. Paired upper and lower zodiac headers can use opposite
degree columns and different operations for the same written magnitude.

A meridian catalog supplies geographical inputs for astronomical reductions.
Retain the source reference meridian and distinguish transferring a predicted
event time from finding a planetary position at a supplied local time: the
source can prescribe opposite operations. Classify columns from their explicit
units and supported table structure while preserving an inconsistent heading.
Keep historical place names, absent operation letters and ruled blank cells as
written. In Origanus's Latin place catalog, explicit Mer./Meri. labels mark
southern latitude; an unmarked entry acquires no hemisphere from its place name.
Reported competing longitude determinations remain separate attributed claims.

Dotted time notation can be sexagesimal. The X p.387 note gives endpoints
7.36 and 4.12 with a stated interval of 8.36 hours. Preserve those expressions
and their contextual hour/minute components; do not read 8.36 as decimal hours.
This local convention supplies no universal rule for every decimal point.

Check the numeric column against the source hemisphere separately from checking the quotation. An unsigned quotation can agree in magnitude while its converted sign conflicts with an explicit source heading. Clock abbreviations such as `M.` for minutes must not enter the declination label; neither can the orientation of the armillae supply its sign.

Raw and corrected clocks may refer to the same reading. Preserve both and their documented association. Multiple clocks in one expression must not be collapsed to the first clock. A clock key is a recorded expression, not an absolute timestamp: calendar, day origin, local time, and AM/PM interpretation require separate investigation.

A corrigendum can exchange a clock expression with an angular separation, as
on X p.393. Keep separate variants for each quantity and interpret each with its
own units. The corrected clock remains a time and the corrected separation an
angle; exchanging already normalized scalar values would lose that distinction.
Both originally printed readings remain preserved.

A source review can establish that a reading has **no assigned clock**. In the derived catalog, an explicit null preferred clock with a scan-review basis records that finding and overrides a provisional forward-filled clock. For example, Volume X, printed p. 399 leaves the 26 April 1585 declination untimed; a 9h50 clock elsewhere on that page belongs to a separate 15 April calculation.

The same applies to hour angles: Volume X, printed p. 322 describes a comparison star's distance from the meridian as H.2 15′ and Mars's distance as H.1 M.56. These expressions cannot supply observing clocks. Preserve the provisional extraction for audit, but use the reviewed preferred clock, including null, in subsequent selections. A clock in a dated calculation heading belongs to that calculation's epoch; it does not turn its adopted declination into a raw measurement.

An H.-labeled annotation beside an angular meridian arc can retain uncertain
timing meaning even when its hour and minute units are legible. On X p.386,
preserve “H. 10.7′” separately from the 42°38′ arc. Its association as an
observing clock or hour angle remains unresolved; neither value supplies the
other's interpretation.

## Tables and measurement roles

Keep inked figures, explicitly bracketed editorial supplies, and mechanically
carried components distinct. A supplied whole degree can support an exact
conversion under the edition's stated interpretation while retaining
`source_editorial_component_supply` and its literal brackets. Attach the supply
qualification to the affected quantities; a general table note alone is not a
per-value classification. Keep separately proposed corrections unapplied.

A printed label such as *Sinus* does not by itself establish a reference scale
or numerical encoding. Preserve the native count and label when those remain
unestablished. Do not assign a modern sine scale or logarithmic interpretation
by numerical resemblance. A table that explicitly states a radius of 60 can
instead retain its native whole/sixtieth coefficients as ratios to that radius.

Multipurpose proportional-motion tables require an explicit application for
each numerical interpretation. Origanus's folded table can supply several
different angular unit sequences from the same three fields. The selected
hours-by-arcminutes interpretation gives degrees, minutes and seconds; its
identity travels with each value. Preserve the other source uses, including
any unresolved meaning of a first-place label, without deriving that label's
scale from expected products. Under the author's stated point rule, a terminal
point adds half of the last place: `0 0 2.` becomes 2½ arcseconds in this selected
application. This rule requires an explicit interpretation and is not a general
way to read a period after a historical numeral.

A shared eclipse-digit conversion for the Sun or Moon retains one printed
entry with both stated applications. Bare figure columns require their
reviewed native header units; digits and their sexagesimal subdivisions are
neither angular coordinates nor clock readings. A queried figure keeps its
native unit without an adopted magnitude. Preserve extrapolated table entries
as printed rather than limiting them to the extent of a physically possible
individual eclipse or interpreting them as a photometric fraction.

When a published rendering excerpts a large table in overlapping panels,
record which panels are supplied. Retain structural blanks and unread cells
separately, and link repeated renderings by their printed plate coordinates.
Neither missing interiors nor unread arguments may be filled from the table's
arithmetic pattern.

Distinguish a repeated argument introduced by a modern split-table rendering
from a separately printed occurrence. Riccioli's table 38 is rendered in two
halves with a repeated left argument; that repetition does not create a second
source argument. Preserve the circular and elliptical forms, their conditional
add/subtract instructions and the circular form's difference columns separately.
Those differences are tabular calculation entries, not observational residuals.

Words distributed down a column can replace numerical entries. In Riccioli's
tables 32 and 33, “does not set” and “left empty by design” qualify particular
argument ranges. Preserve their scope and distinguish them from printed zeroes.
A source value outside the stated component convention, such as `68 72` in a
degree/minute column, remains literal without an adopted scalar until its
interpretation is resolved; it is not automatically an edition error.

A carry-down interpretation needs its own source evidence. Riccioli's table 39
explicitly instructs that blank cells take the figure above. Its sparse leading
solar-parallax and apparent-semidiameter components can therefore be resolved
within the stated table scope, retaining their printed origins. This does not
establish how to fill every omitted degree in table 47. Bare minute entries
there retain no adopted full-angle scalar when the degree is unestablished;
complete degree/minute pairs remain usable under their stated interpretation.
Keep A./S. operation annotations distinct from latitude hemispheres. Sparse
shadow-axis settings are separate printed inputs with continuing applicability,
rather than additional quantities manufactured for each blank row.

Keep a correction table's attribution and applicability with its values.
Riccioli's table 40 presents corrected refractions based on Tycho, other
observers and Riccioli himself. Its summer, equinoctial and winter columns are
historical scenarios for the Moon, Sun and fixed stars. They are not Tycho's
unchanged original table, measured weather conditions or corrections applied
to catalog observations.

Catalog population counts describe the source's entries, not independent
observing events. Keep ancient, Tychonic, later-added and unpublished subsets
distinct, including their magnitude classes and inside/outside-figure status.
A stated total followed by class counts is a list of separate native counts,
even when a colon separates bare numerals. A repeated total or a statement that
another catalog has “just as many” does not create another observed star.
Historical magnitude classes retain their source meaning without conversion
to a modern photometric scale. Reported new stars retain source-specific
identities until evidence supports a modern identification.

Population contexts identify their constellation or catalog and link each
qualification to the exported quantity identity. Local extraction keys alone
do not supply a usable public relationship. Additive contextual enrichment
preserves earlier readings and review decisions while supplying those links.

Longomontanus distinguishes two uses of stellar tables in *Astronomia Danica*.
The tables for 1630 in *Spherics* II, ch. IV, pp. 80–85, give ecliptic points
on the meridian or horizon at a star's transit, rising or setting. Their star
names identify the associated event; the tabulated longitude belongs to the
ecliptic point. Preserve the printed reference numbers and names independently
where the two tables disagree.

The canonical catalog in *Theory* I, ch. IV, pp. 202–217, which the chapter
heading describes as the fixed stars observed at Uraniborg, instead gives
adopted stellar longitudes, latitudes and magnitude classes for reference epoch
1600. Its rows mark each latitude B or A. The printed heading gives only
`Latitudo. G. M.`, and the reading of B as north (*borealis*) and A as south
(*australis*) is the edition's column note.
Keep that convention local to this catalog and retain each constellation and
entry designation. Store the reference epoch separately from observing dates.
Blank fields remain incomplete; composite sign labels, queried numerals and
noncanonical degrees retain their interpretation limits. Descriptive magnitude
labels such as `neb.` retain their wording without an invented numerical class.

Planetary periods can combine native years, explicitly included leap years,
days and time parts. Preserve a year component separately from the day/time
remainder when its duration is unspecified. Leap years described as included
in a period are not extra years to add. Keep zodiacal periods and periods
described as circuits about the Sun distinct, with their original model and
approximation qualifications.

An unsigned difference column is a source comparison, with its two attributed
versions and complete DMS expression. Preserve the missing sign explicitly;
do not infer one from subtraction or replace a discrepant printed difference.
An “Ours” column that combines observations and calculations retains that
unresolved row-level distinction. See the
[comparison fields](catalog-data-dictionary.md) for the shared representation.

Read the whole comparison-star label before interpreting an ordinal as a
repetition. In Snellius's planetary tables, “Third Star of Aries” names an
endpoint; “second” or “third” on its own can identify a repeated reading.
An endpoint correction must also follow through to explicitly dependent
repetitions. Preserve the original numerical expression and conversion, and
retain the earlier interpretation with the source-bound correction decision.


Braces can share a degree component between distinct instrument readings.
Snellius's *Observationes Hassiacae*, pp. 8–9, places one degree value beside
separate minute values for the larger and smaller quadrants. Bind each reading
to its own minutes and the shared printed degrees, retaining instrument and
date associations. These are separate readings, not editorial alternatives.
Fragments must match complete numerical tokens: `4′` is not the `4′` inside
`24′` or `1/4′`. A solstice label without a day number remains an undated
solstice entry within its stated year.

A report can name its observer and list instruments without assigning a site
or an instrument to every reading. Fabricius's 1599 report supplies his name,
a sextant and a three-foot iron quadrant; later plans for a new sextant do not
establish which instrument was used earlier. A statement that leaves were sent
twice and inserted in two codices concerns source witnesses, not two independent
observing events. Preserve inline dates independently: the December 3 note
alongside a December 2 row has its own elapsed interval and separation.

A continuous comparison table can state its sign, hemisphere and units in the
first entry of each column and omit them below. Review that column's scope
separately for every model and quantity; retain the first marked entry as its
origin and flag inherited marks. This convention does not authorize carrying
labels into another table or choosing signs from expected motion. Observation
recaps remain separate source versions from earlier reductions, even when most
values agree; differences alone establish neither a correction method nor a
transcription error.

“True declination” can label a historical result derived from a meridian
altitude, local equator elevation and a diurnal-motion adjustment. Preserve
that stated method and label separately from raw declinations. An unsigned
result remains unsigned, and an unstated numerical equator elevation or raw
input-row correspondence remains unknown. Calculation dates retain the
printed day even when it differs from a nearby observation heading.

A coordinate described as calculated “from” a star remains a planetary
coordinate, with the star retained as reduction provenance rather than an
angular-separation endpoint. A result labeled *limitata* is an adopted or
constrained result; the word alone does not establish an arithmetic mean.
Preserve the individual reductions, adopted value and stated calculation date.
Explicit sign and hemisphere marks remain distinguishable from inherited
column context and from marks absent in an individual result.

Compact coordinate pairs such as `0. 36` can use a period between degree and
minute components. Resolve the local schema from adjacent explicit units and
parallel coordinates; retain the punctuation rather than treating the pair as
decimal degrees. Numbered stars and geometric point pairs require their own
interpretation and must not inherit an angular unit merely from that punctuation.

Visual equality to a descriptive stellar baseline can be preserved as a
relationship while its angular scale and stellar identifications remain
unresolved. Likewise, retain a comparative fraction's literal value and wording
with its geometric meaning unassigned. An unlabeled schematic can support
that context without supplying named vertices or measurable angles.

A calculated conjunction can report one longitude shared by two planets.
Preserve that single value with both participants in its context, rather than
counting it as two independent observations. Its reported time is a calculation
epoch with its own date qualification; it supplies no observing clock or civil
date conversion when the calendar and day origin are unstated.
A retrospective statement that a conjunction had already passed by a named
hour supplies a timing boundary. Normalize the printed hour label separately
from an exact event time, preserving the witness and the unspecified clock
origin. Carry an explicit calendar label only within its supported source scope.
An explicitly incomplete conjunction does not establish identical participant
positions. Keep a proposed alternative place linked to the quoted value, with
the source's date and observation-versus-table qualifications attached.

A clock at the start of a distance series can anchor that report without
establishing an exact time for every comparison or for separate meridian
altitudes. Preserve a calculated opposition's stated solar reference: an
opposition to the mean Sun is not a measured alignment with the observed Sun.

An explicit statement that comparisons were not taken belongs in the catalog
with its targets, reference star and stated reason. A low stellar altitude in
that explanation remains a stellar quantity; refraction susceptibility supplies
neither a numerical correction nor an omitted planetary distance. Qualitative
meridian timing can link the recorded series without supplying a transit clock.

“Could have had” marks an altitude estimate, distinct from both an approximate
observational report and an explicitly instrumental reading. Preserve those
roles and attach an instrument only where stated. Coordinates embedded in a
comparison-star description belong to that star; a dated observation heading
does not establish their coordinate epoch or an unprinted latitude hemisphere.

An observing-site declaration can govern an entire report while appearing after
its final planetary section. Preserve that explicit scope as supporting
metadata. Keep the observing site distinct from a region of dispatch, and retain
historical longitude values without a modern geographic conversion until their
reference meridian and qualifications are established.

An endpoint description can continue into the next table row. On XIII p.179,
“the lower preceding one” and “in the quadrangle of Ursa Major” jointly name
one reference star; preserve both source rows as evidence. Another endpoint
names a star of the left hind foot without specifying its constellation in that
passage. Retain the description without supplying a modern identification or
borrowing one from similar later wording. A repeated date heading starts its
own source occurrence even when its calendar components match the preceding
series. Unequal repeated readings retain their individual fractions.

A page can mix direct measurements, reductions, means, recalculations, and calibration stars. Identify target and role from headings and local structure before interpreting a number. A heading such as “Mars” does not guarantee that every following row measures Mars.

An appendix's title year need not date every entry. Fabricius's appendix to
1598 includes explicitly dated 1597 observations, followed by 1598 observations
and then a return to 1597. Preserve the local dates and source order. Separate
clock claims for different planets remain separate; a neighboring fixed-quadrant
stellar calibration can be untimed. A derived stellar declination and its stated
agreement with a table do not supply a second measurement or an unstated hemisphere.

Supporting stellar measurements can be made much later than the planetary
observations they help interpret. On XIII p.145, the September 1598 Sagittarius
measurements investigate Walther's earlier Mars opposition. Their date and
observer attribution must remain distinct from his; Nuremberg names the earlier
observing site. A star's approximate offset from a line through other stars is
not automatically a spherical star–star separation or planetary parallax.
An “or” alternative in the observational text need not be an editorial
correction. Preserve it beside its original, with any inherited component
explicit and neither value adopted automatically.

Repeated reports can describe the same observing sequence. On XIII p.144, the
March 7 note says a 28′ distance was taken twice, while its later summary says
three times. Preserve both claims and the diagram's repeated angle. Do not add
the counts to infer five independent measurements or give an untimed summary
the first note's approximate clock.

An editorial cancellation note can govern one cell rather than a whole row.
On XIII p.143, the note to the 24°41⅙′ Procyon separation reports cancellation
of that distance. Preserve the canceled value and its source role without
extending cancellation to the neighboring clock, altitude or angular reading.

Known angular units and an unknown measurement type are separate questions.
Retain such a value as an `unclassified_angle` with
`measurement_type_unresolved`, preserving its subject and source column context.
Exact degree-and-minute conversion does not identify an altitude, azimuth or
hour angle. A plausible numerical trend cannot supply the missing type.

An explicit same-amount statement can supply a value through a source relation.
Keep its wording and comparison star, link the first separation and leave its
numeric components empty. Do not print a second numeral into the original field.
An interval after sunset remains an elapsed time; it supplies no civil clock
without a separately established sunset and clock convention. Historical model
differences can be checked arithmetically while preserving their printed values;
a qualified upper or lower bound must not be tested as an exact residual.

Keep a nominal reference angle separate from a qualified shortfall. On XIII p.142,
the Aries star is described as almost 33° high, falling short by at least ⅙°.
Those two numbers do not supply an exact observed altitude of 32⅚°. Likewise,
“taken twice” preserves a repetition count; one printed result does not supply
two separately recoverable readings. Source setup warnings concern observational
quality and do not establish a numerical transcription problem.

A planet used as a color or brightness comparator is not necessarily the
observed target. In XIII p.115, “reddish like Mars” describes the Cetus star;
its magnitude class and the nearby Jupiter/star angles do not measure Mars.
Retain the qualitative comparison, attribute each number to its own subject,
and keep an observer's tentative identification separate from an editor's later
identification. Queue relevant measurements for their own research strand.

An instruction to adopt a row can govern more than its typographically emphasized
cell. On XII p.458, the December 18 “Put” rows pair adopted distances with adopted
declinations; the latter are not additional raw measurements merely because they
lack italics. Preserve both quantities, their source roles and any uncertainty in
the reduction procedure. An adoption row without a clock does not acquire the
preceding observation’s clock, and agreement with one reading does not identify
the selection or weighting rule.

An instrument difference reported among reduced coordinates must retain that
role. On XII pp.459–460, twenty arcseconds separates the limited right ascensions
obtained from the two sextants. It does not establish a universal twenty-second
offset for the raw separations. Preserve each instrument’s result, the subsequent
combined value and the unstated combination weights separately.

Qualitative accounts need separate attribution and measurement roles. The Mars–
Jupiter report on XII p.134 preserves a wholly-covered claim beside a narrator’s
not-fully-covered account. Its handwriting note does not establish the narrator’s
identity. The six-hour reference concerns going to a lecture; retain its printed
hour unit without treating it as a timed limb contact or an angular measurement.

An editor’s suggested comparison star is distinct from the recorded endpoint.
On XIII p.44, the January 12 star name is absent and the note only tentatively
proposes bright Aries. Keep the exact measured angle with an explicitly unknown
reference and retain the proposal separately. A plausible identity or a good fit
cannot supply a missing original name.

Preserve distinct stellar labels before attempting modern identification. “First
of Aries” and “bright star of Aries” have separate meridian calibrations in XII
pp.451–452; their shared constellation does not justify merging the endpoints.

A later reduction need not reuse previously listed stellar parameters. Carry
those constants forward only with source support; otherwise retain the route
with its unstated inputs rather than manufacture an arithmetic disagreement.

Specific findings worth testing elsewhere:

- A second reading can continue in the same cell or an unlabeled following row.
- A declination label can appear inside a horizontal row rather than in a column heading.
- A later reduction can share a clock with an earlier direct reading.
- Two parallel columns can contain separate reductions rather than repeated observations.
- A table can continue across a page boundary, but inherited column meanings need a traceable basis.
- A label can wrap across rows: “The declination” followed by “of Aldebaran” identifies a calibration star. Resolve the complete label before assigning the first reading.
- An altitude block can temporarily occupy a nominal declination column. A subsequent explicit declination label restores the quantity; a transit clock alone does not change the column's meaning.
- An inline label can assign a previously blank value column beside a separate star column. Preserve that assignment for its continuation reading without turning the label's own column into numerical data.
- Pafko's rows 874 and 875 refer to Aldebaran calibration measurements in *Opera Omnia* XIII, printed p. 45. Keep them in workbook validation while excluding them from a Mars measurement selection.

Keep uncertain column roles flagged. A scan review resolving one column on one page does not establish a global rule. Computed reductions belong in transcription validation but must retain their role when selecting astronomical observations.
