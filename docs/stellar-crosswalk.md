# Which stellar catalog did Riccioli carry forward?

Riccioli says he corrected Tychonic and Rudolphine positions by comparison with stars he and Grimaldi had measured in the same or a nearby constellation. How much of that process is visible in his catalog for 1700?

The signal is local. In **524 comparisons across 32 constellations**, the typical longitude difference left after a correction inferred from the local stars is **0.38′ for Tycho and 0.45′ for Longomontanus**. Applying one century shift everywhere leaves 1.95′ and 1.45′ on exactly those entries. Both earlier books share observations and much of their reduction. Their small difference after local calibration gives little purchase on which edition a compiler used.

[Explore the full catalog](figures/crosswalk-catalogs.html) · [Riccioli and differences](figures/crosswalk-stars.csv) · [Earlier positions and identifications](figures/crosswalk-earlier.csv) · [Summary by grade](figures/crosswalk-summary.csv)

## What the books contain

[Giovanni Battista Riccioli, *Astronomia Reformata*](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/), Table 98, pp. 109–122 of the tables, separates **certainty** from **visual magnitude**. Certainty class 1 draws chiefly on repeated local observations, with the Pleiades from Mut and van Langren. Class 2 draws on the Tychonic and Rudolphine catalogs. Class 3 draws on ancient positions corrected by local comparisons. Class 4 uses navigators’ constellations, adding 1°24′27″ to the Rudolphine longitude for a century and retaining the latitude.

The printed order runs through 12 zodiacal, 23 northern and 27 southern constellations. The table has 1,451 adopted magnitude entries and 18 alternatives. A further position at the end of Eridanus gives another authority’s placement without a magnitude, making **1,470 entries** in all. An entry may be another reading of the same object. A short description may refer to a group or a nebulous patch.

| Treatment in the comparison | Entries | Basis |
| --- | ---: | --- |
| Strict pair | 713 | Distinctive name or anatomy, including members of anchored sequences |
| Candidate pair | 59 | One proposed counterpart with a changed or abbreviated qualifier |
| Ambiguous | 14 | Several possible correspondences, retained without numerical comparisons |
| Unmatched | 419 | No defensible counterpart in the earlier constellation |
| Outside | 229 | Constellation absent from the two earlier catalogs |
| Shared designation | 2 | Cross-reference to another constellation |
| Supplement | 16 | Wording gives a revision, alternative authority or follow-up under an adopted role |
| Source alternative | 18 | Explicit catalog link to another row |

The first seven categories account for all 1,452 adopted positions. The [earlier crosswalk](longomontanus-stars.md) pairs 777 Tycho entries with the corresponding 777 in Longomontanus, plus a Cygnus entry in Longomontanus alone. Across those 778 places, 713 have strict links to Riccioli, 59 have candidate links and six have multiple possibilities. The 17 additional constellations in Riccioli contribute 229 adopted rows and four alternatives. The earlier [87-description sample](sky-research.md#which-catalog-did-riccioli-carry-forward) remains available for a smaller comparison.

### Following a description

The unit of comparison is a **printed entry within a constellation**. The explorer numbers the Riccioli entries in order, counting alternatives and supplements. In each earlier catalog it uses the previously established ordinal. For example, Riccioli’s Leo 1 is Tycho’s Leo 8, the heart or Regulus. Equal row numbers across the books do not imply identity.

1. Restrict the comparison to the shared constellation rubric. Resolve explicit names, unique parts of the figure and directional qualifiers. Allow familiar equivalents such as jaw and mouth or the two names of a Twin.
2. Read each run in context. A lone “middle” needs its pair or group. For example, Orion’s nine shield stars run from north through the ordinal sequence in both books. A bright reference star may have moved to Riccioli’s first class, leaving its neighbors together in the second.
3. Mark an inferred completion, a conflicting description or an uncertain direction as a candidate. Retain competing identities together. The [concordance](../examples/stellar_crosswalk_order.csv) records the choices independently of all angular and magnitude values. The calculation checks that a resolved earlier entry has only one use.
4. Keep variant links, other reported positions and cross-references separate from these pairs. For example, the navel of Pegasus refers the reader to the head of Andromeda. In Perseus the star below the sole is shared with the northern horn of Taurus. The earlier Taurus entry also mentions Auriga.

The ambiguity sets are explicit. Eight named Pleiades in Taurus 7–14 cannot be assigned one by one to the three remaining earlier descriptions 30, 31 and 33. The right and left knees in Ophiuchus recur in certainty classes 1 and 2, competing for earlier entries 12 and 13. Two unformed stars near Hydra’s head compete for earlier entry 19. A plausible angular difference does not break these ties.

## The test of local corrections

Select **Strict tests in both books** in the [explorer](figures/crosswalk-catalogs.html). Each point represents one second-class star. Horizontal displacement shows the residual after a uniform shift, vertical displacement the residual after a local one. Open an individual entry to inspect its first-class reference stars.

For each earlier book separately take Riccioli’s longitude minus the earlier longitude, wrapping at half a circle. Estimate the local shift by the median change among strict first-class stars of that constellation with usable longitude in both earlier books. This supplies 79 reference stars. Compare the second-class changes with that shift. For Aries the three changes relative to Tycho are 82.45′, 82.45′ and 82.48′. The northern mouth star, Aries 4, changes by 82.50′, leaving **+0.05′** against the local estimate.

This is a reconstruction of the principle. Riccioli does not specify this median rule. The test omits constellations without a suitable local reference, without guessing which neighbor he used. The 84.45′ comparison uses his stated rule for class 4 as a common scale.

| Same second-class targets in both books | Count | Tycho, uniform | Tycho, local | Longomontanus, uniform | Longomontanus, local |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict pairs | 524 | 1.95′ | 0.38′ | 1.45′ | 0.45′ |
| Require at least two first-class stars | 397 | 1.95′ | 0.45′ | 1.45′ | 0.45′ |
| Use certainty as recorded in the release | 500 | 1.95′ | 0.43′ | 1.45′ | 0.45′ |

These are medians of absolute longitude residuals. Shared references make the residuals dependent within a constellation. A small median coexists with substantial exceptions. On 35 of the 524 Tycho links and 34 Longomontanus links the absolute local residual exceeds 10′. The 10′ window is descriptive, with no rejection of distant entries.

**Why two counts for certainty?** The Aquarius continuation has a caption covering classes 2 and 3. The explicit third-class heading follows Fomalhaut. For Scheat through Fomalhaut, Aquarius 18–41, the catalog assigns 3 and the printed sequence continues 2. The download preserves both columns. The main calculation follows the headings. The 21 Hydrus entries have no class line and remain unassigned. The release itself is unchanged.

## What the positions and classes distinguish

Across the 713 strict pairs, the denominators differ by observable. Positions are compared in the published ecliptic frames of 1600 and 1700.

| Riccioli minus | Usable longitudes, median change | Usable latitudes, median change | Both coordinates, median angular separation | Same visual class |
| --- | --- | --- | --- | --- |
| Tycho | 709, +83.00′ | 707, +0.17′ | 703, 78.88′ | 697 of 704 |
| Longomontanus | 697, +84.17′ | 703, +0.17′ | 697, 80.06′ | 700 of 706 |

The angular separation uses the great circle. Latitude affects the distance corresponding to an arc of longitude. Adding 84.45′ to the earlier longitudes leaves median separations of 1.95′ and 1.51′ respectively. The published positions include reduction, rounding, epoch and textual effects. They do not define an instrumental error distribution.

Across both grades of single proposed matches, **only four** cases have differing numerical visual classes in the earlier books and a numerical comparison in Riccioli.

| Riccioli entry | Grade | Tycho | Longomontanus | Riccioli |
| --- | --- | ---: | ---: | ---: |
| Taurus 40, ankle of the following foot | Candidate | 6 | 5 | 5 |
| Antinous 1, left hand | Strict | 3 | 2 | 3 |
| Pegasus 10, bright star of the neck | Strict | 2 | 3 | 3 |
| Andromeda 17, upper foot | Strict | 4 | 5 | 5 |

Riccioli agrees sometimes with one, sometimes with the other. In five further cases he differs from both where they agree. In 752 all three agree. The remaining eleven of the 772 pairs lack at least one numerical class. These counts cannot establish a single source of transmission.

### What counts as a star?

At the close of Table 98 Riccioli gives first- and second-magnitude totals by region. Counting all adopted entries literally gives a useful check on the distinction between a row and a unique star.

| Region | Printed first / second | Adopted entries first / second |
| --- | ---: | ---: |
| Zodiac | 6 / 9 | 6 / 11 |
| Northern | 3 / 22 | 3 / 24 |
| Southern | 5 / 28 | 6 / 28 |
| Total | 14 / 59 | 15 / 63 |

These totals leave a counting question. Removing additional records by their effects on the totals would assume the conclusion.

### Variants and incomplete readings

All 18 source alternatives have the same class as their linked adopted entries. All have a comparable latitude, including the **17°** difference for Ara 5. Eleven have a usable longitude. Six lack a longitude entry and Sagittarius 6 lacks the sign. The largest comparable longitude change is **598′** for Coma Berenices 2. No missing component is inherited from another reading.

The edition supplies the Virgo or Scorpio sign in 229 positions. Omitting such positions leaves the strict median longitude changes at +83.00′ and +84.00′. Blank lower components retain the precision of the written number. Virgo 26 lacks a usable signed latitude. Pegasus 5 has no usable position. Non-numerical magnitude marks remain separate from the visual classes.

Two editorial changes affect degree components. For the head of Ophiuchus the printed 8° in Sagittarius has an alternative 18°. For Chamaeleon 6 the printed southern latitude begins with 75°, the alternative with 70°. The comparison uses the literal degree components. The edition’s normalized choices, expressions and record links accompany them.

## Reproduction

Use the [downloadable catalog](../resources/catalog/README.md). The [analysis](../examples/stellar_crosswalk.py) combines the [earlier source selection](../examples/stellar-catalog-places.csv) with the [ordered comparison](../examples/stellar_crosswalk_order.csv). The latter identifies each Riccioli row by its latitude record, including incomplete readings. To establish printed order, each structured source row was located by its full ordered set of literal cells in Table 98. This identifies the edition row independently of any comparison with a different book.

```sh
python examples/stellar_crosswalk.py downloads/tychonides.sqlite
python -m unittest tests.test_stellar_crosswalk
```

The script reads the database in read-only mode. It writes three CSVs and the complete standalone explorer under `docs/figures`. To compare a separate run use `--output DIRECTORY`. The optional browser test runs with `ATLAS_BROWSER=1` and Chromium. Reproduction checks the joins and numerical comparisons. The historical judgments remain open to review through the descriptions, neighboring entries and links to the original readings.
