import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

# Load dataset
df = pd.read_csv("data/datasets/training_data.csv")

# Features
X = df[["event_id", "message_length", "hour"]]
y = (df["level"].str.lower() == "error").astype(int)

# Load trained model
model = joblib.load("ml_models/models/failure_model.pkl")

# Predictions
y_pred = model.predict(X)

# Accuracy
accuracy = accuracy_score(y, y_pred)
print("✅ Model Accuracy:", round(accuracy * 100, 2), "%")

# Confusion Matrix
cm = confusion_matrix(y, y_pred)
print("\nConfusion Matrix:\n", cm)

# Classification Report
print("\nClassification Report:\n")
print(classification_report(y, y_pred))

# Plot confusion matrix
plt.figure(figsize=(5,4))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.savefig("reports/confusion_matrix.png")
plt.show()

# -----------------------------
# Anomaly Detection Summary
# -----------------------------
anomaly_model = joblib.load("ml_models/models/anomaly_model.pkl")

anomaly_preds = anomaly_model.predict(X)

anomaly_count = (anomaly_preds == -1).sum()
normal_count = (anomaly_preds == 1).sum()

print("\nAnomaly Detection Summary:")
print("Anomalies detected:", anomaly_count)
print("Normal events:", normal_count)

plt.figure(figsize=(5,4))
plt.bar(["Normal", "Anomaly"], [normal_count, anomaly_count])
plt.title("Anomaly Detection Summary")
plt.savefig("reports/anomaly_summary.png")
plt.show()
