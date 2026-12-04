# Month 3 data notes

Every input used in Weeks 10–14, with a source link. Large rasters stay local (root `.gitignore` ignores `*.tif`).

## Vector and tables

| File | What it is | Source |
|---|---|---|
| `data/processed/amac_wards.gpkg` | GRID3 operational wards clipped toward AMAC | [GRID3 NGA Operational Wards](https://grid3.org/geospatial-data-nigeria) / HDX ward products |
| `data/processed/amac_health_facilities.gpkg` | GRID3 health facilities with coordinates in/near AMAC | [GRID3 NGA Health Facilities v3.0](https://data.humdata.org/dataset/grid3-nga-health-facilities-v3-0) |
| `data/processed/amac_analysis_ready.gpkg` | Ten study wards + facilities in EPSG:32632 (Month 1 / Week 3 prep) | Built from the GRID3 layers above |
| `data/raw/amac_facilities.csv` | Facility coordinates exported for CSV→points scripts | Same GRID3 facilities extract |
| `data/raw/abujawards.csv` | Ward population, area and Month 1 clinic counts | WorldPop 2020 constrained 100 m summarised to wards — [WorldPop Nigeria 2020](https://data.humdata.org/dataset/worldpop-population-counts-for-nigeria) |
| `data/processed/wards.gpkg` | Ibadan North teaching wards (Weeks 10–11 guided) | Course teaching pack |
| `data/raw/health_facilities.csv` | Ibadan North teaching clinics | Course teaching pack |
| `data/raw/ward_population.csv` | Ibadan North teaching population table | Course teaching pack |
| `month-03/week-13/data/raw/lga_points/*.csv` | Teaching LGA point CSVs for batch convert (Egbeda uses `lat`/`lon`) | Built for Week 13 guided work |
| `month-03/week-13/data/raw/challenge_points/*.csv` | AMAC facility CSV splits + one deliberate broken file | Derived from `amac_facilities.csv` |

## Rasters (local only)

| File | What it is | Source |
|---|---|---|
| `data/raw/week12_amac/B4_red.tif` | Landsat-9 C2 L2 Band 4, windowed to study wards | Planetary Computer STAC `landsat-c2-l2`, scene **LC09_L2SP_189054_20241108_02_T1** (2024-11-08, 0% cloud, WRS 189/054) |
| `data/raw/week12_amac/B5_nir.tif` | Landsat-9 C2 L2 Band 5 (NIR), same window | Same scene |
| `data/raw/week12_amac/ndvi_amac.tif` | NDVI masked to the ten study ward polygons | Computed by `week-12/my_index.py` (scale 0.0000275, offset −0.2) |
| `data/raw/week12_amac/dem_amac.tif` | Copernicus GLO-30 DEM clipped to the study | Planetary Computer `cop-dem-glo-30` |
| `data/processed/amac_population_clipped.tif` | WorldPop 2020 clipped for Month 1 | [WorldPop Nigeria 2020](https://data.humdata.org/dataset/worldpop-population-counts-for-nigeria) |
| `data/raw/week12/*` | Synthetic teaching DEM/scene for guided Rasterio scripts | Course teaching pack |

## Week 14 pipeline inputs specifically

- Polygons: `amac_analysis_ready.gpkg` layer `amac_wards`
- Points: `amac_analysis_ready.gpkg` layer `amac_health_facilities`
- Name-joined table: `abujawards.csv`
- Raster: `ndvi_amac.tif`
