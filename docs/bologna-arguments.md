# The remaining minute at San Petronio

For noon on March 23, 1656, Riccioli prints the Sun’s observed longitude as Aries 3°33′16″ and the prediction as **3°33′49″**. His difference of +33″ follows from the two entries. The question is how he obtained the prediction. Applying his two forms of the solar equation leaves the result **70.9″ short in the circular form and 57.6″ short in the elliptical form**. The choice between the two prescribed clock tables changes either answer by less than 0.05″. [Original comparison of ten noons](san-petronio.md) · [Printed summary, p. 62](https://www.e-rara.ch/zut/content/pageview/141839)

## Which calculation survives?

The search covered the two supplied parts of [*Almagestum Novum*](data-sources.md) and [*Astronomia Reformata*](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/). We checked the year, date, two longitudes, gnomon readings, neighboring dates and instructions for the clock and solar tables. No step-by-step prediction for this noon was located in those works. The *Almagestum* precedes the observation. Its eclipse predictions for 1656 concern other dates. In the *Reformata*, the number 3°33′49″ also occurs among the planetary corrections in Table 95, with a different subject and argument.

- **I.III §88, p. 14** gives the observation and uses the solar motion since March 19 to time the equinox. The four-day motion of 3°57′40″ follows from the March 19 shortfall of 24′24″ and the March 23 observation.
- **I.VIII, p. 27** repeats the [observation](https://www.e-rara.ch/zut/content/pageview/141804). The center at 43°05′19″ from the zenith and pole height 44°30′20″ imply a northern declination of 1°25′01″, as printed there. Chapter III gives 1°35′00″. With obliquity 23°30′20″ the two declinations give 3°33′16.6″ and 3°58′21.2″ respectively. Both chapters print the same observed 3°33′16″. [Both reductions and catalog IDs](figures/bologna-arguments-observed.csv)
- **I.XVI §6, p. 62** supplies the prediction. Precept 55 gives a worked example for September 23, 1661. We use its sequence of operations for the 1656 date.

## Reconstructing the steps

Use the Gregorian epoch at the end of 1600, 55 completed years, two completed months in a leap year, and the March 23 day entry. Calculate the clock correction at the predicted place, repeating until stable to a second of time. The [full method](san-petronio.md#from-the-clock-to-the-suns-longitude) describes the registers. The observed longitude never enters this calculation.

| Operation | Circular | Elliptical |
|---|---:|---:|
| Mean Sun before changing the clock | 1°34′04.58″ | 1°34′04.58″ |
| Table 13, equal minus apparent time | +2m 54s | +2m 53s |
| Table 36, angular motion in this time | +7.15″ | +7.11″ |
| Mean Sun after the change | 1°34′11.73″ | 1°34′11.69″ |
| Apogee from Aries | 98°36′12″ | 98°36′12″ |
| Mean Sun minus apogee, adding one turn | 262°57′59.73″ | 262°57′59.69″ |
| Table 38, equation to add | 1°58′26.37″ | 1°58′39.67″ |
| Result from Aries | 3°32′38.10″ | 3°32′51.35″ |

The anomaly lies in the second half of the circle. Reading the table from the opposite edge gives an argument of 97.0334°. Interpolate between 97° and 98°. Their equations are 7,107″ and 7,088″ in the circular column, 7,120″ and 7,110″ in the elliptical column. The calculation keeps fractions until the end.

![Calculation minus printed prediction for all ten noons, then eight choices for March 23. The March 23 differences remain negative under each test.](figures/bologna-arguments.png)

## Could a different entry explain it?

Precept 16 allows the 1736 almanac alone for this period as well as interpolation between the two years. The trials also use perpetual Table 12. Across all ten dates and both solar forms, switching from the interpolated almanacs to either of those choices changes a prediction by at most 0.05″. Rounding the clock to the nearest minute changes it by at most 1.20″.

The other trials deliberately vary a single step. On March 23 omitting the adjustment moves the circular result back 7.18″. Reversing the sign moves it back 14.37″. Taking either whole degree of the anomaly instead of interpolating changes it by +0.63″ or −18.37″. Substituting the common-year register moves it back 3,568″, outside the scale of the plot. [All trials and solar table identifiers](figures/bologna-arguments.csv)

At the reconstructed local rates, the remaining gaps correspond to **an additional 28m37s of clock time** for the circular calculation and **23m20s** for the elliptical calculation. These estimates divide the angular gaps by the motion per second, evaluated over a two-minute interval around the calculated clock. They measure the size of the discrepancy. There is no evidence here of such a clock adjustment.

The neighboring predictions help locate the change. From March 19 to 21, the printed motion is 7,138″, against 7,133.4″ in the circular calculation. From March 21 to 23 it is 7,193″ against 7,132.6″. A constant offset applied to the three longitudes would cancel from both intervals. Identifying the actual step behind the second difference still requires an intermediate calculation for this date.

## Reproduce

Run the [trials](../examples/bologna_arguments.py) with the released catalog. They reuse the [noon calculation](../examples/bologna_noons.py) and the [clock tables](riccioli-almanacs.md). The [tests](../tests/test_bologna_arguments.py) check both observational passages, all twenty reference predictions and the direction of the changes.

```sh
python examples/bologna_arguments.py downloads/tychonides.sqlite
python -m unittest tests.test_bologna_arguments
```
