from __future__ import annotations

import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd


week_dir = Path(__file__).resolve().parent
repo_root = week_dir.parent.parent
input_dir = week_dir / "data" / "raw" / "lga_points"
output_dir = repo_root / "data" / "processed" / "lga_points"
summary_path = week_dir / "batch_summary.csv"
log_path = week_dir / "batch_run.log"

output_dir.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("week13_batch_convert")
logger.setLevel(logging.INFO)
logger.handlers.clear()
handler = logging.FileHandler(log_path, mode="w")
handler.setFormatter(logging.Formatter("%(levelname)s,%(message)s"))
logger.addHandler(handler)


def standardise_columns(table: pd.DataFrame, csv_path: Path) -> tuple[pd.DataFrame, str]:
    renamed = table.copy()
    note = "standard columns"

    if csv_path.stem == "egbeda_points":
        renamed = renamed.rename(columns={"lat": "latitude", "lon": "longitude"})
        note = "Egbeda fix applied: lat/lon renamed to latitude/longitude"

    needed = {"latitude", "longitude"}
    missing = needed - set(renamed.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")

    return renamed, note


def convert_csv(csv_path: Path) -> dict[str, object]:
    table = pd.read_csv(csv_path)
    table, note = standardise_columns(table, csv_path)

    gdf = gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table["longitude"], table["latitude"]),
        crs="EPSG:4326",
    )

    output_path = output_dir / f"{csv_path.stem}.gpkg"
    gdf.to_file(output_path, layer=csv_path.stem, driver="GPKG")

    return {
        "file_name": csv_path.name,
        "rows": len(gdf),
        "status": "ok",
        "note": note,
        "output_path": str(output_path.relative_to(repo_root)),
    }


def main() -> None:
    rows: list[dict[str, object]] = []

    for csv_path in sorted(input_dir.glob("*.csv")):
        try:
            result = convert_csv(csv_path)
            logger.info("%s,%s,%s", csv_path.name, result["status"], result["note"])
        except Exception as exc:  # pragma: no cover - logged for batch transparency
            result = {
                "file_name": csv_path.name,
                "rows": 0,
                "status": "failed",
                "note": str(exc),
                "output_path": "",
            }
            logger.error("%s,failed,%s", csv_path.name, exc)
        rows.append(result)

    pd.DataFrame(rows).to_csv(summary_path, index=False)
    print(f"Processed {len(rows)} files")
    print(f"Summary: {summary_path}")
    print(f"Log: {log_path}")


if __name__ == "__main__":
    main()
