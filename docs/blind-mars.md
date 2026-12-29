# Can we measure Mars before seeing the forecast?

Tycho wanted to establish whether Mars came nearer than the Sun. For our two-site observation, the first question is simpler. **How far does the image of Mars shift against the surrounding stars, and in which direction?** Each site can answer its part before anyone converts the shift to a distance.

The exercise below uses synthetic images represented by their measured centers. It tests everything from those centers through registration and comparison. It does not test the extraction of a center from real saturated or blurred pixels.

## Two people and two files

1. **The coordinator** assigns opaque group names before analyzing the images. Keep the station order, projected baseline and time labels fixed. Prepare predictions separately, including zero. Record the camera turns, simulated challenges and model identities in a separate key. Commit to the key and the complete list of groups before seeing the measurements. The coordinator can keep a dated copy with a witness.
2. **The analyst** receives only the fields. Before examining Mars, use star fields and artificial disks to choose the tolerance, exposure rule, color checks and acceptable timing error. Designate fit and check stars before any comparison. Measure every group and retain failures. Record the input and output fingerprints independently, with the selected tolerance and version of the software.
3. **Only then** exchange the frozen output and prediction key. Publish the signed measurements, checks, failures, camera orientations and residuals for all proposed scales. The receipt detects changes made since it was recorded. It cannot show that the analyst never saw the key. A person familiar with the two scales may recognize a number. Independent custody and undisclosed test fields matter.

## Practice run

Use the [example fields](figures/optical/blind-fields.csv) and the analysis dependencies. Run the first command in a fresh working location for the result. The program refuses to overwrite a previous run.

~~~sh
python examples/blind_mars.py measure docs/figures/optical/blind-fields.csv measured.json --limit 1
~~~

The one-arcsecond limit belongs to this demonstration. Save the printed receipt separately. When ready, use the [practice key](figures/optical/blind-key.csv) and replace `RECEIPT` with that exact value.

~~~sh
python examples/blind_mars.py reveal measured.json RECEIPT docs/figures/optical/blind-key.csv comparison.csv
~~~

[Measurement program](../examples/blind_mars.py) · [Generate the trials](../examples/blind_rehearsal.py) · [All synthetic comparisons](figures/optical/blind-results.csv)

## What can fool the observer?

Each of twelve trials puts 16 stars around the outside of a field and reserves eight inside as independent checks on the fit. The simulated plate has one arcsecond per pixel at the center. The projected baseline is half an Earth radius. The forecast comes from the [Danish February 19 trial](tycho-mars.md#what-should-two-cameras-see-in-february-2027) under two scale choices. The observation time and geometry are illustrative.

| Group | Hidden condition | Measured along baseline | What the checks saw |
| --- | --- | ---: | --- |
| F01 | More distant Mars, standard air | +6.57″ | Pass |
| F02 | Zero shift, disk misplaced by 6.5 pixels | +6.50″ | Pass |
| F03 | Nearer Mars, standard air | +130.23″ | Pass |
| F04 | Zero shift, no bias | 0.00″ | Pass |
| F05 | F02 after a half-turn | −6.50″ | Pass |
| F06 | Nearer Mars, large disk error | +6.54″ | Pass |
| F07 | Quadratic field distortion | +2.04″ | Fit and check stars fail |
| F08 | Different timestamps | — | Invalid |
| F09 | Check stars displaced together | +6.51″ | Check stars fail |
| F10 | F06 after a half-turn | +253.82″ | Pass |
| F11 | Disk error after a quarter-turn | +6.51″ | Sideways error −6.50″ |
| F12 | Disk beyond the reference stars | — | Invalid |

**F01, F02 and F06 look almost identical.** Their inputs were a small shift, no shift and a large shift. In F06 we deliberately put the center 123.64 pixels off in camera A, almost exactly the separation of the forecasts. That is a severe artificial mistake. This experiment says nothing about how often such an error occurs.

The half-turn supplies information the surrounding stars cannot. Average F02 and F05 and the false shift vanishes. Average F06 and F10 and the result is +130.18″. Half their difference gives the detector error. This works for an error fixed in detector coordinates when the geometry stays fixed. A bias fixed on the sky, a rotating asymmetric point-spread function, a changing atmosphere or a changing projected baseline requires a separate test.

## At the telescope

- Photograph the same star field at both orientations with short and long exposures. Include a bright disk of known center in the rehearsal. Check unsaturated Mars exposures against the bracketing star exposures. Log focus, filter, altitude, color, temperature and pressure.
- Turn one camera by 180° and repeat promptly. Reverse the order in a second sequence. Compare the two signed results at their actual epochs and projected baselines. Use the difference as a diagnostic before pooling them. A pair of individually passing exposures can still fail this test.
- Verify the shutter midpoints independently. The program checks identical epoch labels. It cannot verify a clock or shutter. A failed pair stays in the report.
- Hold back several stars around the disk. A small residual on the fitted stars is only one check. Look for trends with detector position, local vertical and color. Repeat with subsets of stars and carry the measured scatter and orientation differences into the uncertainty budget.
- Report an inconclusive result if controls cannot separate the candidate predictions. A small residual against one forecast is insufficient. Report the actual Mars shift and its uncertainty before applying any proposed Mars-to-Sun ratio.

## Input and sign conventions

One CSV row represents one measured object. The header must be `group,station,epoch,x,y,z,role,object,u,v,dx,dy,dz`. Use unique object names within each station, matching across A and B. Each group needs one target, at least five fit stars and at least three check stars in both images.

| Fields | Meaning |
| --- | --- |
| group, station, epoch | Anonymous group, A or B, identical ISO 8601 exposure midpoint with time zone |
| x, y, z | Station coordinates in Earth radii in the common sky axes at that instant |
| role, object | `fit`, `check` or `target` and a stable identifier |
| u, v | Pixel coordinates in the actual camera orientation |
| dx, dy, dz | Common reference direction for each fit star, identical at A and B. Leave blank for check stars and target |

Use the same right-handed axes for the site vectors and stellar directions. Survey the sites and document how the axes were aligned. Include the actual star list and any catalog adjustments in the observing record. Measure a sky direction at each site with a separate [affine plate solution](optical-baseline.md). Project the direction at A minus that at B onto the projected baseline from A to B. A nearby target gives a positive shift. The cross direction is the sight line crossed with the projected baseline. The first-order horizontal parallax is the signed shift divided by the projected length in Earth radii.

The maximum of the two leave-one-out fit errors, the largest radial check-star shift and the absolute sideways shift are compared separately with the declared limit. Each field’s JSON retains the check-star components. A pass says only that these diagnostics met that threshold. The reveal compares signed predictions for the actual projected geometry, without fitting a distance or choosing a winner. For real data provide a separate `group,model,along_arcsec` CSV with the same complete candidate set for every group.

Run `python examples/blind_rehearsal.py docs/figures/optical` to regenerate the synthetic files. No radar data or radar-calibrated ephemeris enters the reduction.
