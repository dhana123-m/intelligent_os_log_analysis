import pandas as pd
import re

df = pd.read_csv("data/datasets/training_data.csv")

patterns = ["failed", "denied", "error", "crash"]

results = {}

for p in patterns:
    results[p] = df['message'].str.contains(p, case=False).sum()

print(results)
