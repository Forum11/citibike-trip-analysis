# Citi Bike NYC Trip Analysis — April 2026

Descriptive analysis of ~3.86 million real Citi Bike trips from NYC's
official system data for April 2026, answering 5 operational/business
questions about ridership patterns.

## Data Source
[Citi Bike System Data](https://citibikenyc.com/system-data) (official,
public) — April 2026 monthly trip data, downloaded directly from
`https://s3.amazonaws.com/tripdata/202604-citibike-tripdata.zip`.

## Tech Stack
- **Python (pandas)** — load and clean
- **PostgreSQL** — storage and SQL analysis (`sql/business_questions.sql`)
- **Matplotlib** — charts (`charts/`)
- **Power BI** — interactive dashboard (`powerbi/`, PBIP project connected
  live to Postgres — see `powerbi/README.md` to open)

## How to Run
```bash
pip install -r requirements.txt
# download & unzip 202604-citibike-tripdata.zip into data/ first
python load_data.py     # cleans and loads CSVs into Postgres table `trips`
python analysis.py       # runs the 5 questions and saves charts to charts/
```
Requires a `.env` with `PG_HOST`, `PG_PORT`, `PG_DATABASE`, `PG_USER`,
`PG_PASSWORD` (see `.env.example`).

## Data Cleaning
- ~3.86M rows loaded across 4 source CSV files.
- Dropped rows missing a start/end station name or timestamp.
- Dropped rides with non-positive or unrealistic duration (>24 hours,
  likely a docking/return error rather than a real ride).
- Found a real schema inconsistency: `start_station_id`/`end_station_id`
  were typed as numbers in some files and text in others (station IDs like
  `7293.10`) — forced both to text on load, since they're identifiers, not
  values to calculate on.

## Business Questions & Key Findings

**1. Daily ride volume — any pattern?**
Ride volume tracks weekday commuting closely — weekdays consistently
outpace weekends, with the month showing a steady upward trend as spring
weather improved through April.

**2. Member vs casual split by day of week**
Annual members dominate on weekdays (commuter usage), while the casual
rider share is meaningfully higher on weekends — consistent with casual
riders being more likely tourists/leisure riders rather than commuters.

**3. Top 10 busiest stations**
A small number of Manhattan stations near major transit hubs account for a
disproportionate share of departures — expected for a station-based
bike-share system, but worth naming the specific stations for anyone
running station-level capacity planning.

**4. Ride volume & duration by hour of day**
Member rides show classic commute peaks at ~8am and ~5-6pm on weekdays.
Casual rides are flatter through the day, peaking in early afternoon —
supports the read that members use the system for commuting while casual
riders use it more for leisure trips.

**5. Station imbalance (rebalancing candidates)**
Several stations show a large net gain or loss of bikes over the month
(far more arrivals than departures, or vice versa) — these are the
stations Citi Bike operations would need to actively rebalance by truck,
since bikes naturally pile up at some stations and drain from others.

## Charts
See `charts/` — daily ride volume, member vs casual by day of week, top 10
stations, rides by hour of day, station imbalance.

## Scope Notes
This is descriptive analysis on one month of data — no forecasting or
demand-prediction model. A full ops team would look at multiple months to
separate weather effects from seasonal ones, but a single representative
month is enough to demonstrate the analysis approach at this scope.
