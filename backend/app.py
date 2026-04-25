import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from flask import Flask, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
from database.db_config import get_connection

app = Flask(__name__)
CORS(app)

# Load models
failure_model = joblib.load("ml_models/models/failure_model.pkl")
anomaly_model = joblib.load("ml_models/models/anomaly_model.pkl")


@app.route("/")
def home():
    return "Intelligent OS Log Analysis System Running"


@app.route("/predict-test")
def predict_test():
    sample = pd.DataFrame([{
        "event_id": 7036,
        "message_length": 120,
        "hour": 10
    }])

    failure_pred = failure_model.predict(sample)[0]
    anomaly_pred = anomaly_model.predict(sample)[0]

    system_failure = "YES" if failure_pred == 1 else "NO"
    suspicious_event = "YES" if anomaly_pred == -1 else "NO"

    # Severity Logic
    if system_failure == "YES" and suspicious_event == "YES":
        severity = "CRITICAL"
    elif system_failure == "YES":
        severity = "HIGH"
    elif suspicious_event == "YES":
        severity = "MEDIUM"
    else:
        severity = "LOW"

    # Store in database
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions
        (event_id, message_length, hour, system_failure, suspicious_event, severity)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        int(sample["event_id"][0]),
        int(sample["message_length"][0]),
        int(sample["hour"][0]),
        system_failure,
        suspicious_event,
        severity
    ))

    # Insert alerts if needed
    if system_failure == "YES":
        cursor.execute("""
            INSERT INTO alerts (alert_type, description, severity)
            VALUES (%s, %s, %s)
        """, (
            "SYSTEM FAILURE",
            f"Failure predicted for Event ID {sample['event_id'][0]}",
            severity
        ))

    if suspicious_event == "YES":
        cursor.execute("""
            INSERT INTO alerts (alert_type, description, severity)
            VALUES (%s, %s, %s)
        """, (
            "SUSPICIOUS EVENT",
            f"Anomaly detected for Event ID {sample['event_id'][0]}",
            severity
        ))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "system_failure": system_failure,
        "suspicious_event": suspicious_event,
        "severity": severity,
        "status": "Saved to database"
    })


@app.route("/latest-status")
def latest_status():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT system_failure, suspicious_event, severity
        FROM predictions
        ORDER BY created_at DESC
        LIMIT 1
    """)
    prediction = cursor.fetchone()

    cursor.execute("""
        SELECT alert_type, description, severity, created_at
        FROM alerts
        ORDER BY created_at DESC
        LIMIT 1
    """)
    alert = cursor.fetchone()

    cursor.close()
    conn.close()

    return jsonify({
        "prediction": prediction if prediction else {},
        "alert": alert if alert else {}
    })


@app.route("/dashboard-stats")
def dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Total logs
    cursor.execute("SELECT COUNT(*) AS total_logs FROM predictions")
    result = cursor.fetchone()
    total_logs = result["total_logs"] if result else 0

    # Failures
    cursor.execute("SELECT COUNT(*) AS failures FROM predictions WHERE system_failure='YES'")
    result = cursor.fetchone()
    failures = result["failures"] if result else 0

    # Anomalies
    cursor.execute("SELECT COUNT(*) AS anomalies FROM predictions WHERE suspicious_event='YES'")
    result = cursor.fetchone()
    anomalies = result["anomalies"] if result else 0

    # Recent alerts
    cursor.execute("""
        SELECT alert_type, description, severity, created_at
        FROM alerts
        ORDER BY created_at DESC
        LIMIT 10
    """)
    alert_history = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify({
        "total_logs": total_logs,
        "failures": failures,
        "anomalies": anomalies,
        "alerts": alert_history
    })


if __name__ == "__main__":
    app.run(debug=True)
