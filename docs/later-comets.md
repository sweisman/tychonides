# The comets of 1580, 1585, and 1590

How closely do the places that Tycho's observers derived from stellar distances and declinations follow the paths they describe? For 1585 we can compare two answers from the same log. It gives a daily ephemeris constructed from the comet's motion and inclination, then places at two or three hours on individual nights. Both series appear in *Opera Omnia* XIII. [The observing log](https://archive.org/details/operaomniaedidit13brahuoft)

**The 1585 log gives 29 midnight places and 22 places at stated hours on just nine dates.** The midnight sequence is a calculation. Its smoothness tells us about the construction of the table as well as the comet’s path.

## How to read the comparison

Each distance is an angle on the sky. The orbit column uses a later orbit solution. Local interpolation uses neighboring places in the series. The root mean square (RMS) gives extra weight to larger differences.

| Comet and series | Places | Dates | Median distance from orbit | RMS distance from orbit | RMS distance from local interpolation |
|---|---:|---:|---:|---:|---:|
| 1580, brass-globe reductions, pp. 330–331 | 29 | 16 | 16.0′ | 21.7′ | 14.8′ (22 places) |
| 1585, midnight ephemeris, p. 370 | 29 | 29 | 2.8′ | 4.3′ | 0.75′ (25 places) |
| 1585, reductions at stated hours, pp. 370–371 | 22 | 9 | 2.1′ | 2.5′ | 2.5′ (13 places) |
| 1590, places for nine hours after noon, p. 387 | 12 | 12 | 6.2′ | 6.1′ | 3.0′ (8 places) |

The selections include every complete place in these summary tables. For 1580 the log directs the reader to subtract 17′ of longitude because its brass globe carries star places for 1600. The study applies that correction once and retains the original in the input. The December 13 row uses morning time as specified in the clock table. Midnight for the 1585 ephemeris closes the named observing date. For 1590 the entries share a fixed hour even where the individual observations fell at other hours. The tables include calculated and interpolated places. Their smoothness therefore includes the effect of their construction.

The orbit comparison uses the geocentric apparent ecliptic coordinates of date from JPL Horizons, with the orbit solution for each apparition. Times are Julian-calendar local hours converted to UT with Uraniborg’s longitude. Apparent and mean solar time are treated alike. The second comparison uses only the historical table. For each date it withholds all its places and interpolates three-dimensional directions from the means on the preceding two and following two available dates. The first and last two dates have no such bracket. A long gap can contribute real curvature as well as observational scatter. The table reports great-circle separations and weights each place equally. [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) · [Row-level differences](figures/later-comets.csv)

All three orbit solutions draw on Tycho's records. Schjellerup used Tycho's original observations of C/1580 T1, Peters and Sawitsch used the original Hven observations of C/1585 T1, and Hind re-reduced the stellar distances and declinations for C/1590 E1. JPL lists 10, 28, and 32 input observations respectively. Their agreement with these tables measures consistency with a subsequent reduction of overlapping evidence. Other observers and alternative solutions have different dependencies. [Schjellerup’s study](https://file.iflora.cn/fastdfs/group2/M00/65/09/wKhno12H_PSAG7lgAX6cZuGlLtw988.pdf) · [Peters and Sawitsch](https://doi.org/10.1002/asna.18490291402) · [Hind](https://scixplorer.org/abs/1846MNRAS...7..168H/abstract) · [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)

## Reproduce the comparison

Run `python examples/later_comets.py` for the summaries or add `--output differences.csv` for all places. The option `--select downloads/tychonides.sqlite` rebuilds the source table from the reviewed catalog entries. The same script computes the two later apparitions observed by Longomontanus. [Historical places and catalog identifiers](../examples/later-comet-places.csv) · [Cached orbit positions](../examples/later-comet-ephemeris.csv) · [Analysis](../examples/later_comets.py) · [Longomontanus’s comets](longomontanus-comets.md)
