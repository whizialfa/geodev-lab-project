"""One-command AMAC healthcare access pipeline for Week 14."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

WEEK_DIR = Path(__file__).resolve().parent
if str(WEEK_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK_DIR))

from ward_tools import (
    count_facilities_in_wards,
    join_population_table,
    load_facilities_layer,
    load_wards,
    mean_raster_by_polygon,
    nearest_facility_distance,
)

# ---------------------------------------------------------------------------
# Settings — my area and question
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = WEEK_DIR / "outputs"

QUESTION = (
    "Which wards in central Abuja (AMAC/Bwari study set) have the fewest mapped "
    "health facilities relative to population, and how does greenness sit beside that pressure?"
)
STUDY_AREA = "Ten study wards in central Abuja (AMAC and Bwari)"

# Ten study wards (AMAC + Bwari) prepared in Month 1 / Week 3.
WARDS_PATH = REPO_ROOT / "data" / "processed" / "amac_analysis_ready.gpkg"
WARDS_LAYER = "amac_wards"
# Point layer (GRID3 facilities clipped to the study). Coordinate CSV alternative:
# data/raw/amac_facilities.csv via load_facilities_csv in ward_tools.
FACILITIES_PATH = REPO_ROOT / "data" / "processed" / "amac_analysis_ready.gpkg"
FACILITIES_LAYER = "amac_health_facilities"
POP_TABLE = REPO_ROOT / "data" / "raw" / "abujawards.csv"
NDVI_RASTER = REPO_ROOT / "data" / "raw" / "week12_amac" / "ndvi_amac.tif"

PROJECT_CRS = 32632  # WGS 84 / UTM zone 32N — metres for Abuja

GPKG_OUT = OUT_DIR / "amac_ward_indicators.gpkg"
CSV_OUT = OUT_DIR / "amac_ward_indicators.csv"
MAP_OUT = OUT_DIR / "amac_people_per_facility.png"
LOG_OUT = OUT_DIR / "pipeline.log"

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
OUT_DIR.mkdir(parents=True, exist_ok=True)
logger = logging.getLogger("amac_pipeline")
logger.setLevel(logging.INFO)
logger.handlers.clear()
formatter = logging.Formatter("%(levelname)s %(message)s")
file_handler = logging.FileHandler(LOG_OUT, mode="w")
file_handler.setFormatter(formatter)
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(formatter)
logger.addHandler(file_handler)
logger.addHandler(stream_handler)


def stage_load():
    """Stage 1 — load polygons, facility coordinates, population table path and raster path."""
    logger.info("STAGE 1 load")
    logger.info("Question: %s", QUESTION)
    wards = load_wards(WARDS_PATH, layer=WARDS_LAYER)
    facilities = load_facilities_layer(FACILITIES_PATH, layer=FACILITIES_LAYER)
    if not POP_TABLE.exists():
        raise FileNotFoundError(POP_TABLE)
    if not NDVI_RASTER.exists():
        raise FileNotFoundError(
            f"Missing NDVI raster {NDVI_RASTER}. Run week-12 my_index.py first."
        )
    return wards, facilities


def stage_prepare(wards, facilities):
    """Stage 2 — reproject to metres and join the population table by ward name."""
    logger.info("STAGE 2 prepare")
    # Drop any pre-joined population fields so the name join is the source of truth.
    drop_cols = [c for c in ("pop_2020", "area_km2", "area_m2", "ward_grid3", "lga") if c in wards.columns]
    wards = wards.drop(columns=drop_cols)
    wards = wards.to_crs(epsg=PROJECT_CRS)
    facilities = facilities.to_crs(epsg=PROJECT_CRS)
    wards["area_km2"] = (wards.geometry.area / 1_000_000).round(2)
    wards = join_population_table(wards, POP_TABLE)
    # Keep only wards that appear in the Month 1 study population table.
    study = wards[wards["pop_2020"].notna()].copy()
    if len(study) == 0:
        raise RuntimeError("Population join matched no wards — check names in abujawards.csv")
    logger.info("Study wards after population join: %s", len(study))
    return study, facilities


def stage_spatial_indicators(wards, facilities):
    """Stage 3 — spatial join counts and nearest-facility distance."""
    logger.info("STAGE 3 spatial indicators")
    wards = count_facilities_in_wards(wards, facilities)
    wards = nearest_facility_distance(wards, facilities)
    wards["people_per_facility"] = (
        wards["pop_2020"] / wards["n_facilities"].replace(0, pd.NA)
    ).round(0)
    return wards


def stage_raster_and_checks(wards):
    """Stage 4 — zonal NDVI and warning checks for impossible results."""
    logger.info("STAGE 4 raster indicators and checks")
    wards = mean_raster_by_polygon(wards, NDVI_RASTER, value_name="mean_ndvi")

    # Check 1: wards with zero clinics make people_per_facility undefined.
    zero_clinics = wards.loc[wards["n_facilities"] == 0, "ward"].tolist()
    if zero_clinics:
        logger.warning(
            "Wards with zero mapped facilities (people_per_facility undefined): %s",
            ", ".join(zero_clinics),
        )

    # Check 2: NDVI outside the plausible -1…1 range means scale/nodata trouble.
    bad_ndvi = wards[
        wards["mean_ndvi"].notna()
        & ((wards["mean_ndvi"] < -1) | (wards["mean_ndvi"] > 1))
    ]
    if len(bad_ndvi):
        logger.warning(
            "mean_ndvi outside -1…1 for: %s",
            ", ".join(bad_ndvi["ward"].astype(str)),
        )
    else:
        logger.info("NDVI check passed: all ward means sit inside -1…1")

    # Check 3: very high people-per-facility flags extreme pressure wards for review.
    high_pressure = wards.loc[wards["people_per_facility"] >= 10000, "ward"].tolist()
    if high_pressure:
        logger.warning(
            "People per facility >= 10,000 (extreme pressure): %s",
            ", ".join(high_pressure),
        )

    # Check 4: ward centroid more than 1.5 km from the nearest clinic looks sparse.
    far = wards.loc[wards["nearest_facility_m"] > 1500, ["ward", "nearest_facility_m"]]
    if len(far):
        detail = ", ".join(
            f"{row.ward} ({row.nearest_facility_m:.0f} m)" for row in far.itertuples()
        )
        logger.warning("Ward centroids farther than 1.5 km from a clinic: %s", detail)

    # Check 5: population join should cover the ten study wards.
    if len(wards) < 10:
        logger.warning(
            "Only %s study wards after join; expected 10 from abujawards.csv",
            len(wards),
        )

    return wards


def _build_qgis_plate() -> None:
    """Export the A3 pressure plate with house labeling/titling via headless QGIS."""
    qgis_python = Path("/Applications/QGIS.app/Contents/MacOS/bin/python3.9")
    plate_script = REPO_ROOT / "scripts" / "build_week14_pressure_plate.py"
    if not qgis_python.exists():
        raise FileNotFoundError(f"QGIS Python not found at {qgis_python}")
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    logger.info("Building QGIS plate with map_preferences labeling/titling")
    subprocess.run(
        [str(qgis_python), str(plate_script)],
        cwd=str(REPO_ROOT),
        env=env,
        check=True,
    )


def stage_write(wards):
    """Stage 5 — write GeoPackage, CSV, QGIS map PNG and leave the log on disk."""
    logger.info("STAGE 5 write outputs")
    indicator_cols = [
        "ward",
        "area_km2",
        "pop_2020",
        "n_facilities",
        "people_per_facility",
        "nearest_facility_m",
        "mean_ndvi",
        "raster_cells",
        "geometry",
    ]
    result = wards[indicator_cols].copy()
    result = result.sort_values("people_per_facility", ascending=False)

    if GPKG_OUT.exists():
        GPKG_OUT.unlink()
    result.to_file(GPKG_OUT, layer="ward_indicators", driver="GPKG")
    result.drop(columns="geometry").to_csv(CSV_OUT, index=False)
    _build_qgis_plate()

    logger.info("Wrote %s", GPKG_OUT.relative_to(REPO_ROOT))
    logger.info("Wrote %s", CSV_OUT.relative_to(REPO_ROOT))
    logger.info("Wrote %s", MAP_OUT.relative_to(REPO_ROOT))
    top = result.iloc[0]
    logger.info(
        "Highest pressure: %s — %s people per facility (%s clinics, pop %s, mean NDVI %s)",
        top["ward"],
        int(top["people_per_facility"]) if pd.notna(top["people_per_facility"]) else "NA",
        int(top["n_facilities"]),
        int(top["pop_2020"]),
        top["mean_ndvi"],
    )
    return result


def main() -> None:
    logger.info("AMAC pipeline start — %s", STUDY_AREA)
    wards, facilities = stage_load()
    wards, facilities = stage_prepare(wards, facilities)
    wards = stage_spatial_indicators(wards, facilities)
    wards = stage_raster_and_checks(wards)
    stage_write(wards)
    logger.info("AMAC pipeline finished")


if __name__ == "__main__":
    main()
