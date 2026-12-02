# Tychonides catalog

**711,480 quantities and 115,972 source groups** from Tycho Brahe’s four
observing volumes, seven further historical books, JJMO experiments, and JPL,
USNO, Carlsberg, and Tokyo optical observations.
The catalog also includes source references, historical calculations and
metadata for 1,963 image versions from Las Cumbres Observatory.
Some quantities have no group, and some groups contain no quantity.

[Search all 711,480 quantities](search.html) by source, subject, reference object, date claim, printed expression, or catalog ID. Quantity type and role can be filtered separately. Each result has a stable link and shows its exact values, units, qualifications, and available citations. A group link lists the quantities that share its catalog group.

Mars is the first research target. Tycho’s logs also preserve observations of
the Sun, Moon, other planets, comets, fixed stars, and the new star of 1572,
along with the calculations and instrument records that give them context.
[Full log coverage](../../docs/data-sources.md#full-log-coverage)

The [Mars explorer](../../docs/mars-explorer.html) follows the 1595 retrograde passage through four orbital constructions and compares the recorded longitudes at ten oppositions from 1580 to 1600. The [parallax view](../../docs/mars-explorer.html?view=parallax) follows individual distances to the reference stars from evening through dawn. Select a reading to open its catalog record and printed page.

## Download

Release **tychonides-1.4.9** provides the verified catalog as GitHub Release
assets. Data files are retained by release version, with their checksums in Git.
No separate storage service is required.

- **[Complete SQLite database](https://github.com/sweisman/tychonides/releases/download/tychonides-1.4.9/tychonides.sqlite.gz)** — decompress once to obtain
  `tychonides.sqlite`. All numerical records, source identities, contextual relationships
  and interpretation versions are in this one database.
- **[CSV](https://github.com/sweisman/tychonides/releases/download/tychonides-1.4.9/tychonides.csv.gz)** — one row per quantity, with exact values, decimal
  conveniences and scientific qualifications. It is compressed with gzip.

The repository keeps the [manifest](manifest.json) with the checksums of each
download and of its uncompressed content. Compression reduces download size
without changing the contents.

Release 1.4.9 identifies the six [Venus–Jupiter separations of December 19, 1590](../../docs/venus-jupiter-dawn-1590.md) and links each to its observing clock on the same printed row. The six separations and six clocks retain their original expressions, values, and identifiers.

The current catalog also includes the distance from the new star of 1572 to the pole star that Tycho adopts on p. 344 of the
*Progymnasmata*. It identifies stars, places, instruments, clock readings,
and table arguments for the [nine studies and nine extensions](../../docs/research-plan.md#new-studies).

Release 1.4.7 adds Mästlin’s two reported eclipse altitudes, associates printed
clocks with 223 comet readings and reductions and 142 lunar places, and
identifies components of the refraction calculations. [Studies](../../docs/studies.md)

Release 1.4.6 adds 1,263 values that pages of Tycho’s logs print and the
catalog did not hold, 1,119 of them in volume X. It also gives an exact value
to 11,705 readings whose printed expression marks its own hours and minutes
or degrees and minutes: 5,199 times and 6,506 angles. What each of them times
or measures is not yet assigned. The [release notes](../../CHANGELOG.md) give
the counts and the limits of the search.

Release 1.4.5 adds eleven times of eclipse phases that pages of Tycho’s logs
print and the catalog did not hold, all in volume X. Seven of them are read
as exact times and carry the record of their phase, so 77 times in nineteen
eclipses now carry one. The other four are kept as printed expressions. The
[data dictionary](../../docs/catalog-data-dictionary.md#values-added-by-review)
describes the record of an added value.

Release 1.4.4 records the phases of the eclipses timed in Tycho’s logs. 70
times in eighteen eclipses of 1573 to 1598 carry a reviewed record of the
beginning, immersion, middle, emersion, or end that their page names, and 49
of them, which held only a printed expression, now hold an exact time. The
[data dictionary](../../docs/catalog-data-dictionary.md#phases-of-an-eclipse-beside-a-time)
describes the record, and the [release notes](../../CHANGELOG.md) give the
counts.

Release 1.4.3 follows the thirteen corrections that release 1.4.2 listed as
not yet followed, and the editor’s corrections of a sign of the zodiac.
Sixteen readings take the thirteen corrections, and 101 longitudes that the
catalog held in the printed sign, or with none, take the corrected sign. The
[status page](../../docs/status.md#audit-of-the-other-works) names the
places where a correction gives no value.

Release 1.4.2 follows the editor’s corrections in the other editions and in
Tycho’s logs. 449 readings take the expression that their line prints with
its correction, 350 change their value, and 45 gain one. Ten records of a
figure that the two rebuilt editions no longer give beside its reading leave
the catalog. The [release notes](../../CHANGELOG.md) give the counts.

Release 1.4.1 reads the *Astronomia Danica* and the *Progymnasmata* again
from their rebuilt editions. 281 readings take the expression that their line
now prints, and where the edition sets its editor’s correction beside a
printed figure the value follows the correction. 20 readings are added. In
Tycho’s logs, 1,292 values that print a sign of the zodiac become longitudes
within that sign. Release 1.4.0 had lost the sign of 17 longitudes in the
database’s `normalized_json`, and this release restores it. The
[release notes](../../CHANGELOG.md) give the counts.

Release 1.4.0 records the table or ephemeris behind the printed predictions
and comparisons. 5,017 of them take the name that their page prints, in the
new `model_name` column, and 482 are recorded with the wording of a page that
names none. No printed expression, exact value, date, or identity changed.
Earlier releases ship the CSV uncompressed.

Releases 1.3.2 to 1.3.4 carry the corrections from two audits, of the
[Tycho log records](../../docs/status.md#audit-of-the-tycho-log-records) and
of the [supplementary books and modern collections](../../docs/status.md#audit-of-the-other-works).
Release 1.3.4 closes their open lists. In the logs it gives 2,720 values the
day that the page prints for them, withdraws 182 carried dates, gives 4,807
values the type, subject, reference star, or role that their label prints,
and merges 175 records that repeated a printed value or held a part of one
into their readings. In
the books, 1,629 places computed from tables become predictions or
comparisons, and 556 readings take the expression that their line prints.
Each revised value keeps its earlier interpretations in the database. The
audits have stated limits, and faults may remain where no test looks. Check a
date, a type, or a subject against the printed page before relying on it.

After installing the package from a source checkout, run
`./scripts/download-catalog downloads` to fetch and verify both downloads and
decompress the database in one command. The CSV stays compressed, and most
tools read it as it is. Existing catalog files are preserved; choose a fresh
destination when fetching another version. The [README](../../README.md#quick-start)
shows installation and an example query.

## Sources and interpretation

For a guide to the coverage pages, field definitions and processing methods,
see the [documentation index](../../docs/README.md).

The [data sources directory](../../docs/data-sources.md) lists the books and
observing programs. Tycho’s four observing volumes contribute 151,544 quantities.
The [Jupiter and Moon selections](../../docs/data-sources.md#jupiter-and-moon-coverage)
add 36,453 quantities to the original Mars selection. The
[Sun, Saturn, and Venus selections](../../docs/data-sources.md#sun-saturn-and-venus-coverage)
add 46,300 quantities. The [full-log intake](../../docs/data-sources.md#full-log-coverage)
adds 50,622 quantities and reuses earlier records for matched source occurrences.
The [interpretation review](../../docs/data-sources.md#interpretation-review)
adds 25 quantities and documents the revised readings and citations.
The [seven-book extension](../../docs/historical-books-ingestion.md)
adds 303,175 quantities across the selected editions, with 4,078 selected regions
given review decisions. The 256,802 modern quantities preserve source
notation, timing conventions, frames, limb information and correction histories.
Original modern values and separately derived conversions remain distinct.
Release 1.3.4 merged 225 records that repeated a printed value or held a part
of one into their readings, 175 in the logs and 50 in the books. Release
1.4.1 added 20 readings to the books and merged two more, and release 1.4.2
withdrew ten records of the books. These additions therefore sum to 217 more
than the catalog holds.

The seven-book coverage page gives the breakdown by interpretation status. Some numerical edition-note
expressions remain contextual evidence rather than separate quantity rows.
Source coverage does not establish observational independence, absolute timestamps
or eligibility for a particular analysis. Missing source panels and ambiguous
units or coordinate origins are documented rather than reconstructed.

The twelve complete digital Solar System tables contain 75,256 source rows and
256,485 quantities. They cover planets, planetary satellites, minor planets,
the Sun and a comet. The remaining modern quantities belong to the JJMO records.
USNO right ascensions and declinations with omitted seconds remain explicitly
incomplete; missing components are not replaced by zero. Numeric conversions and
supported clock conversions are exposed in dedicated columns. TT, UT1 and the
JPL source’s UT label remain distinct.

The affected JPL meridian series contain 803 all-zero position fields treated as
missing placeholders. These rows retain the literal fields and carry
`jpl_zero_placeholder` with no derived coordinate. Another 192 zero-degree
declinations in Washington 6b, Washington 6c and Tokyo have a blank sign in
series where signed values are uncertain near the equator. They carry
`jpl_declination_sign_indeterminate` with an unsigned magnitude and a null
signed coordinate. Other explicitly signed values still convert normally.

In Washington 6b and 6c, 350 right ascensions and declinations stand as whole
minutes with zero seconds. The USNO publication of the same observation prints
338 of them without seconds, and the other 12 have no USNO record in the
catalog. These fields retain their literal text and carry
`jpl_zero_seconds_placeholder` with no derived coordinate. Seven of them are
also among the zero-degree declinations with a blank sign. Those seven carry
both flags and no derived coordinate.

The catalog retains 360 individually recorded JPL/USNO candidate links.
Wider comparisons by target and epoch found additional potential overlaps in
JPL, USNO, Carlsberg and Tokyo publications. Source occurrences remain separate.
Image records identify external files; they do
not include pixels or establish an astrometric solution. Original reports and
supporting catalogs are cited rather than bundled as source documents.

## Inspect Mars declination records

The `catalogue` view selects the current interpretation. Display the source and
converted representations together before choosing values for an analysis:

```sql
SELECT id, source_id, role, expression, status,
       value_exact, signed_value_exact, unit,
       derived_value_exact, derived_signed_value_exact, derived_unit,
       derived_method, derived_time_scale, derived_timestamp,
       source_page_url, source_line_number
FROM catalogue
WHERE subject = 'Mars' AND quantity = 'declination';
```

This query is exploration, not a scientific selection. Target and quantity alone
do not establish a common coordinate frame, correction state, observing epoch or
evidential role. Define eligibility for the named analysis, keep shared sessions
and calibration dependencies together, and list exclusions. A missing signed value
is not zero. The [worked values](../../docs/catalog-data-dictionary.md#worked-numerical-examples)
explain original and derived columns, zodiac origins and clocks.

For a subsequent convenience query, `COALESCE` can select a derived value when
present, but always select its corresponding unit and retain the method and
source-specific interpretation. The CSV contains `normalized_json`, the
complete selected normalization; SQLite retains the full relationship structure.
See [verification](../../docs/data-workflow.md#what-verification-checks),
[terminology](../../docs/catalog-terms.md) and [intended source uses](../../docs/data-sources.md#intended-uses).

## Inspect native JPL residual fields

Washington 6a has 832 source rows with additional printed residual pairs. They
remain literal source context in `source_lines`, outside the quantity-row totals.
The linked format description does not state their scale; the query returns the
printed fields without assigning angular or time units:

```sql
SELECT source_id, artifact_sha256, locator,
       substr(raw_line, 44, 6) AS ra_residual_source_expression,
       substr(raw_line, 61, 5) AS dec_residual_source_expression
FROM source_lines
WHERE source_id = 'jpl-wash6a'
  AND (trim(substr(raw_line, 44, 6)) <> ''
       OR trim(substr(raw_line, 61, 5)) <> '');
```

These fields are source-published residuals, not additional measured positions.
They are available in SQLite alongside native instrument, limb and catalog codes;
the quantity CSV covers the selected quantities and their normalization metadata.

## Reuse and citation


Project data contributions are **CC0-1.0**; third-party sources retain their
original terms. Software is **AGPL-3.0-or-later**. See
[data licensing](../../DATA_LICENSE.md) and [citation metadata](../../CITATION.cff).

An [Ars Astronomica](https://arsastronomica.com/) project.
