from __future__ import annotations

import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd


week_dir = Path(__file__).resolve().parent
input_dir = week_dir / "data" / "raw" / "challenge_points"
output_dir = week_dir / "data" / "processed" / "challenge_points"
summary_path = week_dir / "my_batch_summary.csv"
log_path = week_dir / "my_batch_run.log"

output_dir.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("week13_my_batch")
logger.setLevel(logging.INFO)
logger.handlers.clear()
handler = logging.FileHandler(log_path, mode="w")
handler.setFormatter(logging.Formatter("%(levelname)s,%(message)s"))
logger.addHandler(handler)


def convert_csv(csv_path: Path) -> dict[str, object]:
    table = pd.read_csv(csv_path)

    needed = {"latitude", "longitude"}
    missing = needed - set(table.columns)
    if missing:
        raise ValueError(
            f"Missing columns: {', '.join(sorted(missing))}. "
            "This file was left broken on purpose to test the batch log."
        )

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
        "note": "converted to points",
        "output_path": str(output_path.relative_to(week_dir)),
    }


def main() -> None:
    rows: list[dict[str, object]] = []

    for csv_path in sorted(input_dir.glob("*.csv")):
        try:
            result = convert_csv(csv_path)
            logger.info("%s,%s,%s", csv_path.name, result["status"], result["note"])
        except Exception as exc:
            result = {
                "file_name": csv_path.name,
                "rows": 0,
                "status": "failed",
                "note": str(exc),
                "output_path": "",
            }
            logger.error("%s,failed,%s", csv_path.name, exc)
        rows.append(result)

    summary = pd.DataFrame(rows)
    summary.to_csv(summary_path, index=False)

    ok = (summary["status"] == "ok").sum()
    failed = (summary["status"] == "failed").sum()
    print(f"Processed {len(summary)} files: {ok} ok, {failed} failed")
    print(f"Summary: {summary_path}")
    print(f"Log: {log_path}")


if __name__ == "__main__":
    main()
