# Tychonides catalog

**1,352,843 quantities and 331,856 source groups** from Tycho Brahe’s four
observing volumes, 49 other historical works and volumes, JJMO experiments, and JPL,
USNO, Carlsberg, and Tokyo optical observations.
The catalog also includes source references, historical calculations and
metadata for 1,963 image versions from Las Cumbres Observatory.
Some quantities have no group, and some groups contain no quantity.

[Search all 1,352,843 quantities](search.html) by source, subject, reference object, date claim, printed expression, or catalog ID. Quantity type and role can be filtered separately. Each result has a stable link and shows its exact values, units, qualifications, and available citations. A group link lists the quantities that share its catalog group.

[Download](#download) · [Try a query](#quick-start) · [Sources and interpretation](#sources-and-interpretation) · [Reuse and citation](#reuse-and-citation)

## Download

Release **tychonides-1.4.13** corrects fourteen values in [Longomontanus’s table of the oppositions of Mars](../../docs/edition-findings.md#astronomia-danica-the-precession-column-of-the-fourteen-oppositions-of-mars-p342). Release 1.4.12 added 283,759 quantities, including mathematical tables by Clavius, comet tables by Hevelius and the [Greenwich transit clock corrections for 1859](../../docs/observatories-1859.md). The [inventory](../../docs/historical-acquisitions.md) gives coverage and limits by source. [Changes by release](../../CHANGELOG.md)

- **[Complete SQLite database](https://github.com/sweisman/tychonides/releases/download/tychonides-1.4.13/tychonides.sqlite.gz)** — decompress once to obtain
  `tychonides.sqlite`. All numerical records, source identities, contextual relationships
  and interpretation versions are in this one database.
- **[CSV](https://github.com/sweisman/tychonides/releases/download/tychonides-1.4.13/tychonides.csv.gz)** — one row per quantity, with exact values, decimal
  conveniences and scientific qualifications. It is compressed with gzip.

The repository keeps the [manifest](manifest.json) with the checksums of each
download and of its uncompressed content. Compression reduces download size
without changing the contents.

## Quick start

From a source checkout, use Python 3.11 or newer, Bash, curl, jq, and SQLite.
These commands download and verify the version pinned by the checkout, then
show the three lunar diameters in volume X on p. 61. The first two were measured during the eclipse and the third afterward.

```sh
python -m pip install .
./scripts/download-catalog downloads
sqlite3 downloads/tychonides.sqlite "
  SELECT printed_page, expression, value_exact AS arcseconds
  FROM catalogue
  WHERE source_id = 'tycho-oo-10' AND printed_page = 61
    AND subject = 'Moon' AND quantity = 'angular_diameter'
  ORDER BY expression;"
```

## Sources and interpretation

The historical records preserve reported readings, reductions, predictions, and adopted inputs. Modern records preserve the source notation and identify supported conversions separately. Use the source inventory to check the frame, timing, and observing or publication dependencies before combining records. [Sources and coverage](../../docs/data-sources.md) · [Historical catalog audits](../../docs/catalog-record-audits.md) · [How to read the fields](../../docs/catalog-data-dictionary.md#worked-numerical-examples)

To see how a reading enters a study, follow a point in the [Mars explorer](../../docs/mars-explorer.html) or [Venus explorer](../../docs/venus-explorer.html) to its catalog record and printed page.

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
