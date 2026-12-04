# Week 13: batch processing and automation

## What this folder contains

**Guided**

- `paths_demo.py` — prints the Week 13 folders and lists the CSV inputs
- `batch_convert.py` — converts every CSV in `data/raw/lga_points/` to a point GeoPackage
- `batch_summary.csv` and `batch_run.log` — one row / log line per file
- Teaching CSVs: `ibadan_north_points.csv`, `lagelu_points.csv`, and `egbeda_points.csv` (Egbeda uses `lat`/`lon`)

**Challenge (AMAC)**

- `my_batch.py` — same batch pattern on my AMAC facility CSV splits
- `my_batch_summary.csv` and `my_batch_run.log` — includes one deliberate failure
- Challenge CSVs in `data/raw/challenge_points/`

Converted GeoPackages stay local under `data/processed/lga_points/` and `data/processed/challenge_points/`. The summary CSVs and logs are the proof the batch ran.

## How to run

From the repository root:

```bash
uv run month-03/week-13/paths_demo.py
uv run month-03/week-13/batch_convert.py
uv run month-03/week-13/my_batch.py
```

## What broke and what the log said

### Guided: Egbeda column names

`egbeda_points.csv` arrives with `lat` and `lon` instead of `latitude` and `longitude`. Without a rename, GeoPandas would fail or map the wrong columns. `batch_convert.py` applies the Step 4 Egbeda fix: rename `lat`→`latitude` and `lon`→`longitude` before building points.

`batch_run.log` records that success:

```text
INFO,egbeda_points.csv,ok,Egbeda fix applied: lat/lon renamed to latitude/longitude
```

The other two teaching files used standard column names and converted cleanly.

### Challenge: deliberate failure

`amac_broken_xy.csv` uses `x`/`y` on purpose and has no `latitude`/`longitude` columns. `my_batch.py` does **not** rename those columns, so that file fails while the other three AMAC splits succeed. The batch keeps going instead of stopping on the first error.

`my_batch_run.log` says:

```text
ERROR,amac_broken_xy.csv,failed,Missing columns: latitude, longitude. This file was left broken on purpose to test the batch log.
INFO,amac_hospitals.csv,ok,converted to points
INFO,amac_primary.csv,ok,converted to points
INFO,amac_secondary.csv,ok,converted to points
```

`my_batch_summary.csv` matches that: one `failed` row and three `ok` rows (25, 40 and 30 points).

## What I found

A batch job is only useful if each file is logged. The Egbeda rename belongs in code so the next run does not need a hand edit. Leaving one broken AMAC file shows the other conversions still finish and the log names the exact missing columns.
