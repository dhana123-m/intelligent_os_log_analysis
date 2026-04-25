import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
import time
import joblib
from collections import deque
from datetime import datetime, timedelta
from database.db_config import get_connection

# Load models
failure_model = joblib.load("ml_models/models/failure_model.pkl")
anomaly_model = joblib.load("ml_models/models/anomaly_model.pkl")

LOG_FILE = "data/processed_logs/parsed_logs.csv"

processed_rows = 0
failed_login_times = deque()  # store recent failed login timestamps

print("🔄 Realtime log monitoring with SECURITY enabled...")

while True:
    df = pd.read_csv(LOG_FILE)
    new_logs = df.iloc[processed_rows:]

    if not new_logs.empty:
        for _, row in new_logs.iterrows():

            if pd.isna(row["event_id"]):
                continue
            try:
                event_id = int(row["event_id"])
            except:
                continue    
            message = str(row["message"])
            message_length = len(message)

            timestamp = pd.to_datetime(row["timestamp"], errors="coerce")
            if pd.isna(timestamp):
                timestamp = datetime.now()

            hour = timestamp.hour

            sample = pd.DataFrame([{
                "event_id": event_id,
                "message_length": message_length,
                "hour": hour
            }])

            # ML Predictions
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

            conn = get_connection()
            cursor = conn.cursor()

            # Insert prediction
            cursor.execute("""
                INSERT INTO predictions
                (event_id, message_length, hour, system_failure, suspicious_event, severity)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                event_id,
                message_length,
                hour,
                system_failure,
                suspicious_event,
                severity
            ))

            # -------------------------
            # SECURITY FEATURE 1
            # Failed Login Detection
            # -------------------------
            if event_id == 4625:
                cursor.execute("""
                    INSERT INTO alerts (alert_type, description, severity, category)
                    VALUES (%s, %s, %s, %s)
                """, (
                    "SECURITY ALERT",
                    "Failed login attempt detected (EventID 4625)",
                    "HIGH",
                    "SECURITY"
                ))

                # Add timestamp for brute force tracking
                failed_login_times.append(timestamp)

            # -------------------------
            # SECURITY FEATURE 2
            # Brute Force Detection
            # -------------------------
            # Remove timestamps older than 1 minute
            one_minute_ago = datetime.now() - timedelta(minutes=1)
            while failed_login_times and failed_login_times[0] < one_minute_ago:
                failed_login_times.popleft()

            # If 5 or more failed logins in last minute
            if len(failed_login_times) >= 5:
                cursor.execute("""
                    INSERT INTO alerts (alert_type, description, severity, category)
                    VALUES (%s, %s, %s, %s)
                """, (
                    "BRUTE FORCE ATTACK",
                    "5+ failed login attempts detected within 1 minute",
                    "CRITICAL",
                    "BRUTE_FORCE"
                ))

                failed_login_times.clear()

            conn.commit()
            cursor.close()
            conn.close()

            print(f"Processed EventID {event_id}")

        processed_rows = len(df)

    time.sleep(5)
