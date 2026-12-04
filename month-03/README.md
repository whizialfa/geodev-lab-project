# Month 3: geospatial Python and automation

## The question

Which wards in central Abuja have the fewest mapped health facilities relative to their population, and how does land greenness sit beside that pressure?

## What the pipeline does

`month-03/week-14/pipeline.py` is one command that:

1. Loads the ten study-ward polygons and GRID3 facility points.
2. Joins WorldPop-derived ward population from `abujawards.csv` by cleaned ward name.
3. Counts facilities in each ward (spatial join) and measures nearest-facility distance from each ward centroid.
4. Computes mean NDVI per ward from the Week 12 Landsat raster.
5. Writes a GeoPackage, CSV, A3 QGIS pressure plate (house labeling/titling from `week-14/map_preferences.py`) and log under `week-14/outputs/`.

## How to run it

From the repository root:

```bash
uv run month-03/week-14/pipeline.py
```

If the local NDVI GeoTIFF is missing, rebuild it first with `uv run month-03/week-12/my_index.py` (rasters stay off git).

## Inputs

| Input | Role |
|---|---|
| `data/processed/amac_analysis_ready.gpkg` → `amac_wards` | Study-ward polygons |
| `data/processed/amac_analysis_ready.gpkg` → `amac_health_facilities` | Facility points |
| `data/raw/abujawards.csv` | Population table joined by ward name |
| `data/raw/week12_amac/ndvi_amac.tif` | NDVI raster for zonal means |

Full source links: [data-notes.md](data-notes.md).

## Outputs

| Output | What it is |
|---|---|
| `week-14/outputs/amac_ward_indicators.gpkg` | Ward polygons with indicators |
| `week-14/outputs/amac_ward_indicators.csv` | Indicator table |
| `week-14/outputs/amac_people_per_facility.png` | Choropleth with legend |
| `week-14/outputs/pipeline.log` | Run log and warning checks |

## Findings

Kabusa is still the most pressured ward: **14,493 people per mapped facility** (30 clinics, population 434,789). Gwarinpa (11,417), Garki (10,753) and Dutse (10,534) also sit above 10,000 people per clinic. Nyanya (2,410) and Karu (2,647) are the best served on this metric. Mean NDVI is highest in Dutse (0.53) and Kabusa (0.49) and lowest in Usuma (0.30) and Nyanya (0.36), so the greenest wards are not automatically the best served. Kabusa’s ward centroid is about 1.9 km from the nearest clinic, which the pipeline flags as sparse.

## Limitations

People-per-clinic treats each ward as sealed off, but residents can cross ward edges. Distances are straight-line, not walking distance on streets. Only GRID3 facilities with coordinates are counted, so pressure is a floor. NDVI at 30 m mixes roofs, trees and bare ground in one cell.

## Weeks in this month

| Week | What I did | Folder |
|---|---|---|
| 10 | GeoPandas: load, join, map AMAC wards and facilities | [week-10](week-10/) |
| 11 | CRS and spatial ops: UTM 32N, 2 km facility reach gaps | [week-11](week-11/) |
| 12 | Rasters: Landsat NDVI and zonal means per ward | [week-12](week-12/) |
| 13 | Batch processing with error handling and logs | [week-13](week-13/) |
| 14 | One-command analysis pipeline for the study wards | [week-14](week-14/) |
