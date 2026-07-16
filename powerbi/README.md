# Citi Bike Power BI Dashboard (PBIP)

This is a Power BI Project (PBIP) — the folder-based, text/JSON-and-TMDL
source format for Power BI, built to connect live to the `citibike` Postgres
database created by `../load_data.py`.

## How to open

1. Install **Power BI Desktop** (Windows, or via Parallels/VM on Mac).
2. Enable required preview features (one-time): **File > Options and
   settings > Options > Preview features**, check:
   - Power BI Project (.pbip) save option
   - Store semantic model using TMDL format
   - Store reports using enhanced metadata format (PBIR)

   Restart Desktop after enabling.
3. Open `CitiBikeAnalysis.pbip`.
4. On first open, Power BI will ask you to enter PostgreSQL credentials for
   `localhost:5432` — use your Postgres username/password.
5. If your Postgres isn't on `localhost:5432` or the database isn't named
   `citibike`, update the **Server**/**Database** parameters: **Transform
   data > Edit Parameters**.

## What's in the model
One table, `Trips`, imported directly from the `trips` table in Postgres —
matches the single flat table the loader creates (no separate dimension
tables exist in the source, so none were invented here).

**Measures:** Total Rides, Avg Trip Duration (min), % Member Rides, %
Casual Rides, Electric Bike Rides.

**Calculated columns:** Duration Minutes, Day of Week (+ sort-by Day of Week
Number), Hour of Day — derived from `started_at`/`ended_at` since the raw
table only has timestamps, not pre-split date parts.

## Pages
- **Overview** — KPI cards (Total Rides, Avg Duration, % Member Rides),
  member vs casual rides by day of week, rides by hour of day.
- **Stations** — top start stations by departures, bike type by rider type.

## Notes
- The "Top Stations" bar chart shows all stations by default — right-click
  the visual and add a Top N filter (e.g. top 10) if you want to match the
  matplotlib chart in `../charts/03_top_start_stations.png` exactly.
- Station-level departure/arrival imbalance (from the Python analysis) isn't
  reproduced here — it needs a two-directional join (departures at a
  station vs arrivals at the same station) that's simpler to express in SQL/
  pandas than in a single-table Power BI model. See
  `../sql/business_questions.sql` Q5 for that analysis.
