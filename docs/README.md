# Documentation

**Start with an observation.** Browse the [18 views of the observation atlas](atlas-guide.md), follow [five measurements of a comet](comet-1577.md), [watch Mars change direction](mars-explorer.html), or [find a printed reading](../resources/catalog/search.html).

**Teach Tycho’s system.** [Follow Mars from the observing log to the February experiment](tycho-mars.md). [Compare what each instructor expects the observation to decide](tycho-mars.md#before-teaching-the-experiment). [Compare refraction against Tycho’s own measurements](refraction-parallax.md).

**Explore the 52 questions.** [Compare the findings and limits](research-opportunities.md), [follow two markings across the Moon](figures/withdrawal-curves.html) or [trace a star through three catalogs](figures/crosswalk-catalogs.html).

**Follow the evidence.** Use the [explorer guide](explorer-guide.md) to trace a plotted point to its source, or [repeat a calculation](worked-example.md) from the catalog.

## Where the Project Stands

| Page | What it answers |
| --- | --- |
| [Status](status.md) | What are the objectives, what has been done to date, and what comes next? |
| [Studies](studies.md) | Which analyses are finished, what did they find, and how can I rerun them? |
| [Optical distance program](optical-program.md) | How far can measurements of angles, clocks and terrestrial baselines take us without radar? |
| [Visualizations](visualizations.md) | Which figures and interactive views can I explore? |
| [Findings and open questions](research-opportunities.md) | What did the comparison show, and what would settle the remaining questions? |
| [In plain terms](plain-language.md) | What do longitude, right ascension, parallax, refraction, and ephemeris mean, and what rule do the studies follow? |

## Use the Data

1. [Download and query the catalog](../resources/catalog/README.md) — files,
   example queries, current coverage and reuse terms.
2. [Read the terminology](catalog-terms.md) — what exact, reviewed, verified and
   eligible mean.
3. [Understand the values](catalog-data-dictionary.md#worked-numerical-examples) —
   signs, original and derived values, zodiac origins and observing clocks.

The [verification contract](data-workflow.md#what-verification-checks) explains
what the download checks establish. Using the release does not require rebuilding
the extraction pipeline.

## Sources and Coverage

| Page | What it answers |
| --- | --- |
| [Source directory](data-sources.md) | Which collections are ingested, what remains planned, and which observations are in scope? |
| [Published editions and witnesses](sources.md) | Where can I read the books and check their original printed sources? |
| [Tycho’s Mars coverage](mars-catalog-status.md) | What does the four-volume historical Mars selection contain, and what remains unresolved? |
| [Tycho’s Jupiter and Moon coverage](data-sources.md#jupiter-and-moon-coverage) | What do the four volumes contribute, and how are shared readings and unresolved entries handled? |
| [Supplementary historical coverage](historical-books-ingestion.md) | What material is represented from the seven additional historical editions? |
| [Pafko’s independent transcription](pafko-validation-status.md) | How was the independently entered workbook reconciled, and which properties agree? |
| [Catalog record audits](catalog-record-audits.md) | Which records were checked, by what method, and with what corrections and limits? |
| [Edition findings](edition-findings.md) | Which discrepancies and interpretation questions have been documented? |
| [Correction review policy](edition-issues.md) | How are edition errors, printed variants and pipeline defects distinguished? |

## Research

| Page | Purpose |
| --- | --- |
| [Research program](research-plan.md) | Questions, milestones, and model-comparison rules. |
| [Visualization plan](visualization-plan.md) | How to choose a figure or interactive view and check it against the observations. |
| [Historical evidence for modern analysis](historical-findings.md) | Located passages, historical claims and questions for validation. |
| [Historical and modern corrections](correction-comparisons.md) | Correction scenarios, shared errors, uncertainty and sensitivity procedures. |

## Reproduce or Contribute

1. [Run the public worked example](worked-example.md).
2. [Follow the processing workflow](data-workflow.md) for installation,
   verification, acquisition and packaging.
3. [Apply the ingestion strategy](ingestion-strategy.md) to source selection,
   faithful capture and proportional checks.

For research, [review the evidence and update the agenda](research-review.md). For detailed authoring, use the [historical review format](review-reference.md)
and [historical record casebook](observation-methods.md). Full historical rebuilds
require the source bindings and review inputs described in the
[reproducibility boundary](data-workflow.md#reproducibility-boundary).

## Technical References

| Reference | Contents |
| --- | --- |
| [Catalog design](catalog-design.md) | Identities, evidence layers and the consolidated representation. |
| [Data dictionary](catalog-data-dictionary.md) | CSV fields, scientific metadata and numerical interpretation. |
| [Database schema](database-schema.md) | SQL tables, views, columns, relationships and indexes. |
| [Historical vocabulary](historical-data-dictionary.md) | Historical quantity types, roles and units. |
| [Modern vocabulary](modern-data-dictionary.md) | Modern quantity types, roles and source notation. |
| [Normalization conventions](normalization-conventions.md) | Conversion methods and time-scale labels. |
| [Numerical integrity](catalog-integrity-audit.md) | Numerical safeguards and documented interpretation limits. |

Vocabulary and schema references are maintained with their generators. Narrative
guides explain how to use those definitions without maintaining a second schema.
