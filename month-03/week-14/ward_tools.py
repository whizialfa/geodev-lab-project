"""Reusable helpers for the AMAC healthcare access pipeline."""

from __future__ import annotations

import logging
import re
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

import map_preferences as prefs

logger = logging.getLogger("amac_pipeline")


def clean_name(name: object) -> str:
    """Normalise a ward name so attribute joins survive spelling quirks."""
    text = str(name).strip().upper().replace("-", " ")
    text = text.replace("CENTER", "CENTRE")
    text = re.sub(r"\s+\d+$", "", text)
    return text


def load_wards(path: Path, layer: str | None = None) -> gpd.GeoDataFrame:
    """Load ward polygons and keep a stable ward name column."""
    wards = gpd.read_file(path, layer=layer) if layer else gpd.read_file(path)
    name_col = next(
        (c for c in ("ward", "ward_name", "wardname", "name") if c in wards.columns),
        None,
    )
    if name_col is None:
        raise ValueError(f"No ward name column in {path}")
    if name_col != "ward":
        wards = wards.rename(columns={name_col: "ward"})
    wards["join_key"] = wards["ward"].map(clean_name)
    logger.info("Loaded %s wards from %s", len(wards), path)
    return wards


def load_facilities_csv(path: Path, lon_col: str = "longitude", lat_col: str = "latitude") -> gpd.GeoDataFrame:
    """Build facility points from a coordinate CSV in EPSG:4326."""
    table = pd.read_csv(path)
    missing = {lon_col, lat_col} - set(table.columns)
    if missing:
        raise ValueError(f"Facility CSV missing columns: {', '.join(sorted(missing))}")
    facilities = gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table[lon_col], table[lat_col]),
        crs="EPSG:4326",
    )
    logger.info("Loaded %s facilities from %s", len(facilities), path)
    return facilities


def load_facilities_layer(path: Path, layer: str | None = None) -> gpd.GeoDataFrame:
    """Load a facility point layer from a GeoPackage."""
    facilities = gpd.read_file(path, layer=layer) if layer else gpd.read_file(path)
    if facilities.geometry.isna().all():
        raise ValueError(f"No geometries in facility layer {path}")
    logger.info("Loaded %s facilities from %s", len(facilities), path)
    return facilities


def join_population_table(wards: gpd.GeoDataFrame, table_path: Path) -> gpd.GeoDataFrame:
    """Join a population CSV to wards by cleaned ward name."""
    pop = pd.read_csv(table_path)
    if "ward" not in pop.columns or "pop_2020" not in pop.columns:
        raise ValueError("Population table needs ward and pop_2020 columns")
    pop = pop.copy()
    pop["join_key"] = pop["ward"].map(clean_name)
    pop["pop_2020"] = (
        pop["pop_2020"].astype(str).str.replace(",", "", regex=False).astype(int)
    )
    joined = wards.merge(pop[["join_key", "pop_2020"]], on="join_key", how="left")
    matched = int(joined["pop_2020"].notna().sum())
    logger.info("Population join matched %s of %s wards", matched, len(joined))
    return joined


def count_facilities_in_wards(
    wards: gpd.GeoDataFrame, facilities: gpd.GeoDataFrame
) -> gpd.GeoDataFrame:
    """Count facilities inside each ward with a spatial join, filling empty wards with 0."""
    joined = gpd.sjoin(
        facilities[["geometry"]],
        wards[["ward", "geometry"]],
        how="inner",
        predicate="within",
    )
    counts = joined.groupby("ward").size().rename("n_facilities")
    out = wards.merge(counts, on="ward", how="left")
    out["n_facilities"] = out["n_facilities"].fillna(0).astype(int)
    logger.info(
        "Spatial facility count: %s points fell in wards (of %s)",
        int(out["n_facilities"].sum()),
        len(facilities),
    )
    return out


def nearest_facility_distance(
    wards: gpd.GeoDataFrame, facilities: gpd.GeoDataFrame
) -> gpd.GeoDataFrame:
    """Attach mean nearest-facility distance (metres) from each ward centroid."""
    centroids = wards[["ward", "geometry"]].copy()
    centroids["geometry"] = centroids.geometry.centroid
    nearest = gpd.sjoin_nearest(
        centroids,
        facilities[["geometry"]],
        how="left",
        distance_col="nearest_facility_m",
    )
    # Ties can duplicate centroids; keep the shortest distance per ward.
    nearest = (
        nearest.sort_values("nearest_facility_m")
        .drop_duplicates(subset=["ward"], keep="first")
    )
    out = wards.merge(nearest[["ward", "nearest_facility_m"]], on="ward", how="left")
    out["nearest_facility_m"] = out["nearest_facility_m"].round(1)
    logger.info(
        "Nearest facility distances range %.1f–%.1f m",
        float(out["nearest_facility_m"].min()),
        float(out["nearest_facility_m"].max()),
    )
    return out


def mean_raster_by_polygon(
    wards: gpd.GeoDataFrame, raster_path: Path, value_name: str = "mean_ndvi"
) -> gpd.GeoDataFrame:
    """Compute a masked mean raster value for every ward polygon."""
    rows: list[dict[str, object]] = []
    with rasterio.open(raster_path) as src:
        polygons = wards.to_crs(src.crs)
        for _, ward in polygons.iterrows():
            try:
                cells, _ = mask(src, [ward.geometry], crop=True, nodata=np.nan)
            except ValueError:
                rows.append({"ward": ward["ward"], value_name: np.nan, "raster_cells": 0})
                continue
            band = np.ma.masked_invalid(cells[0].astype("float32"))
            if band.count() == 0:
                rows.append({"ward": ward["ward"], value_name: np.nan, "raster_cells": 0})
                continue
            rows.append(
                {
                    "ward": ward["ward"],
                    value_name: round(float(band.mean()), 4),
                    "raster_cells": int(band.count()),
                }
            )
    stats = pd.DataFrame(rows)
    out = wards.merge(stats, on="ward", how="left")
    logger.info("Raster zonal means written for %s wards from %s", len(stats), raster_path)
    return out


def make_choropleth_map(wards: gpd.GeoDataFrame, output_path: Path) -> None:
    """Save a matplotlib choropleth PNG with a legend (Classroom-safe map output)."""
    bounds = [0.0] + [float(upper) for upper, _rgb, _label in prefs.PRESSURE_CLASSES]
    colors = [tuple(c / 255 for c in rgb) for _upper, rgb, _label in prefs.PRESSURE_CLASSES]
    labels = [label for _upper, _rgb, label in prefs.PRESSURE_CLASSES]
    cmap = ListedColormap(colors)
    norm = BoundaryNorm(bounds, cmap.N)

    plot_gdf = wards.to_crs(epsg=3857)
    fig, ax = plt.subplots(figsize=(8, 9))
    plot_gdf.plot(
        column=prefs.PRESSURE_FIELD,
        cmap=cmap,
        norm=norm,
        linewidth=0.8,
        edgecolor="#333333",
        ax=ax,
        legend=False,
    )
    for _, row in plot_gdf.iterrows():
        point = row.geometry.representative_point()
        ax.annotate(
            str(row[prefs.LABEL_FIELD]),
            xy=(point.x, point.y),
            ha="center",
            va="center",
            fontsize=8,
            color="#111111",
        )
    ax.set_title(f"{prefs.TITLE}\n{prefs.SUBTITLE}", fontsize=12)
    ax.set_axis_off()
    handles = [
        Patch(facecolor=color, edgecolor="#333333", label=label)
        for color, label in zip(colors, labels)
    ]
    ax.legend(
        handles=handles,
        title=prefs.LEGEND_TITLE,
        loc="lower left",
        frameon=True,
        fontsize=8,
        title_fontsize=9,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote map %s", output_path)

