# Measuring Mars by diurnal parallax, from Tycho to Flamsteed, 1582–1681

Could Mars come closer to Earth than the Sun? Tycho watched Mars against the same stars at different hours to find out. Almost a century later, John Flamsteed used the same change of viewpoint to ask how far away the Sun was. How does the answer change when we use Tycho’s measurements of refraction, his printed table or Flamsteed’s later one?

**Tycho’s readings can distinguish a shift of several arcminutes from a small one. They do not give a stable distance on the smaller scale.** At Greenwich, even the choice of which scale to read on the same sextant changes the inferred solar parallax from 21.0″ to 5.6″. Those are new calculations from the observations. Flamsteed’s own claim concerned another night at Derby.

[Compare the observations and change the corrections](figures/diurnal-mars.html) · [Every star interval](figures/diurnal-mars-intervals.csv) · [Results by campaign](figures/diurnal-mars-fits.csv)

The [optical distance program](optical-program.md) follows the instrument and geometry questions further. On γ Leonis the [changing gap between the two scales](optical-scale.md#what-changes-through-the-night) accounts for the full 50.9″ disagreement in overnight change.

## What did Flamsteed claim?

In his [letter of November 16, 1672](https://doi.org/10.1098/rstl.1672.0056), Flamsteed reported that the parallax of Mars fell below 30″ and put the Sun’s at **no more than 10″**. A smaller solar parallax means a more distant Sun. A value of 8.79″ therefore satisfies his limit. In his [later account, pp. 32–33](https://www.e-rara.ch/download/pdf/13662665.pdf#page=31), he recalled **25″ for Mars**, equal to its apparent diameter, and repeated the solar limit. He left the attainable precision open to question.

Francis Baily’s note on p. 32 identifies the observations after Flamsteed’s return from Towneley with [*Historia Coelestis Britannica*, I, p. 16](flamsteed-parallax.md#towneley-and-derby-in-1672). On September 26 at Derby the journal allows 15″ from the far limb to the center, corresponding to a 30″ disk. The retrospective diameter and the journal allowance differ. Both printed star labels occur in both ranges of measured distance. Assigning them by the size of the angles could create the displacement we are trying to measure. The Derby report therefore stands apart from the Greenwich fits.

There is another step between the two parallaxes. If Mars is a fraction *r* of the Sun’s mean distance away, its horizontal parallax multiplied by *r* gives the solar parallax to first order. Taking 25″ literally requires *r* at most 0.40 for a solar result at most 10″. At nominal midnight on the Derby night, [Longomontanus’s theory](longomontanus-mars.md#the-theory-as-he-prints-it) gives 0.4503. With that proportion, 25″ implies 11.26″. The 10″ and 8.79″ trials instead predict 22.21″ and 19.52″ for Mars. The letter’s bound on Mars allows both. We cannot infer which proportion or rounding Flamsteed used from these statements alone.

## Does the test require a moving Earth?

Flamsteed accepted a moving Earth. In his [account of the equation of time, p. 23](https://www.e-rara.ch/download/pdf/13662665.pdf#page=22), he described Earth’s orbit about the Sun. On [p. 27](https://www.e-rara.ch/download/pdf/13662665.pdf#page=26) he assumed that Earth turns uniformly on its axis. He later attributed a seasonal change in the position of the pole star to [the annual orbit, p. 58](https://www.e-rara.ch/download/pdf/13662665.pdf#page=57). That last argument concerns a different experiment.

Diurnal parallax depends on the angle between the observer’s local vertical and the line from Earth’s center to Mars. As Mars rises and sets, that angle changes. One can describe the change with a turning Earth or with the daily circuit of the sky about a stationary Earth. Given the same relative directions and distances, the two descriptions give the same measured separations. The overnight test alone cannot decide which body moves.

Here the Sun goes around Earth and Mars goes around the Sun in the geometry of the *Astronomia Danica*. Longomontanus himself explains why interchanging the ends of the annual radius gives the same triangle (pp. 381–382). The calculation uses historical star positions and planetary tables throughout. It takes no range measurements or modern planetary ephemeris as inputs. The solar parallax is free to vary. The comparison with 8.79″ is a trial.

## Why did Tycho expect a clear answer?

Tycho’s [December 26, 1582 worksheet](mars-parallax-worksheets.md#december-2627-1582) put Mars at 0.6313 of the mean Sun distance. Using 1,142 Earth radii for the Sun placed Mars at 721. The predicted horizontal parallax was about **286″ for Mars against 181″ for the Sun**. In his 1588 letter to Peucer, Tycho credited his instruments with measurements to 15″ or 30″ (*Opera Omnia* VII, p. 129). A difference of 105″ looked accessible. [His instrument checks](tycho-mars.md#how-tycho-judged-a-measurement) show how he judged individual sights. Keep exactly his proportion and try a solar parallax of 8.79″. The expected Mars parallax becomes 13.9″ and the difference only **5.1″**, before projection onto a particular star distance. [How the adopted scale enters](distance-scale.md#the-same-proportion-on-three-scales)

Tycho’s conclusion changed. In 1584 he placed Mars beyond the Sun even at opposition. In 1588 he placed it nearer, as both his own system and Copernicus’s allowed. [Ann Blair compares the letters on pp. 365–366](https://dash.harvard.edu/server/api/core/bitstreams/7312037c-7b4b-6bd4-e053-0100007fdf3b/content#page=12). Historians have suggested several reasons, including the treatment of [refraction in 1587](https://astronomy.edwardworthlibrary.ie/astronomy-and-astronomers/the-brahe-system/). In a [new calculation of the 1587 observations](refraction-parallax.md#what-changed-in-1587), giving Mars extra refraction reverses which trial fits better. The session uncertainty is larger than the difference between trials. The calculation cannot establish why he changed his mind.

There is a check that needs no tabulated motion for Mars. Estimate its motion from neighboring nights in Tycho’s own log. [The 152 distances of 1582–83](mars-parallax-1583.md#from-the-log-alone) then give a **Mars** parallax of −37″ with a 48″ session error. This is a separate selection and quantity from the solar estimates below.

## Reading both campaigns the same way

Take the morning distance of Mars from one star minus its evening distance. Subtract the planet’s motion relative to the star and the change in the effect of the air on their separation. What remains is the displacement to compare with parallax. A constant error in the star distance cancels. A change in the instrument between evening and morning survives.

For γ Leonis on January 14, 1679, the screw gives a change of +564.90″. The calculated motion is +513.40″ and refraction contributes +4.03″. That leaves **+47.47″**. On the same settings the engraved diagonals give +514.00″ and leave **−3.43″**. The 50.90″ gap can be read directly from the two changes before making any assumption about planetary motion. [Inspect the screw](figures/diurnal-mars.html?sample=screw_arc) · [Inspect the diagonals](figures/diurnal-mars.html?sample=diagonal)

The table gives **fitted solar horizontal parallax** in arcseconds. Each column applies one refraction rule to Mars and to the comparison star. Negative values mean the net fitted change runs opposite to the expected direction. They provide no physical distance.

| Observations | Nights | Star intervals | No refraction | Tycho’s star table | Flamsteed’s table | Bennett’s formula |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Uraniborg, 1582–83](figures/diurnal-mars.html?sample=1582-83) | 8 | 17 | −39.5 | −31.4 | −22.6 | −22.2 |
| [Uraniborg, 1587](figures/diurnal-mars.html?sample=1587) | 2 | 4 | −46.9 | −49.6 | −61.8 | −58.4 |
| Greenwich, screw, 1679 and 1681 | 2 | 6 | +18.9 | +42.1 | +21.0 | +21.9 |
| Greenwich, diagonals, same settings | 2 | 6 | +3.6 | +26.7 | +5.6 | +6.5 |

Flamsteed favored short arcs and stars for which refraction would largely cancel. Even so, the later table changes each Greenwich fit by about **21″** compared with Tycho’s. Changing the least radius of the annual orb from the value Longomontanus directs to the one he derives moves these four fits by only **1.5″ to 1.9″** with Flamsteed’s table. This tests two variants of one planetary theory. It cannot measure the full error in Mars’s motion.

The choice of nights matters too. With Flamsteed’s table the 1582–83 result moves from −22.6″ to +20.5″ if January 18 is left out. In 1587, the two nights separately imply −206.0″ and +26.7″. Adding the [eleven screw readings of December 1676](figures/diurnal-mars.html?sample=all) moves Greenwich’s screw fit from 21.0″ to 32.1″. That night lacks matching diagonals. [Leave out each night in turn](figures/diurnal-mars-omissions.csv)

The [extended refraction test](refraction-parallax.md#apply-the-same-tests-to-flamsteed) also uses Tycho’s original Spica observations and the log’s separate table, then tries assigning different corrections to the planet and the stars.

The [six Greenwich changes on each scale](mars-sessions.md#what-would-flamsteed-have-seen) also allow a direct prediction without fitting a parallax. With Flamsteed’s refraction rule, the screw gives 204.4″ RMS error at 1,150 Earth radii for the Sun and 19.5″ at 23,000. The diagonals give 225.4″ and 26.8″. The test depends on the motion in the Danish tables. Both readings share the same pointings.

The evening and morning corrections can each be large and still leave the overnight change untouched. For the star marked *n* in the January 1679 summary the calculators added 10″ twice. For Regulus they added 40″ and 15″, reducing the overnight change by 25″. [Compare the printed reductions with the later table](refraction-checks.md#what-did-flamsteeds-calculators-change). The summary uses its own hours and is kept separate from the individual settings here.

## Could the more distant observations be mistaken?

Yes. A more distant Mars gives less parallax, and a star at an unfavorable angle shows only part of the shift. The annual-orb calculation places Mars at about 0.45 of the Sun’s mean distance at Derby and 0.69 on each of the paired Greenwich nights. An error of several arcseconds matters more in those later comparisons.

How much would the readings change if the Sun were farther away? Each entry below is the root mean square difference in **Mars–star separation changes**, in arcseconds, using Flamsteed’s table. Smaller values indicate closer agreement for those intervals. The final column uses Tycho’s adopted mean distance of 1,150 Earth radii.

| Sample | No parallax | Sun at 8.79″ | Sun at 10″ | Sun at 179.36″ |
| --- | ---: | ---: | ---: | ---: |
| Uraniborg, 1582–83 | 91.0 | 93.8 | 94.3 | 228.6 |
| Uraniborg, 1587 | 137.7 | 142.1 | 142.7 | 275.5 |
| Greenwich, paired screw | 29.5 | 19.6 | 18.4 | 204.7 |
| Greenwich, paired diagonals | 27.4 | 26.8 | 27.0 | 225.8 |

For the paired Greenwich observations, changing 8.79″ to 10″ moves any single predicted separation change by **at most 2.08″**. The screw favors 10″ slightly and the diagonals favor 8.79″ slightly. Both sets come from the same 30 pointings. The observations distinguish the old, much larger parallax more readily than they distinguish the two small values. They leave room for a sound upper estimate at Derby and substantial errors at Greenwich. They cannot establish an exact solar distance or assign a percentage of the improvement to telescopic sights alone.

## Calculation and limits

- **Selection.** Use the [1582–83 distances](../examples/mars-parallax-1583-readings.csv), the [two additional stars](../examples/mars-parallax-1583-extension.csv) marked for parallax and the [1587 distances](../examples/mars-parallax-readings.csv). For each star and night take the first and last sessions only when one lies wholly before apparent midnight and the other wholly after. This retains 92 of 117 and 32 of 48 readings. The [1587 Regulus session](mars-parallax-1587.md#pairs-of-sessions) straddles midnight. Splitting it would change the test. Use [Flamsteed’s timed settings](../examples/flamsteed-inputs.csv) with the same [clock and star conventions](flamsteed-parallax.md#calculation-and-limits) as the Greenwich study. Keep the 1676 screw-only night separate in the matched comparison.
- **Geometry.** Dates are Julian. Count apparent time from local noon, adding 12.6967° of longitude in time to take Greenwich clocks to the meridian of the tables. Use the local apparent hour and the theory’s Sun to orient the zenith. Latitudes are 55°54′28.3″ at Uraniborg and 51°28.6′ at Greenwich. Advance [Tycho’s star places](../examples/stellar-catalog-places.csv) by 51″ per year from the end of 1600. HIP numbers identify the stars. Use the [Danish theory’s projected distance](mars-scale-geometry.md) divided by 0.65495 for *r*. Extending those tables to the Greenwich dates is a trial. The observers did not leave a common reduction.
- **Atmosphere.** Treat the printed zenith distances on [p. 396](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=470) as apparent, interpolate linearly and iterate the apparent altitude four times. The heading dates the table to **1698**. Its application here is retrospective. [Two queried digits](edition-findings.md#flamsteed) are recorded separately in the [table with catalog identifiers](../examples/flamsteed-refraction.csv). The alternatives are [Tycho’s fixed-star table](refraction-tables.md), Bennett’s formula at 1,010 hPa and 10 °C, and a calculation without refraction.
- **Fit.** For each setting shift Mars from the geocenter to the observing site on a spherical Earth using a trial Mars parallax of 1″ divided by *r*. Compute the change in refracted separation. Average within each session before differencing. Call this signed response per arcsecond of solar parallax *x*, and the measured remainder *y*. The fit is Σ(*xy*) / Σ(*x*²) with equal weight per star interval. A trial *P* predicts *Px* to first order. The interval CSV calls *x* `signal`, the mean of 1/*r* `reference`, and *y* `remainder`. Its `settings` list gives evening IDs followed by morning IDs. Omission ranges measure sensitivity to shared nights. Two or three nights give too little evidence for a reliable confidence interval.

Run `python examples/diurnal_mars.py docs/figures` offline. Append `--catalog downloads/tychonides.sqlite` to check the 186 table entries against [catalog 1.4.15](../resources/catalog/README.md#download). The [calculation](../examples/diurnal_mars.py) uses the historical theory for both campaigns. The separate [Greenwich study](flamsteed-parallax.md) uses a modern ephemeris and estimates Mars’s parallax night by night.
