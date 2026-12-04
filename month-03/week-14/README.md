# Week 14: AMAC healthcare access pipeline

One command builds ward indicators for the ten central Abuja study wards.

## How to run

From the repository root:

```bash
uv run month-03/week-14/pipeline.py
```

Needs the local Week 12 NDVI raster at `data/raw/week12_amac/ndvi_amac.tif` (kept off git; rebuild with `uv run month-03/week-12/my_index.py` if missing).

## What it does

1. Loads study-ward polygons and GRID3 facility points.
2. Joins `abujawards.csv` population by cleaned ward name.
3. Counts facilities in each ward and measures nearest-facility distance.
4. Computes mean NDVI per ward from the Landsat raster.
5. Writes a GeoPackage, CSV, choropleth PNG and `pipeline.log`.

Helpers live in `ward_tools.py`. Settings and the five stages live in `pipeline.py`.

Titling and ward-label preferences live in `map_preferences.py`. The map PNG is an A3 headless QGIS plate (`scripts/build_week14_pressure_plate.py`), not matplotlib — Helvetica ward labels with a 2 pt white halo, plain-language title/subtitle, snug legend, footnote, north, scale and credit.

## Outputs

| File | What it is |
|---|---|
| `outputs/amac_ward_indicators.gpkg` | Ward polygons with all indicators |
| `outputs/amac_ward_indicators.csv` | Same table without geometry |
| `outputs/amac_people_per_facility.png` | A3 QGIS plate with house furniture |
| `outputs/pipeline.log` | Run log, including warning checks |
