# Maintaining the research agenda

Use this procedure when a source changes, when a study or figure is completed, and when choosing the next investigation. The [agenda](research-opportunities.md) pairs findings with the evidence still needed. [Studies](studies.md) and [visualizations](visualizations.md) describe published work. The [research program](research-plan.md) defines the scientific tests.

## Review a catalog change

Use a [verified local SQLite catalog](data-workflow.md#installation-and-verification). From the checkout, make a private snapshot with a distinct name for each release. The first run needs only the first command. Replace the example names for subsequent releases.

```sh
python examples/research_coverage.py downloads/tychonides.sqlite work/research/baseline.json
python examples/research_coverage.py downloads/tychonides.sqlite work/research/current.json --previous work/research/baseline.json
```

The script opens SQLite read-only. It counts the current interpretation of each quantity by source, quantity type and role, including distributions of subjects, references, units and statuses. A blank category indicates missing or empty text. A separate label inventory counts explicit context and modern epoch labels such as instrument, observer, site, year and time scale. These frequencies describe documentation. They do not count independent sightings.

With a previous report, the command lists added, removed or changed families and their old and new counts. Equal counts can still mean that a reading, interpretation, reference or other selected field changed. Source, artifact, context, image and label changes appear separately. A source with only image records requires its own review.

The report keeps the [numbered questions](research-opportunities.md) with their findings, remaining limits and links. It counts comparisons, trials and limits separately. Two snapshots with numbered questions also show which findings or cited studies changed. Keep a question’s number when revising its result. Give additional questions successive numbers.

The report also follows the study directory and the atlas and figure guides, including the CSVs listed by the atlas code. When both reports include these pages, it identifies changes to the text and to directly linked figures, tables, calculation scripts and HTML views. This catches a revised numerical export even when the study text stays the same. For a changed view, check the cited studies even if their texts have stayed the same. Check indirect dependencies such as data loaded only by an analysis script separately. The [directory tests](../tests/test_research_coverage.py) also check that the figure guide includes each study’s plots and the atlas views.

This is a screen for research leads. It omits many relationships, native fields and editorial details. Check the release notes, source revisions and relevant study inputs too. An unchanged count or digest cannot certify a scientific selection. The [verification workflow](data-workflow.md#what-verification-checks) covers the release itself.

## Read the argument alongside the numbers

For a study, trace the author’s question through the choice of observations, instrument checks, corrections, calculation and dated conclusion. Cite the author’s stated precision separately from the scatter of repeated readings and independent estimates of accuracy. When the observer questions a sight, retain it and, where feasible, repeat the analysis with just that sight or series set aside. Document any change of conclusion in the author’s own chronology. Check how later observers used the result and distinguish a copied or calculated value from a fresh measurement. See [Tycho’s two quadrants and his Mars claim](tycho-mars.md#how-tycho-judged-a-measurement).

1. Start from the changed source and its previously reviewed questions. Consult the author's introduction, worked examples, explanations, disagreements and conclusions. Distinguish reported observations, later summaries, editorial notes and new questions proposed by researchers. Use a public edition and printed locus in the published account.
2. Check what the catalog actually preserves. Group by observing event where possible. Treat copied rows, fitted epochs, alternate readings and shared corrections explicitly. Examine observation dates, time conventions, instruments, reference objects and sites before matching across books. A catalog label alone cannot establish a match.
3. Compare the question with existing studies and their exclusions. For each affected family, record the relevant study, a new test, a possible extension or graphic, a missing dependency, or the reason it supplies context only. Check related sources even if their rows are unchanged. Preserve previous decisions for unaffected evidence.
4. Publish supported questions with the passage, available records, observable, proposed test, expected limit, graphic, effort and readiness. Rank by historical interest, discriminating power, available evidence, effort and usefulness to other studies. Link the leading work from [Status](status.md#next-up).

Keep the detailed screening record, snapshots, unresolved matches and source-bearing work in excluded storage. Preserve a reviewed baseline until its successor has been checked. Neither reviewing a work nor identifying a missing measurement authorizes new ingestion.

## Close the loop

When a result is ready, update the [study directory](studies.md), replace the proposal with a link to the result and identify any narrower open question. Review newly exposed dependencies, independent checks and possible uses of the published data. A limit can resolve the original question.

For every new plot or explorer, add its study and a direct link to the [visual directory](visualizations.md). Retire the matching proposal, identify components other studies can reuse and check labels, units, assumptions, controls, citations and numerical exports. Prefer an existing table when a graphic would convey no additional relationship.

Before recommending further work, check the highest-ranked feasible question against the latest evidence and explain the choice. A new release is unnecessary for a change of research priorities.
