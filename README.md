# Tychonides

<p align="center">
  <img src="assets/tychonides-logo.png" alt="Tychonides logo: Mars tracing a retrograde loop against the stars within a golden astronomical instrument." width="160">
</p>

_Finishing what Tycho Brahe started._

**Reopen the observations that transformed astronomy.**

Against the background stars, Mars slows, reverses direction, and resumes its course.
An astronomical model must explain that whole path and its timing. Tycho Brahe’s
measurements made the problem precise; Kepler used them to develop his account of
planetary motion.

Tychonides returns to the recorded evidence, bringing historical angles, clock
readings, observing notes and calculations together with modern optical
observations in one source-linked catalog. Tycho Brahe’s observations anchor a
growing collection spanning many authors, works and observing programs, with planets, the Sun and
Moon, comets and stars all contributing to the investigation.

The first question is what the observations show about the claims Tycho and
other astronomers made from them. Each study starts with the author's question,
returns to the recorded measurements, and reconstructs the calculation where
the evidence permits. A study may also compare those same observations with
the predictions of the modern heliocentric model. We report the differences,
their uncertainty, and the assumptions behind them without passing judgment
on the astronomers or their models.

Tycho’s [comet observations of 1577](docs/comet-1577.md) show how this works.
He measured the comet from the same star five times in one evening. It moved
12′ closer. How much of that change was the comet’s own motion, and how much
could the observer’s changing position on Earth explain? The study repeats
his calculation with both daily motions printed in the log.

Longomontanus says he carried a change in the Sun’s longitude into Tycho’s
star catalog. Comparing the books entry by entry shows that 726 of 755
comparable longitudes decrease by either 1′ or 1½′.
[Longomontanus’s 778 stars](docs/longomontanus-stars.md)

## Available now

The catalog brings together Tycho’s four observing logs, seven other historical
books, and modern optical observations. Release 1.4.8 contains **711,480 quantities**.
The SQLite download preserves the relationships among them. The CSV gives one
row per quantity, with its source expression, interpretation, and units.
[Search the catalog](resources/catalog/search.html) · [Explore Mars, 1580–1600](docs/mars-explorer.html) · [Download the catalog](resources/catalog/README.md#download) · [Sources and coverage](docs/data-sources.md)

In the Mars explorer, follow four orbital constructions through the same night in 1595, compare predictions with one opposition withheld, or step through Tycho’s star distances to see how Earth’s rotation changes the direction of Mars from Uraniborg. [Orbital geometry](docs/mars-explorer.html?view=sky&geometry=native) · [Withheld oppositions](docs/mars-explorer.html?view=oppositions&model=withheld&quantity=difference) · [Diurnal parallax geometry](docs/mars-explorer.html?view=diurnal) · [Recorded star distances](docs/mars-explorer.html?view=parallax)

### Explore the studies

| Historical question                                                                  | What you can follow                                                                                                                              |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| [How did Tycho obtain 51″ of annual precession?](docs/precession.md)                 | Reconstruct the rate from his comparisons of Spica and Regulus with earlier observations, then compare it with the rate calculated for his time. |
| [Where did Longomontanus’s tables put the planets?](docs/longomontanus-planets.md)   | Run his theories of Saturn, Jupiter, Venus, and Mercury from their printed epochs and compare them with 404 coordinates in the logs.             |
| [How wide did the Moon appear during an eclipse?](docs/lunar-diameter.md)            | Follow two measurements of the Moon during the same eclipse, 25′ with a sextant and 29′ with a radius, back to the same printed page.            |
| [Which lunar predictions share an observing hour?](docs/lunar-predictions.md)        | Follow the local and reduced hours Tycho gives beside his lunar positions.                                                                       |
| [Which night did the observers mean at the 1600 Mars opposition?](docs/mars-1600.md) | Read the same event in two calendars, then compare the recorded longitudes.                                                                      |
| [How much of Mars’s overnight shift did Tycho attribute to parallax?](docs/mars-parallax-worksheets.md) | Reconstruct the December and January worksheets, then compare the shifts and scatter across [36 same-star intervals](docs/mars-explorer.html?view=intervals). |
| [Could Tycho see Venus shift as it descended?](docs/venus-explorer.html) | Explore seven pairs from Tycho’s recap, then follow [four more afternoons](docs/venus-four-nights-1590.md) and the [fixed-star checks](docs/venus-stellar-calibration-1590.md) in his observing logs. |

The studies give their source selections, calculations, and uncertainties.
The research program collects the nine new studies and nine extensions, and
the status page records what remains open.
[All studies](docs/studies.md) · [Research program](docs/research-plan.md#new-studies) · [Project status](docs/status.md) · [Astronomical terms](docs/plain-language.md)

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

## Check a reading

Each historical reading cites its work and, where established, its printed
page. The catalog keeps measured angles, reductions, adopted values, and table
predictions under separate roles. Historical clock readings retain their own
conventions. Each study explains how it gets from a printed hour to an instant
used for comparison. [Editions and printed witnesses](docs/sources.md) · [Data dictionary](docs/catalog-data-dictionary.md)

Wayne Pafko independently transcribed Mars records from the same printed logs.
All **923 workbook rows** are linked to source entries. The unsigned magnitudes
agree in **906** cases, including **125** with matching hemisphere. Sixteen
values differ and one is incomplete. **685** rows received no source check.
The workbook also informed parser development. These figures describe the
workbook comparison. The full catalog has no numerical accuracy estimate. [Pafko’s workbook and project](https://www.pafko.com/tycho/) · [Reconciliation and limits](docs/pafko-validation-status.md)

The release verifier checks the downloads and their agreement with the manifest.
The public worked example traces a source passage through extraction and
verification. A full rebuild of the historical catalog also requires the
unpublished review inputs. [Verification workflow](docs/data-workflow.md) · [Worked example](docs/worked-example.md) · [Documentation index](docs/README.md)

## Why Tychonides?

_Tychonides_ means “son of Tycho.” At Stjerneborg, Tycho placed a figure of
that name after Copernicus and himself. Its verse addresses Tycho as father and
asks to carry on his work. Accounts differ on whether the figure represented
his son or a future heir. In the _Mechanica_, Tycho invites future astronomers
to adapt and improve his work. [Tycho’s account, pp. 279–280](https://books.arsastronomica.com/Tycho_Brahe_Epistolarum_Astronomicarum_Libri.pdf#page=279) · [Ann Blair](https://dash.harvard.edu/bitstreams/7312037c-7b4b-6bd4-e053-0100007fdf3b/download) · [J. L. E. Dreyer](https://en.wikisource.org/wiki/Page:Tycho_brahe.djvu/130) · [_Mechanica_, p. 144](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Mechanica.pdf#page=144)

An [Ars Astronomica](https://arsastronomica.com/) project. [Code license](LICENSE) · [Data license and source terms](DATA_LICENSE.md)
