import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

# Load training data
df = pd.read_csv("data/datasets/training_data.csv")

# Select features (same as failure model)
X = df[["event_id", "message_length", "hour"]]

# Train Isolation Forest
anomaly_model = IsolationForest(
    n_estimators=100,
    contamination=0.05,   # 5% anomalies
    random_state=42
)

anomaly_model.fit(X)

# Save model
joblib.dump(anomaly_model, "ml_models/models/anomaly_model.pkl")

print("✅ Anomaly detection model trained successfully")
