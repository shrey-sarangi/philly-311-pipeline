import sqlite3
import pandas as pd

def load_raw(path):
    """Read the raw 311 CSV into a DataFrame"""""
    return pd.read_csv(path)

def clean(df):
    """cleans up the raw data by turning it into times and removing duplicate IDs"""
    df = df.copy().drop(columns=["media_url", "gdb_geomattr_data", "subject"])
    #takes requested_datetime column and converts each value to a timestamp and then puts it back into the column
    df["requested_datetime"] = pd.to_datetime(df["requested_datetime"], utc=True)
    df["closed_datetime"] = pd.to_datetime(df["closed_datetime"], utc=True)
    #removes rows whose service_request_id has already appeared
    df = df.drop_duplicates(subset="service_request_id")
    #computes the difference in sections between requests and closes, and then finds # days for each value in a new column
    df["days_to_close"] = (df["closed_datetime"] - df["requested_datetime"]).dt.total_seconds() / 86400
    return df

def save_to_sqlite(df, db_path):
    for col in ["requested_datetime", "updated_datetime", "expected_datetime", "closed_datetime"]:
        df[col] = pd.to_datetime(df[col], utc=True).dt.strftime("%Y-%m-%d %H:%M:%S") #format this time as a string like this code
    with sqlite3.connect(db_path) as conn:
        df.to_sql("requests", conn, if_exists="replace", index=False)


if __name__ == "__main__":
    raw = load_raw("data/public_cases_fc.csv")
    cleaned = clean(raw)
    save_to_sqlite(cleaned, "data/philly311.db")
    print(f"Saved {len(cleaned)} rows")