# How much precision did Riccioli’s tables carry?

Describing every clear night’s arrangement of Jupiter’s moons would fill many pages, Riccioli says. Instead he gives rules for observing them and compares different authors’ periods, distances and motions. He recommends timing one conjunction with Jupiter to the next. Do the printed periods yield the rates alongside them?

**All four hourly rates attributed to Hodierna agree with the periods to half a printed increment. Only one of the four daily rates does.** For Marius, three daily rates meet the same test and none of the hourly rates do. Riccioli’s tables allow the reader to check individual columns without assuming one was calculated from another. [*Astronomia Reformata*, book X, chapter X, p. 371](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

[Printed precision](#what-counts-as-agreement) · [Wendelin’s fractions](#which-unit-did-wendelin-use) · [Disk readings](#what-did-the-telescope-measure) · [Jupiter’s diameter from a star](#how-many-diameters-did-jupiter-travel)

![Twenty resolved periods and twelve hourly comparisons. Shading shows half the final printed increment. Apparent crossing speed changes even at a constant orbital rate. Elongations from five authorities and two interpretations of Wendelin’s fractions appear below.](figures/satellite-rates-orbits.png)

## What counts as agreement?

For a period *P* in seconds, divide the 1,296,000 arcseconds in a full turn by *P*, then multiply by 3,600 for an hourly rate or 86,400 for a daily rate. The table gives **printed minus computed**, in arcseconds per indicated interval. Roman numerals follow Riccioli from the innermost to the outermost satellite. A bold difference is within half of the last displayed increment.

| Satellite | Galileo, hour | Marius, hour | Hodierna, hour | Marius, day | Hodierna, day |
| --- | ---: | ---: | ---: | ---: | ---: |
| I | +45.88 | −2.07 | **+0.23** | +10.42 | +1.46 |
| II | **−7.50** | −13.43 | **+0.31** | **−0.44** | +16.37 |
| III | **+25.12** | +52.61 | **+0.16** | **−0.39** | **−0.10** |
| IV | +46.12 | −12.64 | **+0.06** | **+0.03** | +1.51 |

Galileo’s first three hourly entries end at minutes and carry words of approximation. For those rates we compare to 30″. Other rates are expressed to seconds, except for a half-second in Hodierna’s hourly I and Marius’s daily IV. Their comparison threshold is 0.25″. This is a diagnostic for rounding to the nearest displayed increment. An author’s “about” supplies no numerical error bound.

The table takes the periods at face value. Allowing each period to vary by half its last numerical place changes just one result. Hodierna’s daily I can then agree within its display precision. Galileo’s periods all end at minutes with an approximation, even where the hourly rate reaches seconds. [Exact calculations and both tests](figures/satellite-rates-precision.csv)

The comparison can also be made without the period. Multiply the hourly rate by 24 and subtract from the daily rate. For I through IV the differences are +60″, +322″, −1,263″ and +303½″ for Marius, and −4″, +9″, −4″ and 0″ for Hodierna. For Marius III the daily column agrees closely with the period while the hourly column differs by over 52″ per hour. [All 24 period rows, with available rates and elongations](figures/satellite-rates-periods.csv)

### A full turn and an apparent crossing

The rates describe motion in the satellites’ **own orbital circles**. Riccioli separately describes faster passage near conjunction and slower passage near greatest elongation. To isolate that effect, view a uniform circular orbit edge-on. At phase *φ* from conjunction and greatest elongation *D*, the projected position is *D* sin *φ*. Its speed along the projected line is (2π*D* / *P*) cos *φ* with *P* now in hours. For Hodierna I, *D* is 3½ Jovian semidiameters. The model gives about 0.518 semidiameters per hour at conjunction and zero at greatest elongation. The illustration leaves out the inclinations Riccioli discusses. It assigns no modern satellite identity or sky position.

## Which unit did Wendelin use?

The four fractions attributed to Wendelin span the columns for parts of a day. The catalog retains the full period tuples without scalar values. Reading the fraction as part of a day or part of an hour gives the following elapsed times. Neither reading enters a test against printed rates, since his hourly and daily motions are absent.

| Satellite | Whole days and fraction | Hours if a day fraction | Hours if an hour fraction | Elongation in Jovian semidiameters |
| --- | --- | ---: | ---: | ---: |
| I | 1 and 769/1000 | 42.456 | 24.769 | 3 |
| II | 3 and 554/1000 | 85.296 | 72.554 | 5 |
| III | 7 and 164/1000 | 171.936 | 168.164 | 8 |
| IV | 16 and 756/1000 | 402.144 | 384.756 | 14 |

Riccioli attributes a relation between periodic times and distances to Wendelin. As a sensitivity test, take periods proportional to distance to the power 3/2 and use the elongations as distance proxies. Holding the first satellite fixed gives *Dᵢ = D₁(Pᵢ/P₁)²ᐟ³*. For IV the two interpretations yield 13.43 and 18.68 semidiameters. The first is nearer 14. This depends on the assumed law and proxy, so it cannot resolve the typography. Hevelius has periods but no elongations in this comparison. [Scaling for every authority with both quantities](figures/satellite-rates-scaling.csv) · [All 64 printed cells and authority labels](figures/satellite-rates-cells.csv)

## What did the telescope measure?

In book X, chapters II–VII, Riccioli puts projected images, visual comparisons and computed disk sizes on the same pages. The left panel shows **all 40 recorded angular diameters**, including the undated reports. Open diamonds show alternatives to individual readings. A dash in a date leaves a missing component open. The right panel groups numerical entries by their role on a logarithmic scale. A point can represent a bound or an alternative. The plotted count for historical inputs omits one unresolved expression for Saturn and two for Mercury, all retained in the [full 233-entry table](figures/satellite-rates-disks.csv). [*Astronomia Reformata*, pp. 355–359](https://books.arsastronomica.com/Giovanni_Battista_Riccioli_Astronomia_Reformata.pdf)

![All six Jupiter and 25 Venus readings are shown by observer and method alongside nine other planetary readings. A separate panel distinguishes 230 numerical values by role, including comparison inputs and reductions.](figures/satellite-rates-disks.png)

* **Jupiter.** The Innsbruck field estimates give 72″ and 88″, with 90″ as an alternative to the latter. Hevelius reports 60″ by comparison with the lunar Etna and scarcely 60″ against Mount Cragus. The latter gives April 12 without a year. Malvasia’s 51″ covers May and June 1662 together. His September estimate is 41″.
* **Venus.** For the 20 Jesuit estimates the volume does not allocate each row to Ingolstadt or Innsbruck. The February 11, 1619 entry gives 132″ or 120″. Scheiner’s projection gives 160″ on October 23, 1612 and one 120″ report covering October 27 and 29 and December 26. He calls the observation indistinct. Hevelius gives 46″ near morning quadrature and 82″ at the perigee of the epicycle. The 15⅓″ near conjunction toward apogee comes from Gassendi through Hortensius.
* **Saturn.** The two Hortensius reports in 1632 distinguish 36″ for the globe from 60″ including the appendages. Hevelius’s 39″36‴ in 1656 concerns the round disk. A third, ‴, equals 1/60 of an arcsecond.

For Venus the text describes measuring the interval between the horns in July 1649 and comparing with Jupiter. The 33½″ at apogee, 64.2″ at mean distance and 248″ at perigee are reductions. The later table also gives 165″ as a perigee alternative. Huygens’s 85″ is an upper bound. Grimaldi’s suggestion to exceed 120″ and approach 180″ expresses a proposed change. None adds another dated telescope reading. The sources lack a common phase, aperture and target feature from which to infer a shared resolving limit.

## How many diameters did Jupiter travel?

Riccioli and Grimaldi followed Jupiter past a star in Virgo on June 9–10, 1649. Each night supplies a distance from the star A to Jupiter’s center, B or C. They estimate AD perpendicular to the track as 4⅓ quarter-diameters, and take Jupiter’s motion as 160″. [The account and diagram, pp. 356–357](https://www.e-rara.ch/zut/content/titleinfo/141744)

![Jupiter’s two centers lie on either side of the perpendicular from the star. Using the printed path gives 45.71 arcseconds per diameter. Retaining both square roots gives 43.80 arcseconds, with further alternatives from the wording and from Mut.](figures/satellite-rates-triangles.png)

The printed calculation gives BD and CD as about 8 and 6 quarters, hence 14 quarters or 3½ diameters in all. That makes the diameter 160″ / 3½ = **45.71″**, printed as 46″. Using the triangle inputs AB = 9 and AC = 8 quarters directly gives BD = √(9² − (13/3)²) = 7.888 and CD = √(8² − (13/3)²) = 6.725. The implied diameter becomes **43.80″**.

The text also calls AC four diameters. Read literally as 16 quarters, this gives **27.48″**. The subsequent triangle uses eight quarters, so the alternative belongs beside the reconstruction. A separate letter from Vicenç Mut gives three diameters in 24 hours and cites Hortensius’s 48″. Applying Riccioli’s 160″ motion to Mut’s three diameters would give **53.33″**. Mut’s clock hours differ from the sunset convention in the first account. The shared motion is conditional.

A second check uses the scales Hortensius reports for 1632. One fifth of a 5′15″ star gap gives 63″. With a solar diameter of 34′ the two projections give 2,040″ × 4/130 and 2,040″ × 6/195, both **62.77″**. The two fractions are identical after cancellation. Their agreement does not test the adopted solar diameter. [Angular scales and triangle calculations](figures/satellite-rates-geometry.csv)

## Can Flamsteed’s clocks test a delay in the light?

A predicted revolution and a timed disappearance of a satellite are different quantities. In [Flamsteed’s first volume](sources.md#john-flamsteed), the catalog has 263 pendulum entries and 263 corrected times for Jupiter’s satellites. Pairing by the line of the printed table gives **258** matches. Only 75 of these explicitly give hours, minutes and seconds on both sides. Forty-seven also have a date context, representing 41 contexts. We do not silently carry hours through blank places. [Clock pairs and missing fields](figures/optical/greenwich-clocks.csv) · [How to reproduce the selection](hevelius-angles.md#reproduction)

For the complete pairs the median absolute difference between corrected and pendulum times is **606 seconds**. This is the size of an applied adjustment. It measures neither the remaining uncertainty nor a light delay. The numerical time fields alone do not establish the satellite, immersion or emersion, shadow or disk crossing, and revolution number for every event. A run of clock readings can describe one phenomenon.

For a test, freeze the identifications from the prose and fix the time basis before comparing predictions. For one satellite and one kind of event, fit epoch plus revolution number times period. Compare it with a second prediction adding a coefficient times the changing observer–Jupiter distance in units of the mean solar distance. Over a short interval a linear change in distance is absorbed exactly by the epoch and period. Withhold observations on the other side of a reversal in the distance change. Check clock corrections separately, and give each event only one weight. A delay per unit of relative distance would still require an independent length or speed to set the physical scale.

For a solar eclipse, distinguish the instant light leaves the Sun, the later instant when a ray meets the Moon and the time it would have reached the observer. The missing rays are those intercepted along their path. A single eclipse does not independently time both ends of the Sun–Earth journey. [What the eclipse clocks can measure](equation-of-time.md)

## Reproduction

Run `python examples/satellite_rates.py downloads/tychonides.sqlite --plot` with the [catalog](../resources/catalog/README.md). The [script](../examples/satellite_rates.py) matches the printed satellite order and authority, linking *Sim. Mario* to *Mario* and the abbreviated and full spellings of Wendelin. Unprinted quantities stay empty. See the [planetary comparisons](planetary-checks.md) and [physical size calculations](body-sizes.md).
