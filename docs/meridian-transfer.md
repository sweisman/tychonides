# One eclipse on two meridian tables

Riccioli asks what clocks at Goa and Lima would read if a lunar eclipse began **10 hours 20 minutes after noon at Bologna**. A reader can carry that prediction to Paris by either of two tables. Riccioli gives **9h 40m** after noon. Longomontanus gives **9h 32m**. Part of the eight-minute difference follows from how far apart the tables place Bologna and Copenhagen.

## Which interval should the reader add?

Longomontanus explains that eastern places count more hours at the same instant. His time column starts at Copenhagen. The letter column has no heading. Following the [check of the 184 geographical entries](geographical-places.md), we read A as add, S as subtract and O as zero. Bologna has S and one minute. A prediction for Bologna therefore reaches Copenhagen **one minute later** on the local clock. Paris has S and 49 minutes, giving 10h 20m + 1m − 49m. [*Astronomia Danica*, pp. 197, 199–200](https://arsastronomica.com/works/longomontanus-astronomia-danica/)

Riccioli's Table 14 starts at Bologna. Precept 17 says to add or subtract the marked intervals going out and reverse the operations going back. Paris has 40 minutes to subtract. Copenhagen has **5m 32s to add**. Neither calculation needs a modern longitude for the historical prime meridian. Riccioli mentions Palma in describing the larger geographical catalog from which he drew this table. [*Astronomia Reformata*, Precept 17 and Table 14, tables pp. 9–13](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## Where does the local prediction change?

The left map holds the Bologna prediction fixed. The right holds a common Copenhagen prediction fixed instead. Each dot shows how much later or earlier Riccioli's table places the event at that town. Neighboring sites can overlap at this scale. [Full-size maps](figures/meridian-transfer.png) · [Individual times and catalog IDs](figures/meridian-transfer.csv)

![Maps of the same destinations with differences in minutes for Bologna and Copenhagen as starting points. Paris moves from plus 8 minutes to plus 3.5, London from plus 1 to minus 3.5.](figures/meridian-transfer.png)

| Destination | Longomontanus from Bologna | Riccioli from Bologna | Difference from Bologna | Difference from Copenhagen |
|---|---:|---:|---:|---:|
| Copenhagen | 10h 21m | 10h 25m 32s | +4m 32s | 0 |
| Uraniborg | 10h 21m 20s | 10h 25m 36s | +4m 16s | −16s |
| London | 9h 31m | 9h 32m | +1m | −3m 32s |
| Paris | 9h 32m | 9h 40m | +8m | +3m 28s |
| Hólar | 8h 53m | 8h 21m 20s | −31m 40s | −36m 12s |
| Narbonne | 9h 35m | 10h 56m 40s | +1h 21m 40s | +1h 17m 8s |

Across **93 destinations** with a single reading and clear direction, the median absolute difference is **4m 44s** from Bologna and **2m 52s** from Copenhagen. Respectively 51 and 73 fall within five minutes. Five minutes is a descriptive cutoff. The printed intervals range from whole minutes to fractions of a minute and seconds. The seconds in a difference express the arithmetic available to a reader, with no allowance for uncertainty in the original determinations.

Let *L* be Longomontanus's signed offset from Copenhagen and *R* Riccioli's from Bologna. From any common starting town *a* to town *x*, the difference is

`[R(x) − R(a)] − [L(x) − L(a)]`.

Changing the common starting town from Bologna to Copenhagen subtracts **4m 32s** everywhere. This explains most of the change at Uraniborg. It leaves the contrast between Paris and London at seven minutes under either choice. Such contrasts can reflect different site locations, signs or tabulation practices. A common shift cannot account for them.

### Testing the signs and the longitudes

Narbonne illustrates the effect of a single direction. Longomontanus subtracts 46 minutes from Copenhagen. Riccioli prints *ad.* beside 36m 40s, immediately after an alternative for Nanjing. The calculation retains that direction. Subtracting instead would reduce the Bologna difference to +8m 20s. This sensitivity alone supplies no evidence for changing the text. [*Astronomia Danica*, p. 200](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [*Astronomia Reformata*, Table 14, p. 11](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

A separate calculation converts differences in the longitudes printed in Longomontanus's table at four minutes per degree. The table's heading credits its longitudes and latitudes to Tycho Brahe's corrections. From Bologna to Copenhagen the difference of 10 arcminutes gives 40 seconds of time. His time column gives a minute. At Würzburg the time column and the longitude even imply opposite directions relative to Copenhagen. Using longitudes throughout changes Riccioli minus Longomontanus at Würzburg from −19m to +3m 20s. Across the same 93 sites the median absolute difference becomes 4m 52s from Bologna.

## Do the worked instructions reproduce Riccioli's answers?

Each direction below starts at 10h 20m after noon on the departure meridian. The inverse asks for Bologna time given that reading at the distant place. These are hypothetical local hours counted from noon. The example supplies no date for computing an actual eclipse or local visibility.

| Route | Printed answer in Precept 17 | Using the prose interval | Using Table 14 |
|---|---:|---:|---:|
| Bologna to Goa | 14h 38m | 14h 38m | 14h 38m |
| Goa to Bologna | 6½h | 6h 2m | 6h 2m |
| Bologna to Lima | 4h 9m 20s | 4h 9m 20s | 4h 9m |
| Lima to Bologna | 16h 30m 40s | 16h 30m 40s | 16h 31m |

The prose and table both give Goa +4h 18m. The reverse subtraction differs from the printed answer by 28 minutes. Lima has −6h 10m 40s in the prose and −6h 11m in the table. The 20-second change reverses direction on the return journey. The evidence here leaves the cause open. [Worked calculations in seconds](figures/meridian-transfer-examples.csv) · [*Astronomia Reformata*, Precept 17 and Table 14, pp. 10–11](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## Which places enter the comparison?

The [name matches](../examples/meridian_transfer.py) use the [existing identifications](../examples/geographical-places-identities.csv), local names and regional qualifiers before comparing numbers. For instance, Riccioli distinguishes Frankfurt on the Main from Frankfurt on the Oder. The matches follow the edition's place glosses where needed, including Trien as Trento. A settlement can contain several possible observing sites. The map uses present settlement positions from [GeoNames, CC BY 4.0](https://www.geonames.org/export/). Coordinates only locate points on the maps.

Of 184 Longomontanus entries, **98 places** have counterparts here. The [86 unpaired entries](figures/meridian-transfer-unpaired.csv) include 22 unresolved identities, the conditional Babylon identification and 63 places without a secure match in this comparison. The two origins appear as diamonds and are excluded from the medians. Three other places appear only in the [100 matched rows](figures/meridian-transfer.csv).

- Riccioli has two Königsberg entries, both +38m, and two Syracuse entries, +14m 20s and +16m. Both pairs survive separately.
- At Alexandria in Egypt, the time column has the exceptional mark *A.*. The download shows the conditional reading as addition. The pole-altitude column has its own use of *A.* for southern latitude.

## Reproduce

Run the [calculation](../examples/meridian_transfer.py) from the repository root with the SQLite catalog and Matplotlib. The script reads both tables, joins the identifications by name and writes the maps and three CSV files to `docs/figures`. Time fields ending in `_s` are seconds of time. The longitude check uses arcseconds divided by 15. The [tests](../tests/test_meridian_transfer.py) check both directions, the two origins, repeated entries and the catalog totals.

```sh
python examples/meridian_transfer.py downloads/tychonides.sqlite
python -m unittest tests.test_meridian_transfer
```
