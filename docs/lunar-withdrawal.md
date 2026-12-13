# Did Mare Crisium turn back when Hevelius expected?

Riccioli says Hevelius’s table sometimes anticipates the greatest withdrawal of this lunar marking by a day or two. He also says a watcher can see little change for three or four days. Which day should a calculation predict?

**The answer depends on the gap being measured.** In the 38 published comparisons, allowing the lunar disk to tip north and south shifts the modeled extreme by a median of 1.19 days in absolute value. Measuring the gap as an angle on the sky instead of as a fraction of the disk moves the maximum earlier in every window, by a median of 0.71 day. The effect is comparable to the delay Riccioli discusses.

[Inspect the curves and register for any date](figures/withdrawal-curves.html) · [All timing comparisons](figures/withdrawal-dates.csv) · [Changes by day](figures/withdrawal-reports.csv)

## From a table of longitudes to a date

In [*Astronomia Reformata*](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) III, the account of Hevelius’s method preceding the table on pp. 173–176 gives the target longitude for *Palus Mæotis*, Riccioli’s *Mare Crisium*, at the beginning of the month. Hevelius allows proportional interpolation for finer work. Riccioli’s chapter XVI supplies [38 dated forecasts](figures/sky-limits.csv) for 1651–56. These include two in July 1652. The 1,212 monthly entries alone contain no event dates.

For each forecast, interpolate the tabulated target longitude between consecutive month starts. Independently calculate the Moon’s geocentric ecliptic longitude and locate its forward crossing of that moving target. The same rule yields one crossing within ten days on either side of every selected date. **27 of 38** fall within the named forecast day or pair of days. The crossings range from 0.09 to 1.46 days after midnight starting the first named day. This calculation uses a modern Moon and cannot reproduce every choice of historical ephemeris, time convention or interpolation.

An example illustrates why the written dates and table arguments remain separate. For October 1651 the monthly target is Taurus 14°45′ and for November 18°12′ in the same sign. Chapter XVI mentions the fifth degree of Taurus for October 29. Those figures differ. The interpolated target is crossed 0.52 day into October 29 in this model. That result cannot settle the discrepancy in the written longitude.

## What the eye could follow

In chapter XVI, 16 comparisons favor the forecast date and 21 favor a later extreme. July 30, 1652 has no paired judgment. The chart uses Gregorian dates and midnight boundaries in UT for comparison. The few forecast qualifications about noon stay in the data. No observing clock or meridian is supplied by this convention.

![All 38 forecasts with the reported day or lower bound and the separate maxima for longitude, relative gap and angular gap.](figures/withdrawal-comparison.png)

A gold line marks the named day or days. An arrow continues past the endpoint of the chart. For example, after February 10 means from the beginning of February 11 onward. “Not before” includes the named day. “Later” without a date starts after the forecast days. Favoring a date, or giving an approximate day, places the nominal comparison there. None of these conventions assigns an observation to an exact instant.

Using the modeled **fraction of disk radius** as the measure, 13 of the 37 maxima fall in the nominal intervals, and 22 are inside or within one day. The median distance outside is half a day, counting zero for an overlap. Using the **angular gap** gives 8 inside and 18 inside or within a day, with a median outside distance of 1.04 days. The one-sided reports permit late peaks without an upper limit. These counts describe compatibility under the conventions above.

Move every interval twelve hours earlier and the relative-gap count inside rises to 15. Move every interval twelve hours later and it falls to 10. The direction of this sensitivity matters when even the beginning of the day is uncertain.

### Three revealing dates

* **July 3, 1652.** The longitude-only peak falls 0.42 day into July 3. Allowing latitude puts the *Crisium* maximum three days before July 3. The opposite mark *Grimaldus*, which Riccioli actually cites, comes nearest the limb 0.21 day into July 3.
* **March 8, 1653.** The register describes *Crisium* still withdrawing slightly on the 10th, unchanged on the 11th and approaching on the 12th and 13th. The modeled relative maximum is 0.29 day into March 8, about 2.71 days before the start of the proposed 11th.
* **July 29, 1656.** The register has no change July 28–30, then renewed withdrawal July 31 and August 1. The modeled gap peaks near the beginning of July 29 and decreases by 1.04 and 1.29 percentage points of the disk radius over those last two days. Riccioli’s proposed limit after August 1 is the furthest of the 37 from this calculation.

For ten comparisons explicitly using *Grimaldus*, the median absolute interval between the nearest approach of that mark and greatest withdrawal of *Crisium* is 0.98 day. Five differ by at least a day. The two marks can tell different stories near the turn.

## Does the changing direction agree with the register?

The [chapter XIV selection](../examples/lunar_withdrawal_reports.csv) includes explicit statements about the two marks within five days either side of the first predicted date. It covers 35 of 38 forecasts. There are 148 dated statements in 101 groups. A statement covering several dates retains a common group number. Chapter XVI reuses this material, so the two chapters cannot be counted as independent observing series.

Compare each direction with the sign of the modeled change across the named day. For both marks increasing means farther from the limb. The comparison uses the actual feature named in the register.

| Feature | Same direction | Same for all three day boundaries | No appreciable change reported | Ambiguous wording |
| --- | ---: | ---: | ---: | ---: |
| Mare Crisium | 67 of 80 | 62 of 80 | 27 | 2 |
| Grimaldus | 24 of 26 | 23 of 26 | 13 | 0 |

Changing the boundary by ±12 hours leaves **85 of 106** directional comparisons in agreement in all three cases. The observer may have compared against an earlier view separated by several days. The calculation measures change across a single day. It provides a direction check without assigning times to those views.

The median absolute model change for *Crisium* is 0.56 percentage points on dates reported stationary and 0.54 on dates with a reported direction. For *Grimaldus* the corresponding values are 0.16 and 0.45. These differences give no general threshold for a detectable change. On July 14–15, 1655 the register combines indications of withdrawal and approach. Both dates remain outside the sign count.

## Projection and site limits

The calculation uses [Astronomy Engine 2.1.19](https://github.com/cosinekitty/astronomy/tree/v2.1.19/source/python) for the sub-Earth longitude and latitude on the Moon, geocentric ecliptic longitude, distance and apparent diameter. It represents the two areas by the adopted centers in the IAU/USGS Gazetteer, [Mare Crisium](https://planetarynames.wr.usgs.gov/Feature/3671) at 59.10° east, 16.18° north, and [Grimaldi](https://planetarynames.wr.usgs.gov/Feature/2252) at 68.36° west, 5.38° south. A point at the center represents an extended feature. An observer following the rim, or changing the point of comparison with illumination, could record a different turn.

Let ρ be the central angle between the chosen lunar point and the sub-Earth point. Let *s* be the apparent semidiameter. The several quantities in the [three-hour samples](figures/withdrawal-samples.csv) are deliberately distinct.

1. **Longitude alone** fixes the sub-Earth latitude at zero and uses the orthographic gap 1 − sin ρ in disk radii.
2. **Adding latitude** lets the viewing latitude vary while retaining that projection. The change in peak time ranges from 3.42 days earlier to 2.29 days later. This viewing angle includes the Moon’s axial orientation as well as its orbital latitude.
3. **Finite distance** gives the angular gap *g* = *s* − atan2(sin *s* sin ρ, 1 − sin *s* cos ρ). The relative gap *g* / *s* peaks within one hourly grid step of the orthographic maximum in every window. In contrast, *g* itself peaks 0.46 to 2.29 days earlier than the relative gap as apparent disk size changes.

For a site anywhere on Earth the viewing direction differs from the geocentric one by at most *p* = asin(6,378.137 km / distance). **Could parallax alone produce the full modeled excursion?** A fixed orientation with only site changes could vary ρ by at most twice the largest *p*, 1.98° to 2.05° across these windows. The modeled geocentric ranges are 4.93° to 17.41°. The register does not give a measured angular range against which to apply this distinction directly.

Timing is less restrictive. For the orthographic gap a possible peak must have ρ − *p* no greater than the smallest ρ + *p* anywhere in the same window. This allows a different terrestrial site at every step. It ignores illumination and visibility, so it deliberately overstates the available choices. **36 of 37** nominal intervals intersect this allowance. Only July 1656 misses it, by about a day. This is an outer bound for a continuously sampled curve. Sparse observing dates, the feature’s extent and uncertain calendar boundaries limit the inference. A single historical station cannot be reconstructed from the dates.

## Reproduction

The [script](../examples/lunar_withdrawal.py) reads the [downloaded SQLite catalog](../resources/catalog/README.md), the [chapter XVI comparisons](figures/sky-limits.csv) and the [chapter XIV selection](../examples/lunar_withdrawal_reports.csv). It follows each comparison’s monthly argument ID and searches a symmetric twenty-day window at one-hour steps. Linear interpolation locates longitude crossings. It reports maxima on the hourly grid and supplies every third sample for the explorer. Decimal days describe the model grid. They imply no corresponding resolution in the observations.

```sh
python examples/lunar_withdrawal.py downloads/tychonides.sqlite --plot
python -m unittest tests.test_lunar_withdrawal
```

Use the analysis dependencies for a fresh calculation and `--output DIRECTORY` for a separate copy. Tests of the saved samples need no ephemeris installation. The optional interactive checks use Chromium with `ATLAS_BROWSER=1`. The [independent control experiment](figures/sky-libration.html) lets the reader vary the site, latitude and distance separately.
