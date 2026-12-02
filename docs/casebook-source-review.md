# Matching and reviewing source records

[Historical record casebook](observation-methods.md) · [Review reference](review-reference.md)

## Match records without their measured values

Use volume, printed page, date, recorded clock, explicit raw/corrected clock associations, and justified printed order. Do not select the candidate whose angular value happens to agree: that would conceal transcription errors.

Derive control coverage from actual source-identity links. Do not extrapolate a
workbook row range from the number of raw readings: consecutively numbered
controls can skip an entire source date or adjacent printed records.

The current matcher uses monotone sequence alignment within each volume and retains ambiguity across all optimal metadata alignments. A unique best sequence is still an interpretation that needs controls. Review page/date conflicts explicitly, and retain unmatched rows rather than discarding them. A visually verified identity can override automated matching only through a separate, source-bound review decision.

Repeated rows are readings, not necessarily independent observing nights. Before modeling another target, determine whether the independent catalog is exhaustive, selective, reordered, or includes reductions and calibration objects.

Pafko's workbook is a comparison subset, not a complete Mars inventory. A checked omission is the declination **17°20¼′ on 21 January 1585**, in *Opera Omnia* X, printed p. 385 ([Ars Astronomica edition](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-primus/)). The workbook contains no row for that date or printed page. That page also records Mars–star angular separations and altitudes. A complete inventory must count additional declinations and other measurement types independently; the workbook's 923 rows do not establish the total number of Mars records.

A reference star's distance from the meridian can be expressed in hours and minutes. Such an expression is not automatically the observing clock time. Preserve the identity and meaning of every timed quantity before using it for absolute-time normalization.

## Printed pages and scan images

For a source review spanning multiple pages, bind each quantity to its own
printed-page segment and scan page. The opening page's scan locator must not
propagate to later pages. Preserve uncertain printed labels where explicitly
recorded, and leave an unknown later scan locator unset. A corrected locator
changes provenance only; retain the earlier state and verify that identities,
literal readings, numerical interpretations and other qualifications remain
unchanged.

Pagination can change within a book. The *Progymnasmata* star catalog includes
recto-only foliation and unnumbered versos before ordinary pagination resumes.
Use explicit scan-page locators for those faces and retain bibliographic folio
labels separately from numerals actually printed. An uncertain digit or a
misnumbered recto does not justify extending a constant offset across the book.

Printed numbering can also skip labels without losing text. In the
*Progymnasmata*, the edition notes that p.496 is followed by p.499, with the
catchword and the next heading establishing continuity. Retain those printed
labels and their individual scan locators; neither insert two missing pages nor
continue the earlier numerical offset. Supplied repeated table headers likewise
describe the edition's layout and do not create additional observations.
When a flattened header repeats a shared geographic argument, retain one
parameter with its column applications. A genuinely repeated printed row
retains its separate source occurrence.

Table parameters can occur in captions above the column headings. Locate the
full page opening rather than selecting a fixed number of lines before the
header. Bind each parameter to its own leaf, including when an earlier review's
context interval overlaps that opening.

Printed page numbers and PDF page numbers are distinct identifiers. For the source copies checked in this project, the one-based PDF page is the original printed page plus the following offset:

| Opera Omnia volume | Offset | Copy |
| --- | ---: | --- |
| X | 42 | Toronto scan |
| XI | 14 | Toronto scan |
| XII | 14 | Toronto scan |
| XIII | 17 | Hannover scan |

These are copy-specific mappings, not properties of the books. Verify the visible running header after opening an image. A replacement scan can change the offset while an earlier page mapping refers to another copy. Preserve both provenance references instead of silently rewriting them. Public bibliographic links are maintained in [the source registry](../src/data/public_sources.json).

A holding library's page identification can establish a bibliographic locator
when the printed numeral is illegible. Retain the identification's authority
and the numeral's unresolved status separately. For Snellius, the
[BSB canvas labeled “8 (0022)”](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb10501735/canvas/22)
matches the solar entries from November 1572 through March 1574. This identifies
the leaf; it does not claim an independent reading of its damaged page numeral.

An ending page note can describe text above it. Apply it to the identified PDF page, rather than only to following lines. Keep a provisional page map separate from `preferred_source_page` and its `page_basis`; a reviewed correction must not erase the earlier mapping. For example, several Mars entries on printed p. 458 initially mapped to p. 457.

An explicit, input-bound review may identify a particular unlabelled table cell as a declination. Record that supplementary extraction as `source_bound_review_column`, take its wording and figures only from the final edition, and validate the review's workbook and edition fingerprints before matching. This does not establish a general column rule for other pages.

Preserve incomplete print. Volume XII, printed p. 452 has a second parallel declination written “17…” at 8h18⅙ on 30 October 1595. Keep its identity and partial expression, but leave the normalized magnitude null. Neither a workbook numerical cell, the other column, nor a predicted position can complete it.

## Review and reproducibility

For each case, retain its stable row ID, bibliographic locus, input hashes, candidate identities, original expressions, exact normalized quantities, outcome of each check, and evidence supporting a decision. Append decisions so later reviews supersede earlier ones without erasing them. Corrections belong in a derived catalog; neither original transcription is overwritten.

Retain difficult rows and fixed controls across parser improvements. A regression case should capture the actual failure mechanism, especially accidental value-based matching, inherited targets or signs, clock aliases, continuation rows, and changed scan copies. Recheck an unchanged sample separately from the full run. Hash checks establish input stability; they do not establish transcription accuracy.

Preserve record identities across verified layout revisions. Keep the original edition fingerprint as an identity and evidence locator, and record the current revision fingerprint separately. Compatibility requires unchanged selected passages, line positions, reviewed supporting intervals and page provenance, together with a fresh search for additional candidate passages. Retain the prior evidence. This check covers the catalog's source bindings; it does not certify unrelated book content or authorize changes to recorded numbers.

Public releases require a field whitelist containing reviewed measurements and bibliographic citations. The published books and scans provide the full source context. Dataset readiness must state which checks are complete and which uncertainties affect scientific use.

## Reviewed source assertions and inspected coverage

Keep source assertions, scientific measurements and event groupings separate. One session can state repeated separations, accompanying altitudes, raw clocks, comparison-star hour angles, expected transit times and arithmetic reductions. Counting all those quantities as independent observations inflates the dataset. Preserve their links and roles before making a scientific selection.

An unlabelled numeric continuation requires its column geometry and inherited label, not a plausible magnitude. In X p.385 the value at 6h55 belongs to the altitude column while the separation cell is blank. Preserve the blank. The expected and observed Aldebaran transit clocks are distinct, and the following clock-verification statement has a bounded scope. An instrument named for that transit does not automatically apply to the neighbouring Mars pointings.

Bind reviews to edition and interval fingerprints. Count inspected intervals as a union so overlapping reviews cannot inflate coverage; checking a date heading elsewhere does not certify all intervening lines. Exact rational normalization must retain the complete printed number, including fractional minutes, and must not depend on JSON field order. Arithmetic checks of historical reductions should flag disagreement while leaving the stated historical output intact.

Column identity may depend on native page geometry even when every numeral is transcribed correctly. On XII p.45, reduced table structures drop a continued stellar label and place a standalone number beside a Mars transit clock. Inspect alignment before assigning that number to Mars; record a recovered label as a source-bound interpretation and log lost structure separately from numeric transcription errors. Multiple declinations on one row also need separate source-column identities.

For historical corrections, retain the stated input, output, correction direction and combined physical terms. Check exact arithmetic only when the operation is explicit. A discrepancy is an audit result until its cause is established; do not invent a rounding rule or replace the source output. Keep net refraction/parallax corrections distinct from isolated parallax signals, and preserve editorial correction alternatives without applying or averaging them.

An explicitly stated arithmetic mean can be checked using exact fractions; a
merely “limited” or adopted position does not establish equal weights. On XII
p.451, the stated mean declination agrees with the two readings, while the stated
mean altitude differs from their exact mean by 2½ arcseconds. Preserve both the
stated result and the arithmetic comparison. Keep the subsequent one-minute
declination subtraction and final adopted north declination as separate historical
steps; neither changes the recorded readings.

An abbreviated coordinate can preserve legible trailing components without a full
normalized position. Keep an unprinted leading degree unresolved rather than
treating it as zero. When a latitude correction crosses zero, preserve the source’s
change of hemisphere; unsigned output magnitudes cannot verify that signed result.

Preserve bounds in angles and dates. Normalize an angular threshold as a threshold;
a station predicted before a named day does not occur on that day. Keep an exact
adjustment distinct from a later lower bound even when both name the same amount.

Model-comparison tables can combine author reductions, attributed predictions and later editorial completions. Preserve the calculation epoch shared by each row without creating observation events for the predictions. Distinguish the source's Copernican and Prutenic labels. When only a minute component was supplied by an editor, retain that component attribution alongside the surviving degree component; do not describe the completed number as an intact manuscript value.

An authorial label such as “our calculation” identifies a printed prediction
without necessarily identifying its model or parameter set. Snellius's collection
of Tycho's Bohemian observations places such solar longitudes beside reductions
from measured altitudes. Retain the label and date context, leave the model
unidentified, and keep the prediction distinct from the reduced observation.
Where an edition explicitly notes an absent degree figure, preserve the surviving
minute component as an incomplete angle; neither zero degrees nor a neighbouring
degree value follows automatically. A later quotation of the next day's altitude
is another publication occurrence of that reading, not an independent observation.

Snellius states that the selected solar observations from 1561 through 1582
preserve the instrumental readings without refraction or parallax adjustment.
This statement applies to those recorded readings. It does not make their
derived declinations or solar positions raw readings, and it does not establish
the correction state of later years. Store the source claim with its stated
year range, then link eligible earlier readings by source identity and date in
a separate, reviewable enrichment step.

His later comparison quotes Rothmann's stellar altitudes and Bürgi's pole
estimate, then calculates solar declinations using specified historical
parallaxes. Keep the quoted measurements, calculated values, and assumed
corrections as distinct publication occurrences. A quoted stellar reading does
not establish its original observing date. An author's estimate of instrument
or parallax error describes his judgment, not a measured standard deviation.
Where a numerical result continues across a printed page, bind its ordered
literal fragments to the continuation before assigning a complete value.

For a historical model table, retain each named author's value and the table's
stated scale. Snellius gives solar eccentric-center distances in parts of an
eccentric diameter of 1,000,000; those parts do not supply a physical length.
An apogee table may put the zodiac sign in a separate column. Bind a written
name such as “Gemini” to the same row with explicit source evidence. A later
prose quotation without an explicit sign retains an unstated zodiac origin
unless a separate reviewed relationship establishes it.

Mixed planetary observations retain both bodies. On XII p.153, Venus–Mars distances
are accompanied by Venus altitudes, a Venus declination and a stellar calibration;
the resulting coordinates and model comparisons concern Venus. The source adds
12′ to a distance of 48°23′ and 13½′ to a declination of 23°32½′. These explicit
historical reductions provide comparison cases for refraction, without establishing
modern atmospheric values or a parallax detection. Conditional corrections at
altitudes 1°, 2° and 3° remain rules rather than independent observations.

The same page prints a Venus declination of 2°28¾′; the final edition preserves the
printed number. A later calculation assumes 23°28′. Keep their unresolved relation
visible without silently repairing the original or calling it a translation error.
Likewise, the printed Venus–mean-Sun longitude difference differs by one arcsecond
from subtraction of the explicitly named-sign coordinates. Preserve the stated
result and its precision; an arithmetic difference alone does not establish its cause.

The p.154 reductions separately adjust Venus and Mars declinations for refraction.
Preserve the object, altitude argument and stated correction for each. A one-minute
adjustment to Mars’s right ascension for a change of time is an angular quantity;
the source does not establish whether the adjacent right ascension is before or
after that adjustment. Do not invent the missing result or a clock correction.
An observed altitude can differ from the altitude argument used in the calculation.

On p.155, the source’s “half” rule for refraction corrections is a dimensionless
historical claim. Keep its relationship and uncertain application scope distinct
from the individual angle corrections. The bare refraction terms `7 10` and
`12 15` mean arcminutes and arcseconds, not degrees or clock time. An approximate
ten-minute fast-clock statement applies to the following pointings under its date;
it supplies neither an exact clock rate nor automatically corrected timestamps.

A single reduction table can contain different epochs. On 11 November, the source
uses 4:48 for the separation and 4:40 for the declination. Preserve both input groups;
the final coordinate group has no invented common epoch. Quality words in a
nonnumeric cell remain qualifications with explicit scope, rather than missing
declinations supplied from neighbouring rows. A statement that Venus lay on the
horizon supplies no measured zero altitude.

A correction sum can differ at a finer scale than the printed output: 44°32¾′ plus
9⅓′ gives 44°42′5″, while the source states 44°42′. Retain the exact arithmetic
finding and the minute-resolution source value without assigning a cause. A footer
reporting an earlier written altitude of 2°25′ belongs to the marked 2 October
altitude of about 3°, despite appearing after 10 October observations. Both readings
retain their source roles and their link.

Check angular units and origins before comparing model outputs. Sexagenae contain 60 degrees; zodiac signs contain 30 degrees. XII p.151 explicitly identifies the first star of Aries as an origin before adding precession to obtain a longitude from the equinox. Unit conversion alone does not put those arguments in a common celestial frame. Source precession and calculation arguments retain their historical definitions until an independently specified transformation is available. Keep a conditional parameter adjustment separate from a measured correction or an independently fitted model.

Historical distance units need their own normalization. XII p.46 gives a distance from Earth in “semidiameters” and a corresponding parallax, without explicitly naming the unit's reference body in that line. Preserve the count and source unit, retain the surrounding calculation context, and defer physical calibration and the distance-to-parallax formula. A stated “observed latitude” inside a recap calculation remains a historical input until linked to a raw reading by evidence. Successive computed, true-labeled and adopted latitudes are separate assertions; numerical proximity does not establish an averaging or correction algorithm.

Keep a printed clock correction alongside its unchanged original clock, linked as a correction variant. An expression containing only minutes does not inherit an hour automatically: XII p.139 corrects one clock to 56¾ minutes without restating the hour, while another explicitly gives 2h3m. Preserve the first as a minute component with its hour unresolved. Neither supplies a modern epoch, and the original source event keeps its original clock link. “After midnight” is a daypart label; it does not establish the historical day boundary or move the named date.

A later editorial note can dispute a separation endpoint while leaving its numeral unchanged. Preserve the main endpoint claim and the printed editorial alternative separately. XII p.139's “same one of Ophiuchus” has an editorial alternative of the southern Libra scale-pan; neither is silently substituted for the other. Likewise, “perhaps equatorial” is an unresolved measurement qualification, not permission to treat a distance as a spherical separation or a right-ascension difference.

Footnotes can follow a new planetary heading while referring back to a marked
calculation for the previous planet. Assign them through the source marker and
content rather than the nearest heading. Section-based machine screening can miss
these references; retain an explicit coverage gap until the note is selected and
its quantities imported. Reading a note as context does not itself normalize its
numbers or certify intervening observations.

A reviewed reference link can add the complete note block to the candidate
inventory. Bind its marker and text to an independently selected parent and check
both source fingerprints. Keep the surrounding planet’s section label and require
a separate quantity review; the link supplies relevance, not a measurement type,
date, observing clock or numerical correction.

A calculation's named date may differ from its surrounding observation heading. On XII p.140, a reduction explicitly says 12 May beneath a 13 May observation group. Preserve separate date contexts and calculation epochs; do not reconcile them through an assumed astronomical day boundary. Explicit 13-/14-hour calculation epochs also do not fill missing hours in earlier corrected-clock expressions. A corrected-only transit time has no invented original clock or correction parent.

Triangular calculation tables need an intermediate-quantity role. Preserve each source column's letter labels and angular numbers, including repeated labels and unlabelled entries. A label such as CA or BAC does not by itself establish celestial endpoints, a coordinate type or the author's exact formula. Keep those links and transformations unresolved until the relevant geometry is identified.

Apply source reliability warnings to the quantities they name. On XII p.141, the warning against trusting the 21 May distances from the heart of Scorpio does not automatically invalidate the later Ophiuchus or Vulture distances, the declination, or every reading that night. Retain the warned values and their scope; a qualitative warning does not supply a numerical uncertainty. The estimated ten-degree vapour boundary describes atmospheric conditions, not Mars's altitude.

Diagrams can preserve useful source geometry without supplying measurable angles. Register native labels, vertices, edges and the source's stated purpose; leave angular scale, projection, modern star identities and links to other diagrams unresolved. The XII p.141 triangle labels Mars, the hand of Ophiuchus and the bright Vulture star for a refraction argument. Its drawn proportions are not observational measurements.

Bare clock cells may put both original and corrected expressions before any bracketed rendering. Splitting at the first bracket alone cannot isolate the original. Identify the labeled expressions separately and retain their correction link; never consume the correction's numbers as extra components of the original clock.

A printed correction can appear after a later date heading while referring to an earlier marked reading. XII p.142 corrects the 6 June altitude 6°43½′ to 6°23′ in a footer following the 10 June heading. Keep the original, its attached marker, the source's explicit rejection and the linked alternative. Assign the note through its marked parent, not the nearest date. This is a printed-source correction, not a transcription error in a faithful rendering.

Nonnumeric remarks in a nominal numeric column are not measurements. The 6 June “doubtful because of clouds” entry supplies no declination. If the qualification's exact attachment is unclear, retain the row context and flag its scope as unresolved rather than assigning a numerical error or inventing a missing value. Preserve zodiac signs individually when a sequence crosses from Capricorn to Sagittarius; within-sign angles alone would obscure the continuous longitude.

An instrument check can compare new readings with an earlier observation whose date is not stated. XII p.143 gives two same-evening Vulture–Ophiuchus distances and then an older value. Keep the two checks as separate calibration readings, and the earlier value as a historical reference with unknown observing date and clock. It is not an independent true standard, and its quotation alongside a dated test does not supply its original epoch. Equal numerical values in adjacent source entries likewise do not merge those entries.

Two clocks under one brace do not always have an explicit correction label. XII p.144 gives 9h36 and 9h40 together. Preserve both time claims with unresolved association and leave the event's preferred clock null; a later calculation using one time does not resolve the raw record. Compilation rejects assigning an event clock while its clock association is flagged unresolved. A separately labeled corrected-only time likewise supplies no invented original clock.

Cell labels can change the target inside a nominal column. On XII p.144, comparison-star altitudes occupy columns otherwise used for Mars altitude or declination, and a Vulture-east meridian angle appears in an altitude column. Preserve the explicit local target and quantity. Approximate by-eye Mars/Jupiter altitudes remain estimates; a separation from the Moon's western limb retains that limb endpoint without an automatic center correction.

A source's confidence assessment and a printed editorial qualification are distinct evidence. Keep the June28 statement that repetitions support reliability alongside the visibility difficulty and the note that a proposed refraction addition was not applied. Neither establishes a numerical precision, zero physical refraction or a source-independent accuracy test.

## Before extending to another planet or record type

A comparison's presence does not identify the subject of every nearby coordinate. In XIII's Moon–Mars comparison, paired limb declinations belong to the Moon; a later Mars declination is a reference in a lunar calculation. Preserve both and classify each quantity by its actual subject. Generic table extraction must not propagate Mars through all columns or exclude an entire lunar section.

Preserve the full table, including headers, delimiters, blank cells and unsupported numeric forms, before interpreting its columns. Track labels and inherited pinnule descriptions separately. An explicit cell label can change a quantity from longitude to latitude even when the column header remains unchanged. Short clocks under H.M.S. can omit an inherited hour; keep them unresolved until their layout is established. Do not turn source-row or numeric-cell counts into observation counts.

Do not propagate a planetary target across unrelated date/subject sections. Source-bound coordinate checks found solar, stellar and other-planet records among an older Mars extraction's candidates, including a prose altitude misbound as a declination. Retain the candidates and their corrected classifications so the defect is auditable. In a mixed-target table, another planet's symbol can establish that a particular coordinate belongs to it without excluding the table's Mars quantities. A cell-level classification does not establish whole-span inspection.

Bilingual numeric renderings can disagree within the same cell. Compare their exact quantities before accepting a shared normalization; retain both expressions and check the printed witness. A fraction in the bracketed transcription may correctly preserve unusual historical print while an English rendering silently changes it. Keep that edition discrepancy separate from uncertainty about the intended historical value.

Multiple literal matches can be parallel English/bracketed renderings, true repeated values, or both. Preserve all locations and diagnose their structure before choosing an occurrence. A reviewed computed Mars position remains Mars material but must be distinguished from a direct instrument reading.

Recognized number-free pinnule or quality phrases can be represented separately while normalizing the adjacent magnitude. Match their whole supported form, preserve the original cell, and leave unknown comments or additional numeric quantities unresolved. A source label such as “exactly” does not quantify modern uncertainty; a grouping brace does not establish a repeated series on its own.

Footnote-reference locations and physical note pages are separate evidence. Resolve references within their volume, retain duplicate-key ambiguity and trace note-to-note chains explicitly. A standalone reference may attach structurally to the immediately preceding block; stop at intervening headings or other blocks. Neither that relation nor a page encoded in a note ID verifies a physical page. Editorial/transcription notes may contain numbers that are not historical measurements.

In mixed lunar/Mars material, identify the measured endpoint explicitly: a distance from the Moon's western limb to Mars is not automatically a center-to-center separation. Adjacent declinations can belong to the Moon, and a stated parallax investigation can be lunar. After Mars becomes invisible, subsequent lunar altitude/azimuth readings remain contextual comparison material. Preserve paired-row ordering and literal inf./sup. labels without guessing their physical meaning, filling blank clocks or asserting simultaneous measurements. Instrument scope must be established separately for each quantity.

Keep a reduction table's input coordinates and stated epochs separate from raw instrument readings. A Mars coordinate can serve a lunar calculation without constituting a new Mars observation. Do not infer a lunar limb-to-center correction, interpolation or observing time from a later adopted distance. Zodiac longitudes need their literal sign as well as degrees/minutes: retain the within-sign angle and derive a separate full-zodiac angle with exact arithmetic. The sign offset does not establish an equinox or modern coordinate frame.

A source statement that a number was recorded twice does not supply a second numerical entry. Retain the statement as repetition context. Preserve different instrument series separately and keep adopted values distinct from their preceding readings; do not infer an averaging rule. A comparison star's adjacent declinations are not Mars quantities. Same-side meridian readings yield an ordered angular difference, while opposite-side readings can require a sum; neither is automatically the spherical separation of the two objects. An elapsed interval from noon is not a clock epoch. A successfully checked difference does not validate the instrument readings or supply a statistical uncertainty.

Apparent diameter, clock drift and manuscript timing additions require separate quantity types. Preserve an approximation without inventing a standard error; preserve fast/slow drift over its stated interval without subtracting it from every clock. A corresponding time supplied in a printed witness note can annotate a stellar meridian reading without becoming a certified observing clock. Attached note markers remain in the source expression and are explicitly excluded from numeric components. Printed order can group quantities rather than follow clock order; do not reorder or repair nonchronological values automatically.

Headers can change meaning within a table: in XII p.44, stellar west meridian readings interrupt a nominal Mars-azimuth column. A qualitative altitude/refraction claim does not supply an altitude or a computed refraction correction. Local hemisphere continuation needs a traceable reviewed scope; do not carry a sign across dates or infer it from a modern ephemeris.

A reviewed source-date claim is not an accepted observing epoch. Export only explicitly structured year/month/day and daypart components, without choosing a calendar, moving the day boundary, adding twelve hours or deriving a Julian day. Link claims through reviewed context identities rather than nearby rows or event membership. The same named date can accompany observations, calculations and relative intervals. Preserve multiple date claims and reject conflicting uses of one claim ID. Deduplicating equivalent date facts does not merge their source evidence or imply an independent observing day.

Preserve printed corrections as linked variants. When an erratum changes only fractional minutes, inherit the unchanged degree component through an explicit checked link. Non-reduced fractions need literal treatment: the Corrigenda for X p.385 prints 3²⁄₈′, meaning 3¼′. A canceled observation retains its original numbers and cancellation status. A historical adopted value retains its stated epoch and input series without an invented averaging or interpolation algorithm.

Start with a small set spanning different table structures. Establish target labels, measurement quantities, instruments, units, calendars, clock conventions, and reduction roles from that material. Reuse the exact arithmetic, provenance, review ledger, and value-independent matching methods. Revalidate extraction assumptions and source-copy mappings for the new material before scaling up.

Angular separations retain both named endpoints and their source order, including Venus–Mars pairs. Altitudes retain instrument and refraction context; an unstated site or correction remains unknown. Coordinates quoted in a reduction remain calculation inputs, even when nearby direct readings differ. Capturing these roles does not require reconstructing an unprinted reduction algorithm.

On XII p.145, explicit braces pair clocks across separate rows, including a correction row that also contains a stellar calibration angle. Preserve the linked correction without replacing the original event clock. A multiline endpoint and its numeric distance can belong to the same printed pointing; that source geometry supports an event link without filling a blank clock cell. A standalone corrected expression supplies no original. The marginal dispute about September26 clock correction stays scoped to that date; its fragmentary two-minute statement establishes no signed offset or rate.

Within the historical calculation, bare `6 45` means refraction 6′45″ at the stated altitude 9°, not 6°45′ or a clock. The printed declination sum establishes an exact arithmetic check; it does not independently validate the correction model. A recapitulated “observed declination” inside a calculation is historical input, not another raw reading.

On XII p.146 the explicit confidence brace covers only the last two Sagittarius separations; an untimed transit statement supplies no clock, even after a timed declination. Keep a source-rejected distance with its original number and rejection flag. A printed zodiac glyph in a comparison-star description remains literal even if nearby entries use another constellation: October10 prints the tail of Scorpio. A source star ordinal such as 18 in the right knee of Aquarius is an identifier, not 18 degrees of longitude. A relative preceding-day position comment does not establish an accepted absolute date or exact conjunction epoch.

XII p.147 changes observing provenance to Padua, Magini and Gellius Sascerides. Preserve the new observer/location context before continuing target or clock inheritance. “New Style” is a reviewed Gregorian calendar claim here, with validation unperformed; it establishes no day origin or absolute epoch. Two different clocks striking 2h six minutes apart do not authorize a synthetic 2h6m reading. “Shortly after” supplies relative ordering, not a numeric time. Explicit number words can be normalized only through checked source-word mappings; the current cases are third=3 and six=6. Keep the literal words in protected evidence. A footnote’s marked coordinate parent determines its December10 date despite placement below June20 observations. A numerical equality between a calculated and raw declination does not merge them.

XII p.148 explicitly narrows the July8 observer attribution to Magini alone. Preserve this override instead of carrying both names from the series introduction. A clock described as not yet struck keeps its approximate/before-bell qualification; “now struck” without a numeral and “shortly after” do not supply invented exact clock readings. “And more” qualifies the preceding distance as a lower bound. Calculation dates can point back to June20 after a June21 heading. Preserve the source latitude abbreviation A as unresolved when its expansion has not been established. A three-second angle-closure difference involving a total recorded only to arcminutes is a literal arithmetic finding, not automatically an observational or edition error. Compare source precision before interpreting it. A cross-page paragraph must await joint review before its whole inventory span is marked inspected.

A paragraph can cross a printed-page boundary inside one inventory span. Review the whole span against both witnesses, then bind contiguous source-line segments to their physical pages. Do not assign every quantity a single page citation. On XII pp.148–149, source time arithmetic is separate from raw clocks: sunset 7h40 + 2 hours = 9h40 from noon, then + 12 minutes of meridian difference = 9h52. July8’s missing offset remains absent. Calendar columns describe distinct historical reduction claims; matching dates under two calendars does not prove identical observing epochs. Collective refraction statements need no invented single date. When selecting a separation input, identify both subject and reference: the same line can contain a computed Vulture–Libra separation and a recapitulated Mars–Libra distance. Numerical agreement never selects the identity. Explicit prime-marked single angles must retain arcminute units, rather than being interpreted as degrees.

On XII p.150, adopted and subsequently “verified” places have distinct printed clock references; preserve them instead of choosing a preferred one by coordinate agreement. The opposition calculation’s day 8 and final “completed time” day 7 require an unresolved counting convention, not an automatic typo correction. Two date labels printed for one calculated row remain two source claims attached to one set of quantities. Daily motion is a rate per nominal source day; an elapsed day component is not a calendar-day number. A source claim of model timing error retains its attribution, direction when stated, and inclusive/exclusive lower bound. The source’s 13-minute meridian rule remains distinct from the preceding 12-minute example.
