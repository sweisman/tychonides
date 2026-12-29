# Measuring Mars from two sites

Can two observers measure the distance of Mars from one simultaneous pair of photographs? The [planned February 2027 experiment](research-plan.md#calibrating-the-tychonic-system) measures an angle from each site against the same stars. With both lines expressed in the same axes, their intersection locates Mars in units of the measured baseline. This is a preparation study. **All numerical results on this page are synthetic.** The [separate historical predictions](tycho-mars.md#what-should-two-cameras-see-in-february-2027) let an instructor compare the measured shift with Tycho’s scale after the reduction.

## How far apart should the sites be?

Only the component of the baseline across the sight line gives much leverage. In this trial the sites are symmetric on a spherical Earth. The baseline lies across the line from Earth’s center to the target. A 10″ injected horizontal parallax gives these results for independent errors of one arcsecond standard deviation at each site.

| Baseline in Earth radii | Difference of directions | Middle 95% of signed estimates | Zero or below |
| ---: | ---: | ---: | ---: |
| 0.1 | 1.00″ | −17.72″ to +38.22″ | 23.55% |
| 0.5 | 5.00″ | +4.34″ to +15.41″ | 0.045% |
| 1.0 | 10.00″ | +7.25″ to +12.76″ | 0% in this trial |

[All twelve geometries and injected angles](figures/optical/baselines.csv) · [Calculation](../examples/optical_baseline.py)

The signal here is a hypothetical **Mars** parallax. A solar distance enters only in a later calculation. For a target distance *D* in Earth radii, a half baseline *a* and station height along the common axis *h* = √(1 − *a*²), the half angle is arctan(*a* / (*D* − *h*)). The noise trial adds independent Gaussian errors to the two inward angles and inverts their mean for 20,000 draws. Negative results stay in the sample. The full vector intersection is checked separately on the noiseless rays. The interval omits clock, site, refraction, plate and center errors. It motivates a target projected baseline of at least half an Earth radius for this precision. A longer projected baseline or more precise directions would improve discrimination.

## Observing protocol

1. **Select fields and sites.** Use optical scouting images and recorded sky positions. Find overlapping observing windows with Mars high at both sites. Test star coverage, field rotation, optical distortion and simultaneous visibility. Record how the site positions, terrestrial baseline, Earth radius and reference axes were established. Require traceable survey geometry for an independent determination.
2. **Match exposures.** Use a common time standard and audit shutter latency, clock offsets, exposure midpoint and timing uncertainty at each site. Record site, observer, optics, filter, orientation, air pressure and temperature. Estimate the apparent rate from adjacent exposures. Multiply by the timing mismatch to bound the spurious angular shift. If timing is inadequate, retain the frames for a separate motion analysis.
3. **Keep the raw measurements.** Preserve original images, darks, flats, comparison-star identifiers, measured positions and rejected frames with reasons. Fit unsaturated images. Record opposite limbs, the center definition and the effect of phase and seeing. A bright centroid can be displaced from the geometric center.
4. **Calibrate the plate.** Use independently measured optical star directions or a measured angular scale and common-star registration. Record the origin of all star coordinates, orientation and corrections. Check that a transferred plate solution, epoch correction or fitted scale has no embedded planetary range or assumed orbital shift. Measure distortion with additional fields and reversed orientations. Compare apparent and refraction-corrected solutions. Do not apply the same correction twice.
5. **Reduce independently.** Use synchronized station pairs and keep repeated exposures on one night together. Repeat the solution by leaving out each station, exposure group or reference star when enough remain. Report signed disparities, inconsistent rays and upper bounds as well as successful intersections. Repeat the analysis with each night withheld. A third site supplies an additional check.
6. **Test a single site separately.** Measure the same tangent coordinate through a long night and on adjacent nights. Record the direction of the local vertical against the star field. Fit smooth motion and the component of parallax together. Compare with the simultaneous result only after both solutions have been fixed.

### Check the air before measuring Mars

Repeat [Tycho’s comparison at matched heights](march-refraction.md#the-comparison-at-the-same-height) at each site. Observe a star field as it passes through the planned Mars altitudes. Reserve stars near the expected position of Mars and at different heights and colors. Fit the field without them. Plot their signed errors along the local vertical and along the projected baseline, before and after each correction. Keep results from the two sites separate before differencing them.

A large common lift can leave a tiny gap between nearby stars. A height-dependent error can survive the calibration. [The same star high and low](refraction-checks.md#one-star-seen-twice) illustrates the difference. Keep the correction chosen from stars fixed when comparing the Mars predictions.

## Can a camera imitate the expected shift?

Try a rehearsal with **no planetary displacement**. Put 25 artificial stars on a square grid. Use two sites half an Earth radius apart in projection at field center, with one camera rotated 90°. In turn remove each of the nine interior stars from both calibrations, fit a separate affine plate on the remaining 24 stars in each camera and treat the omitted star as Mars. All nine shifts are zero to the precision of the [control table](figures/optical/plate-controls.csv).

Now displace the second camera’s vertical pixel coordinate by (*x*² + *y*²) / 8 pixels, with grid indices −2 through +2 and spacing 500 pixels. This reaches one pixel at the corners. The simulated plate scale is about 1.24″ per pixel. There is no random noise. **All nine inferred shifts have the same sign**, from +0.34″ to +0.64″ along the baseline. The cross component rounds to zero for every star. The affine plate absorbs part of the distortion but leaves a position-dependent bias.

This example shows why the sideways check alone cannot validate the measurement. Before using the planet, plot the signed errors of the omitted stars against detector position, separately for each orientation. Repeat after moving the field on the detector. Include stars near the planet’s image, and repeat on a field of comparable altitude and color range. Freeze the selection and the distortion correction before inspecting the planetary shift. The synthetic errors are neither a measured camera specification nor a bound on atmospheric errors. [Reproduce the rehearsal](march-refraction.md#reproduction)

A [rehearsal with Mars and 24 stars](mars-rehearsal.md) tests a second failure. A misplaced center on the disk can imitate the smaller shift even when the stars line up. Turn one camera and measure the disk edges separately from its center of light.

## Keep the sign of the shift

Before solving for a distance, use `--pair` on exactly two synchronized rows per group in the site format below. For the site vector from the first station to the second, subtract its projection along the mean of the two unit rays. The remaining length `projected` is the transverse baseline in Earth radii.

Resolve the angular difference of the **first ray minus the second** along that transverse baseline and at right angles to it. The positive cross direction is the mean sight direction crossed with the transverse baseline. The columns `along` and `cross` are in arcseconds. Dividing `along` by `projected` gives the first-order signed estimate `parallax`. It retains zero and divergent pairs. Its approximation neglects the difference between range from the stations and range from the center of Earth. For the final physical distance solve the full geometry with `--sites`.

Withhold each comparison star in turn and put its sight lines through the same pair calculation. A systematic displacement of those stars, a large cross component or a small projected baseline warrants review. Preserve these results with the original solution. Include random and systematic errors in both components. The command checks matching epoch labels. It cannot establish synchronization or a common orientation.

For each site preserve the unsmoothed image coordinates and a local zenith direction. Compare uncorrected and corrected solutions. In each corrected solution bend or unbend the planet and each reference ray consistently, then refit the plate. Carry [Tycho’s direct Spica measurements, his printed table, Flamsteed and modern atmospheric refraction](refraction-parallax.md) separately. A local plate fit can absorb common bending and its first spatial gradient. Withheld stars of similar brightness and color help test what remains. Reverse the camera orientation in repeated groups so a detector bias can be distinguished from a vertical shift.

## Inputs and limits

The [Python module](../examples/optical_baseline.py) supports plate calibration, paired directions, multiple sites and single-site sequences.

- `plate(pixels, directions, center, axis)` takes corresponding two-dimensional pixel coordinates and optical three-vectors, a measured target center in pixels and a tangent-axis vector. It fits an affine transformation on a gnomonic plane using at least five stars. The center must lie inside their convex hull. It returns a unit ray and the root mean square angular error on stars left out in turn. This is a local calibration check. It assumes differential refraction and distortion are handled beforehand.
- **Two sites.** A CSV with header `group,epoch,x,y,z,dx,dy,dz` supplies one row per station per synchronized group. Use the identical audited midpoint label in each group. Coordinates are geocentric in Earth radii and the last three columns give the corrected sight direction in the same axes. Minimize the sum of squared perpendicular distances to the rays. The output includes distance, horizontal parallax, maximum perpendicular miss in Earth radii and condition number. A small miss alone cannot establish precision. The solver rejects parallel rays and intersections behind a station. A failed solution must be recorded. This first geometric calculation assumes one common target position. Differential light time, propagation and atmospheric effects require an error budget before interpreting observations.
- **One site.** A CSV with header `group,hour,factor,angle` supplies at least five distinct epochs per group. Keep one tangent direction and comparison field per group. Hours run continuously across midnight. Give the measured angular coordinate in arcseconds. For a unit tangent pointing toward increasing angle, the first-order factor is minus its dot product with the site position in Earth radii. Fit a quadratic in time plus that factor times a signed horizontal parallax. A nearly quadratic factor can make the estimate unstable. The reported noise gain multiplies a common independent per-reading standard deviation. It omits shared errors.

```sh
python examples/optical_baseline.py docs/figures/optical/baselines.csv --synthetic
python examples/optical_baseline.py signed-results.csv --pair synchronized.csv
python examples/optical_baseline.py paired-results.csv --sites synchronized.csv
python examples/optical_baseline.py single-results.csv --single diurnal.csv
```

The last three commands require observations in the formats above. With a measured Mars distance *D*, a historical model giving a ratio *r* of that distance to the mean Sun distance would imply *D* / *r* for the Sun. Report that result separately for each documented ratio. No radar range or radar-calibrated ephemeris is used to set a target value.
