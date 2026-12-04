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

Title and legend wording live in `map_preferences.py`. The map PNG is a **matplotlib** choropleth with a legend (same style family as Weeks 10–12 teaching maps), so `uv run` is enough — no QGIS required for marking.

## Outputs

| File | What it is |
|---|---|
| `outputs/amac_ward_indicators.gpkg` | Ward polygons with all indicators |
| `outputs/amac_ward_indicators.csv` | Same table without geometry |
| `outputs/amac_people_per_facility.png` | Matplotlib choropleth with legend |
| `outputs/pipeline.log` | Run log, including warning checks |
