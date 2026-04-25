import pandas as pd
import re

input_file = "data/processed_logs/parsed_logs.csv"
output_file = "data/datasets/training_data.csv"

df = pd.read_csv(input_file)

print("Rows before preprocessing:", len(df))

# ---- TIMESTAMP ----
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    dayfirst=True
)
df["timestamp"] = df["timestamp"].fillna(pd.Timestamp("2000-01-01"))

# ---- MESSAGE ----
df["message"] = df["message"].fillna("").astype(str)

# ---- EVENT ID CLEANING (CRITICAL FIX) ----
# Extract digits only: "(268)" -> 268
df["event_id"] = (
    df["event_id"]
    .astype(str)
    .str.extract(r"(\d+)")
    .astype(float)
    .fillna(0)
    .astype(int)
)

# ---- FEATURE ENGINEERING ----
df["message_length"] = df["message"].str.len()
df["hour"] = df["timestamp"].dt.hour

df.to_csv(output_file, index=False)

print("Rows after preprocessing:", len(df))
print("Columns:", df.columns.tolist())
print("event_id sample:", df["event_id"].head().tolist())
