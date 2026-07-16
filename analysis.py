"""
Citi Bike NYC Trip Analysis — April 2026
Reads the business-question results from Postgres and saves chart PNGs.
"""

import os
from urllib.parse import quote_plus
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

CHARTS_DIR = os.path.join(os.path.dirname(__file__), "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

DATABASE_URL = (
    f"postgresql://{os.getenv('PG_USER')}:{quote_plus(os.getenv('PG_PASSWORD'))}"
    f"@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DATABASE')}"
)
engine = create_engine(DATABASE_URL)

plt.rcParams["figure.autolayout"] = True


def q1_daily_volume():
    df = pd.read_sql("""
        SELECT DATE(started_at) AS ride_date, COUNT(*) AS total_rides
        FROM trips GROUP BY 1 ORDER BY 1
    """, engine)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(df["ride_date"], df["total_rides"], color="#4C72B0")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Rides")
    ax.set_title("Daily Ride Volume — April 2026")
    fig.autofmt_xdate()
    fig.savefig(os.path.join(CHARTS_DIR, "01_daily_volume.png"), dpi=150)
    plt.close(fig)
    print("Q1: daily volume -> saved,", len(df), "days")


def q2_member_vs_casual_by_day():
    df = pd.read_sql("""
        SELECT TRIM(TO_CHAR(started_at, 'Day')) AS day_of_week,
               MIN(EXTRACT(ISODOW FROM started_at)) AS dow_num,
               member_casual, COUNT(*) AS total_rides
        FROM trips GROUP BY 1, member_casual ORDER BY dow_num
    """, engine)
    pivot = df.pivot(index="day_of_week", columns="member_casual", values="total_rides")
    order = df.drop_duplicates("day_of_week").sort_values("dow_num")["day_of_week"]
    pivot = pivot.reindex(order)
    fig, ax = plt.subplots(figsize=(7, 4))
    pivot.plot(kind="bar", stacked=True, ax=ax, color=["#DD8452", "#4C72B0"])
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Total Rides")
    ax.set_title("Member vs Casual Rides by Day of Week")
    fig.savefig(os.path.join(CHARTS_DIR, "02_member_vs_casual_by_day.png"), dpi=150)
    plt.close(fig)
    print("Q2: member vs casual by day -> saved")


def q3_top_stations():
    df = pd.read_sql("""
        SELECT start_station_name, COUNT(*) AS departures
        FROM trips GROUP BY 1 ORDER BY departures DESC LIMIT 10
    """, engine)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(df["start_station_name"], df["departures"], color="#55A868")
    ax.set_xlabel("Departures")
    ax.set_title("Top 10 Busiest Start Stations")
    ax.invert_yaxis()
    fig.savefig(os.path.join(CHARTS_DIR, "03_top_start_stations.png"), dpi=150)
    plt.close(fig)
    print("Q3: top stations -> saved")


def q4_duration_by_hour():
    df = pd.read_sql("""
        SELECT EXTRACT(HOUR FROM started_at) AS hour_of_day, member_casual,
               COUNT(*) AS total_rides,
               AVG(EXTRACT(EPOCH FROM (ended_at - started_at)) / 60) AS avg_duration_min
        FROM trips GROUP BY 1, 2 ORDER BY 1, 2
    """, engine)
    fig, ax1 = plt.subplots(figsize=(9, 4))
    for rider_type, color in [("member", "#4C72B0"), ("casual", "#DD8452")]:
        sub = df[df["member_casual"] == rider_type]
        ax1.plot(sub["hour_of_day"], sub["total_rides"], label=f"{rider_type} rides", color=color)
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Total Rides")
    ax1.set_title("Ride Volume by Hour of Day (Member vs Casual)")
    ax1.legend()
    fig.savefig(os.path.join(CHARTS_DIR, "04_rides_by_hour.png"), dpi=150)
    plt.close(fig)
    print("Q4: rides by hour -> saved")


def q5_station_imbalance():
    df = pd.read_sql("""
        WITH departures AS (
            SELECT start_station_name AS station, COUNT(*) AS depart_count
            FROM trips GROUP BY 1
        ),
        arrivals AS (
            SELECT end_station_name AS station, COUNT(*) AS arrive_count
            FROM trips GROUP BY 1
        )
        SELECT COALESCE(d.station, a.station) AS station,
               COALESCE(a.arrive_count, 0) - COALESCE(d.depart_count, 0) AS net_bikes_gained
        FROM departures d
        FULL OUTER JOIN arrivals a ON d.station = a.station
        ORDER BY ABS(COALESCE(a.arrive_count, 0) - COALESCE(d.depart_count, 0)) DESC
        LIMIT 15
    """, engine)
    colors = ["#55A868" if v > 0 else "#C44E52" for v in df["net_bikes_gained"]]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(df["station"], df["net_bikes_gained"], color=colors)
    ax.set_xlabel("Net Bikes Gained (arrivals - departures)")
    ax.set_title("Top 15 Station Imbalances — Rebalancing Candidates")
    ax.invert_yaxis()
    fig.savefig(os.path.join(CHARTS_DIR, "05_station_imbalance.png"), dpi=150)
    plt.close(fig)
    print("Q5: station imbalance -> saved")


if __name__ == "__main__":
    q1_daily_volume()
    q2_member_vs_casual_by_day()
    q3_top_stations()
    q4_duration_by_hour()
    q5_station_imbalance()
    print(f"\nAll charts saved to {CHARTS_DIR}")
