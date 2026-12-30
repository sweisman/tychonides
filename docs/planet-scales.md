# Did the inner and outer planets change scale together?

Tycho asked what the visible disks and distances of the planets implied about their true sizes. He used **1,150 Earth radii** for the mean distance of the Sun. In 1665 Riccioli printed four different solar scales alongside the distances of five planets. If the Sun is placed farther away, do all five distances change in the same proportion?

**Most of the change is shared. Jupiter is the exception that calls for a closer look.** Riccioli’s four mean Jupiter distances are 5.10 to 5.23 times his corresponding solar distances. Tycho’s printed numbers give 3.47. A separate calculation from Tycho’s own figures for Jupiter’s disk gives 5.22. The [observed longitudes of 1596](jupiter-orb.md#which-jupiter-distance-predicts-1596) allow a test of these proportions.

[Tycho’s chapter, pp. 472–476](body-sizes.md#the-fourteen-bodies) · [Riccioli, *Astronomia Reformata*, p. 374](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) · [All 72 distances and ratios](figures/optical/planet-scales.csv)

[Change the proportions and scale](observation-lab.html#scale) or [trace the solar angles through Eros](optical-ladder.md).

## Compare the same kind of distance

These are distances **from Earth**, in Earth radii. Use the mean column throughout this table. For Mercury and Venus Tycho considered the configuration in which each is as far from Earth as the Sun is. This says nothing directly about the radius of its path around the Sun. For Jupiter and Saturn the mean and the greatest distance also answer different questions. No common observing date is implied.

| Body | Tycho | Riccioli’s lower scale | Riccioli’s own scale | Wendelen scale in Riccioli | Upper scale |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sun | 1,150 | 6,552 | 7,300 | 14,656 | 29,487 |
| Mercury | 1,150 | 7,083 | 7,690 | 15,844 | 31,446 |
| Venus | 1,150 | 6,596 | 7,350 | 14,656 | 29,689 |
| Mars | 1,745 | 9,982 | 11,120 | 22,328 | 44,923 |
| Jupiter | 3,990 | 34,235 | 37,266 | 76,580 | 154,075 |
| Saturn | 10,550 | 62,529 | 69,656 | 139,847 | 281,360 |

For example, compare Tycho with Riccioli’s own scale. The Sun’s distance grows by 7,300 / 1,150 = **6.35**. Venus grows by 7,350 / 1,150 = **6.39**, Saturn by 69,656 / 10,550 = **6.60**, and Jupiter by 37,266 / 3,990 = **9.34**. Dividing each planet’s multiplier by the Sun’s tells us how much the proportion changed.

## Put the Sun at the same distance

Divide each planet’s mean distance by the mean distance of the Sun in its own column. For the last column only, put the Sun at 23,000 Earth radii and multiply it by each of Riccioli’s four proportions. Divide those hypothetical distances by Tycho’s printed ones. This uses the same twentyfold trial as the [six-scale example for Mars](tycho-mars.md#how-does-the-scale-change-the-angle).

| Body | Tycho’s proportion | Range in Riccioli | Change in the proportion from Tycho | Multiplier if the Sun is placed 20 times farther away |
| --- | ---: | ---: | ---: | ---: |
| Mercury | 1.0000 | 1.0534–1.0811 | +5.3% to +8.1% | 21.07–21.62 |
| Venus | 1.0000 | 1.0000–1.0069 | 0 to +0.7% | 20.00–20.14 |
| Mars | 1.5174 | 1.5233–1.5235 | +0.39% to +0.40% | 20.08 |
| Jupiter | 3.4696 | 5.1049–5.2252 | +47.1% to +50.6% | 29.43–30.12 |
| Saturn | 9.1739 | 9.5418–9.5435 | +4.0% | 20.80–20.81 |

In these tables Venus changes nearly in step with the Sun. The percentage change in Mercury’s proportion actually exceeds Saturn’s. The evidence here does not support keeping the two inner planets near their former distances while enlarging both outer ones twentyfold. This comparison concerns two authors’ choices and a hypothetical scale. It cannot establish the actual distances or an intention behind the choice of scale.

The download preserves least and greatest separately, with each divided by its column’s **mean** Sun. For the least distances, the greatest spread across columns in any planet’s proportion is 0.13% or less. For the greatest distances the spread reaches 3.84% for Mercury and Jupiter, rounded to two decimals. The spread is the largest proportion divided by the smallest, less one. A least distance for one body need not occur at the same time as the least for another.

## Follow Jupiter back to the instrument

Tycho gives an apparent diameter of **2¾′** and a true diameter of **12/5** of Earth’s. The chord construction in [the size study](body-sizes.md#how-the-comparison-is-made) puts Jupiter at (12/5) / sin(2¾′ / 2) = **6,000.43 Earth radii**, or 5.218 times his solar distance. This is an inversion of two stated quantities. It is not a new parallax measurement.

The [June 1593 calculation](distance-scale.md#from-the-suns-distance-to-a-planets) actually uses 3,990, subtracting 575 to get 3,415. Riccioli’s [earlier comparison](body-sizes.md#ricciolis-comparisons-and-longomontanuss-two-triangles) also reports 3,990 for Tycho. We retain that value. To ask what the difference means for the theory, [try both proportions against another year’s positions](jupiter-orb.md#which-jupiter-distance-predicts-1596). The calculation needs an additional assumption about what length represents the primary orbital radius.

## Reproduction

```sh
python examples/planet_scales.py docs/figures/optical/planet-scales.csv
```

The [calculation](../examples/planet_scales.py) reads [Tycho’s fourteen bodies](../examples/body-sizes-bodies.csv) and [Riccioli’s source-linked entries](../examples/planet-size-comparison-cells.csv). It requires each of the 72 combinations of scale, body and configuration once. Exact fractions are retained. The columns `printed_factor`, `solar_factor`, `shape_factor` and `trial_factor` apply only to mean distances. They give the printed multiplier, the solar multiplier, their quotient and twenty times that quotient. The four alternatives in a single book share inputs. No radar or modern ephemeris enters the comparison.
