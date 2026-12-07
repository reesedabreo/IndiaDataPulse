
import pandas as pd
import json
import glob
import os

# Find latest CPCB AQI file
files = glob.glob("data/raw/aqi_*.json")

source = "CPCB"

# Fallback to OpenAQ if no CPCB files exist
if not files:
    files = glob.glob("data/raw/openaq_*.json")
    source = "OpenAQ"

if not files:
    raise FileNotFoundError("No AQI or OpenAQ raw JSON files found.")

latest_file = max(files, key=os.path.getmtime)

print("Source:", source)
print("Reading:", latest_file)

with open(latest_file, "r", encoding="utf-8") as f:
    data = json.load(f)

# CPCB API returns a dictionary containing records
if source == "CPCB":
    records = data.get("records", [])
else:
    records = data

if not records:
    raise ValueError("Raw JSON contains no measurements.")

print("Raw records:", len(records))

df = pd.json_normalize(records)

if source == "CPCB":

    df = df.rename(columns={
        "country": "country",
        "state": "state",
        "city": "city",
        "station": "station",
        "last_update": "measurement_datetime",
        "latitude": "latitude",
        "longitude": "longitude",
        "pollutant_id": "pollutant",
        "min_value": "min_value",
        "max_value": "max_value",
        "avg_value": "avg_value"
    })

    columns = [
        "country", "state", "city", "station",
        "measurement_datetime", "latitude", "longitude",
        "pollutant", "min_value", "max_value", "avg_value"
    ]

else:

    df = df.rename(columns={
        "sensorsId": "sensor_id",
        "locationsId": "location_id",
        "datetime.utc": "measurement_datetime",
        "datetime.local": "local_datetime",
        "coordinates.latitude": "latitude",
        "coordinates.longitude": "longitude"
    })

    columns = [
        "location_id", "location_name", "sensor_id",
        "value", "measurement_datetime", "local_datetime",
        "latitude", "longitude"
    ]

df = df.loc[:, ~df.columns.duplicated()]
df = df[[c for c in columns if c in df.columns]].copy()

# Convert numeric columns
numeric_columns = [
    "value", "latitude", "longitude",
    "location_id", "sensor_id",
    "min_value", "max_value", "avg_value"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert timestamp
if "measurement_datetime" in df.columns:
    df["measurement_datetime"] = pd.to_datetime(
        df["measurement_datetime"],
        errors="coerce",
        utc=True
    )

before_cleaning = len(df)

# Drop rows missing meaningful measurement values
if source == "CPCB":
    df.dropna(subset=["avg_value"], inplace=True)
else:
    required = [c for c in ["value", "location_id"] if c in df.columns]
    df.dropna(subset=required, inplace=True)

df.drop_duplicates(inplace=True)

if "measurement_datetime" in df.columns:
    df.sort_values("measurement_datetime", inplace=True)

df.reset_index(drop=True, inplace=True)

os.makedirs("data/processed", exist_ok=True)

output_file = "data/processed/air_quality_cleaned.csv"
df.to_csv(output_file, index=False)

print("\n========== CLEANING SUMMARY ==========")
print("Source:", source)
print("Raw records:", len(records))
print("Clean records:", len(df))
print("Removed records:", before_cleaning - len(df))
print("Output:", output_file)

print("\n========== DATA PREVIEW ==========")
print(df.head())

print("\nCleaning completed successfully!")
