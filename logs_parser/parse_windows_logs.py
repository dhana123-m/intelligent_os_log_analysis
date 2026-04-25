import pandas as pd

input_file = "data/raw_logs/windows_logs.csv"
output_file = "data/processed_logs/parsed_logs.csv"

# Read CSV safely (Windows Event Viewer compatible)
df = pd.read_csv(
    input_file,
    encoding="utf-8",
    engine="python"
)

print("Original columns:", df.columns.tolist())

# Try common Windows Event Viewer columns
possible_cols = {
    "level": ["Level"],
    "timestamp": ["Date and Time", "TimeCreated"],
    "source": ["Source"],
    "event_id": ["Event ID", "EventID"]
}

parsed = {}

for key, options in possible_cols.items():
    for col in options:
        if col in df.columns:
            parsed[key] = df[col]
            break

# Build clean dataframe
clean_df = pd.DataFrame(parsed)

# Drop rows where all values are missing
clean_df = clean_df.dropna(how="all")

# Create synthetic message (guaranteed non-empty)
clean_df["message"] = (
    clean_df["level"].astype(str) + " | " +
    clean_df["source"].astype(str) + " | EventID=" +
    clean_df["event_id"].astype(str)
)

clean_df.to_csv(output_file, index=False)

print("✅ Parsed rows:", len(clean_df))
print("✅ Columns:", clean_df.columns.tolist())
