-- ============================================================
-- Citi Bike NYC Trip Analysis — April 2026
-- Business questions, run against the `trips` table in Postgres
-- ============================================================

-- Q1: What's the ride volume by day, and is there a weekday/weekend pattern?
-- ============================================================
SELECT
    DATE(started_at)                           AS ride_date,
    TO_CHAR(started_at, 'Day')                 AS day_of_week,
    COUNT(*)                                    AS total_rides
FROM trips
GROUP BY 1, 2
ORDER BY 1;


-- Q2: Member vs casual rider split — does it shift by day of week?
-- ============================================================
SELECT
    TRIM(TO_CHAR(started_at, 'Day'))            AS day_of_week,
    member_casual,
    COUNT(*)                                    AS total_rides,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY TRIM(TO_CHAR(started_at, 'Day'))), 1) AS pct_of_day
FROM trips
GROUP BY 1, 2
ORDER BY MIN(EXTRACT(ISODOW FROM started_at)), member_casual;


-- Q3: Top 10 busiest start stations and top 10 busiest end stations
-- ============================================================
SELECT start_station_name, COUNT(*) AS departures
FROM trips
GROUP BY 1
ORDER BY departures DESC
LIMIT 10;

SELECT end_station_name, COUNT(*) AS arrivals
FROM trips
GROUP BY 1
ORDER BY arrivals DESC
LIMIT 10;


-- Q4: Average trip duration by rider type and by hour of day
-- (commute pattern check — spikes at 8am / 6pm?)
-- ============================================================
SELECT
    EXTRACT(HOUR FROM started_at)               AS hour_of_day,
    member_casual,
    COUNT(*)                                    AS total_rides,
    ROUND(AVG(EXTRACT(EPOCH FROM (ended_at - started_at)) / 60)::NUMERIC, 1) AS avg_duration_min
FROM trips
GROUP BY 1, 2
ORDER BY 1, 2;


-- Q5: Station imbalance — which stations have the biggest gap
-- between departures and arrivals (a rebalancing/ops problem)?
-- ============================================================
WITH departures AS (
    SELECT start_station_name AS station, COUNT(*) AS depart_count
    FROM trips
    GROUP BY 1
),
arrivals AS (
    SELECT end_station_name AS station, COUNT(*) AS arrive_count
    FROM trips
    GROUP BY 1
)
SELECT
    COALESCE(d.station, a.station)              AS station,
    COALESCE(d.depart_count, 0)                 AS departures,
    COALESCE(a.arrive_count, 0)                 AS arrivals,
    COALESCE(a.arrive_count, 0) - COALESCE(d.depart_count, 0) AS net_bikes_gained
FROM departures d
FULL OUTER JOIN arrivals a ON d.station = a.station
ORDER BY ABS(COALESCE(a.arrive_count, 0) - COALESCE(d.depart_count, 0)) DESC
LIMIT 15;
