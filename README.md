# Tychonides

<p align="center">
  <img src="assets/tychonides-logo.png" alt="Tychonides logo: Mars tracing a retrograde loop against the stars within a golden astronomical instrument." width="160">
</p>

_Finishing what Tycho Brahe started._

**Reopen the observations that transformed astronomy.**

Against the background stars, Mars slows, reverses direction, and resumes its course.
An astronomical model must explain that whole path and its timing. Tycho Brahe’s
measurements made the problem precise. Kepler used them to develop his account of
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

Release 1.4.15 contains **1,422,057 quantities** from Tycho’s four observing logs, 50 other historical works and volumes, and modern optical observations. It adds [Flamsteed’s Greenwich measurements](docs/flamsteed-parallax.md) and revises [Longomontanus’s tables](docs/catalog-record-audits.md#danica-and-the-new-translation). Download the SQLite database to follow relationships between readings or the CSV for one row per quantity. [Catalog](resources/catalog/) · [Search the catalog](resources/catalog/search.html) · [Sources and coverage](docs/data-sources.md)

### Explore the studies

Could Greenwich and Paris detect [annual stellar aberration in 1859](docs/annual-motion-1859.md) without assuming it when setting their clocks? Follow Spica through the reductions and see what changes when observers measure the separation between two stars.

Open the [observation atlas](docs/atlas.html) to follow a comet, turn the wheel of Ursus or inspect a star catalog entry by entry. The [Mars](docs/mars-explorer.html?view=parallax) and [Venus](docs/venus-explorer.html) explorers let you change assumptions about instruments and refraction.

Why did two observers disagree about [the tilt of the ecliptic](docs/observing-checks.md)? How did Tycho describe [the fading star of 1572](docs/sky-research.md#a-visual-history-of-the-star-of-1572)? How much could a small change of scale alter [a modern distance to Mars](docs/modern-research.md)?

Where did Tycho’s [distance of the Sun](docs/distance-scale.md) come from? What parallax of Mars do [his own readings give without a modern ephemeris](docs/mars-parallax-1583.md#from-the-log-alone), and how much of a planet’s theory [depends on the size of the system](docs/mars-scale-geometry.md)?

[Studies by question](docs/studies.md) · [Figures and explorers](docs/visualizations.md) · [Findings from 51 questions](docs/research-opportunities.md) · [Project status](docs/status.md)

## Quick start

The [catalog quick start](resources/catalog/README.md#quick-start) shows how to download the verified database and find three lunar diameter readings on one printed page.

## Check a reading

Each historical reading cites its work and, where established, its printed page. Wayne Pafko independently transcribed Mars records from the same logs. Of his **923 workbook rows**, **906** agree in unsigned magnitude, including **125** with matching hemisphere. Sixteen differ and one is incomplete. **685** rows received no source check, and the workbook informed parser development. These counts apply to the workbook comparison. [Reconciliation and limits](docs/pafko-validation-status.md) · [Verification workflow](docs/data-workflow.md#what-verification-checks)

## Why Tychonides?

_Tychonides_ means “son of Tycho.” At Stjerneborg, Tycho placed a figure of
that name after Copernicus and himself. Its verse addresses Tycho as father and
asks to carry on his work. Accounts differ on whether the figure represented
his son or a future heir. In the _Mechanica_, Tycho invites future astronomers
to adapt and improve his work. [Tycho’s account, pp. 279–280](https://books.arsastronomica.com/Tycho_Brahe_Epistolarum_Astronomicarum_Libri.pdf#page=279) · [Ann Blair](https://dash.harvard.edu/bitstreams/7312037c-7b4b-6bd4-e053-0100007fdf3b/download) · [J. L. E. Dreyer](https://en.wikisource.org/wiki/Page:Tycho_brahe.djvu/130) · [_Mechanica_, p. 144](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Mechanica.pdf#page=144)

An [Ars Astronomica](https://arsastronomica.com/) project. [Code license](LICENSE) · [Data license and source terms](DATA_LICENSE.md)
