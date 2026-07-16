"""
Loads Citi Bike NYC trip data (April 2026) into PostgreSQL.

Source: official Citi Bike system data (https://s3.amazonaws.com/tripdata/)
Files were downloaded and unzipped into data/ before running this script.
"""

import os
import glob
from urllib.parse import quote_plus
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
TABLE_NAME = "trips"

DATABASE_URL = (
    f"postgresql://{os.getenv('PG_USER')}:{quote_plus(os.getenv('PG_PASSWORD'))}"
    f"@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DATABASE')}"
)

DTYPES = {
    "ride_id": "string",
    "rideable_type": "string",
    "start_station_name": "string",
    "start_station_id": "string",
    "end_station_name": "string",
    "end_station_id": "string",
    "member_casual": "string",
}


def main():
    engine = create_engine(DATABASE_URL)
    files = sorted(glob.glob(os.path.join(DATA_DIR, "*-citibike-tripdata-part*.csv")))
    print(f"Found {len(files)} CSV files to load.")

    total_rows = 0
    for i, f in enumerate(files):
        print(f"Loading {os.path.basename(f)} ...")
        df = pd.read_csv(f, dtype=DTYPES, parse_dates=["started_at", "ended_at"])

        # basic cleaning: drop rides missing a station or timestamp,
        # and rides with non-positive or unrealistic duration (>24h = likely a docking error)
        before = len(df)
        df = df.dropna(subset=["start_station_name", "end_station_name", "started_at", "ended_at"])
        duration_min = (df["ended_at"] - df["started_at"]).dt.total_seconds() / 60
        df = df[(duration_min > 0) & (duration_min < 24 * 60)]
        dropped = before - len(df)
        print(f"  dropped {dropped} rows ({dropped/before:.2%}) on null/invalid duration")

        df.to_sql(
            TABLE_NAME,
            engine,
            if_exists="replace" if i == 0 else "append",
            index=False,
            chunksize=50_000,
            method="multi",
        )
        total_rows += len(df)

    print(f"Done. Loaded {total_rows:,} rows into '{TABLE_NAME}'.")


if __name__ == "__main__":
    main()
