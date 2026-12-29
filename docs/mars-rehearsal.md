# Could the air or a camera disguise the shift of Mars?

[Tycho used stars at the height Mars had occupied](march-refraction.md#the-comparison-at-the-same-height) to check how much the air had bent its light. A camera can take that idea a step further. Photograph Mars and nearby stars **through the same air at the same moment**. Compare that photograph with one made at a second station.

**This is a simulation for February 2027.** No stations, weather, cameras or measured Mars positions enter the results. We try three possible shifts, including zero. A double prime (″) means an arcsecond, one 3,600th of a degree. Keep the sign of the shift throughout.

[Run the blind rehearsal](blind-mars.md) to see how a camera can pass the star checks while giving the wrong shift for a disk.

## How 130 arcseconds could look like seven

Take the [February 19 example](tycho-mars.md#what-should-two-cameras-see-in-february-2027). Apply Tycho’s adopted distance scale to Longomontanus’s theory. Place the stations half an Earth radius apart across the line of sight. Choose a deliberately difficult view with the center of the field only **13° above the horizon** at both stations. In this geometry each observer’s local vertical tilts toward a different side of the star field.

Before bending the rays, the two lines to Mars differ by 130.19″. Now apply Tycho’s stellar refraction table at both stations. If each telescope could read the direction of the planet against an independent set of axes, the difference would be just **6.97″**. That happens to be close to the **6.51″** expected before bending for a planet twenty times farther away.

But a photograph also records stars. Put 24 of them around Mars in a square half a degree wide. Use their images to measure the position of Mars in the same stellar grid at both sites. The answer returns to **130.19″**. Most of the air’s displacement moved the entire field. Fitting the stars also absorbed the part that changed steadily across the image.

![At 13° the separate Mars directions differ by 1.14″ to 45.81″ under four refraction rules. Fitting 24 stars recovers 130.19″ to 130.64″.](figures/optical/mars-rehearsal-air.svg)

Each row generates a fresh pair of images with one rule applied to both Mars and the stars. The Spica row uses [Tycho’s empirical bands](refraction-parallax.md#six-mornings-with-spica), and the last row uses Bennett’s formula for standard air. The dots and squares are two ways to read each pair of images.

## What would happen higher up?

Keep the same transverse separation and change the synthetic station positions. Use standard air at both sites. The first column gives the height of the field center. Each entry shows the difference along the baseline in arcseconds.

| Height | Near trial before air | Near trial, Mars alone | Near trial with stars | Far trial with stars | Zero trial with stars |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10° | 130.179 | −33.777 | 130.218 | 6.553 | +0.046 |
| 13° | 130.187 | +1.143 | 130.208 | 6.532 | +0.024 |
| 30° | 130.232 | +70.662 | 130.235 | 6.511 | +0.003 |
| 60° | 130.293 | +95.773 | 130.294 | 6.509 | +0.001 |

[All 120 trials](figures/optical/mars-rehearsal-air.csv) include no air, each historical rule, standard air, different weather at the two stations and a change in the bending of Mars alone.

The recovery depends on a grid of **exactly known star directions**, a centered target, ideal optics and smooth air. The extra digits let the calculations be checked. They tell us nothing about the precision of an actual camera. The separate [distorted camera trial](optical-baseline.md#can-a-camera-imitate-the-expected-shift) shows how errors can persist across the field.

**What if Mars and the stars bend differently?** Let Mars alone receive 1% more lift than the stars would at its height at both sites. That reduces the recovered near shift by 1.64″ at 10° and 0.35″ at 60°. This tests sensitivity to a difference such as color through a filter. The 1% is a trial value. The stars fit just as well in both runs, so good stellar residuals alone cannot rule out an error specific to the planet.

## Turn one camera around

At 30° give a target with zero parallax a center error of 6½ pixels along the first detector’s horizontal axis. Keep the 24 stars unchanged. Use one arcsecond per pixel at the center. Turn the detector and fit the stars afresh.

| Detector turn | Along the baseline | Across it |
| ---: | ---: | ---: |
| 0° | +6.506″ | −0.002″ |
| 90° | +0.005″ | −6.507″ |
| 180° | −6.499″ | +0.002″ |

The first photograph pair passes a sideways check and looks like the far trial. All three fits give the same 0.005″ typical error on stars left out of the calibration. **The planted error turns with the camera.** Compare this with an error tied to the illuminated side of the disk, which can stay in the same sky direction when the camera turns. Measure the limbs and the brightness center separately.

[All 36 detector trials](figures/optical/mars-rehearsal-detector.csv) include an intentionally extreme 124-pixel offset. At 0° this turns a 6.51″ input into 130.56″. At 180° it turns a 130.23″ input into 6.19″. These are stress tests. They do not establish that a real camera could misplace a fitted limb by that amount.

## How big an error should we look for?

For planning, multiply horizontal parallax by the projected baseline in Earth radii. The half-radius approximation gives 130.15″ and 6.51″. The table above uses the actual lines from the synthetic stations, which accounts for the small differences. [Other baselines and error sizes](figures/optical/mars-rehearsal-errors.csv)

- **Center or exposure alignment.** A change of 123.64″ would swap the two distance predictions. It takes 61.82″ per station if the errors are equal and opposite. Just 3.25″ each could turn zero into the smaller signal. Divide these angles by the measured arcseconds per pixel to check an image. Compare unsaturated short exposures with bracketing stellar exposures.
- **Scale and projection.** Turning 6.51″ into 130.15″ by angular calibration alone takes about a twentyfold scale error. Keeping the angle correct but using 0.025 Earth radius instead of the actual 0.5 would similarly inflate the inferred parallax. A wrong direction for the baseline can project 130″ down to 6½″, but would leave about 130″ across it. A reversed station order on only one side of the calculation flips the sign.
- **Timing.** The [Danish directions](figures/optical/mars-2027.csv) on February 18 and 20 give a two-day average rate of 0.01675″ per second. If that were the whole rate along the baseline, an offset of 6.51″ would require about 6½ minutes and 123.64″ about 123 minutes. For comparison, [Tycho’s first and last Mars–Arcturus readings](figures/optical/march-shifts.csv) on March 10, 1587 change by −30″ in 3,150 seconds. That historical gap includes changing air and viewpoint. Neither rate bounds the actual topocentric motion in 2027. Measure it against the stars in adjacent frames at each site and multiply by the shutter timing uncertainty.

## At the telescope

1. Prefer a high field at both sites. Check the surveyed baseline across the sight line, camera orientation, angular scale and shutter midpoint independently.
2. Keep some stars out of the fit, including stars close to Mars and of different colors. Plot their errors along both the local vertical and the baseline. Fit the stars without using the position of Mars.
3. Repeat with the camera turned and with the field moved on the detector. Change filters and compare opposite limbs. Save originals and all failed controls.
4. Repeat at another hour or with a third station. A real displacement should follow the projected baseline. [Keep both signed components](optical-baseline.md#keep-the-sign-of-the-shift) and compare independent reductions before interpreting a distance.

## Reproduction

Run `python examples/mars_rehearsal.py docs/figures/optical` with the project’s analysis dependencies. The [calculation](../examples/mars_rehearsal.py) uses the [historical forecast](../examples/mars_2027.py) with the annual radius as directed. No radar or modern planetary ephemeris enters.

The field points along the third axis. The unit station vectors have first components −¼ and +¼, common third component sin(height) and positive second component fixed by unit length. Put the planet at the tabulated distance along the third axis. The zero trial uses parallel rays. The stars lie on a five-by-five tangent grid at 450″ spacing with the center omitted.

Apply [the bending rules](../examples/refraction_parallax.py) at apparent heights separately to each ray. For the Spica trial revert to the stellar table outside 3° to 19°. Project the arriving rays onto a flat detector. Fit a linear transformation and translation from the star pixels to their original tangent coordinates at each station with [the plate solver](../examples/optical_baseline.py). Apply the fit to the planet. Report the signed difference A minus B along the projected vector from A to B, with the perpendicular component and the root mean square error on stars left out one at a time. The diagram plots the 13° near trial. The CSV column `extra` gives the fractional change in planetary lift alone.
