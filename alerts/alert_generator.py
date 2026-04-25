def generate_alert(prediction, anomaly):
    if prediction == 1:
        return "⚠ System Failure Alert"
    if anomaly == -1:
        return "🚨 Suspicious Activity Alert"
    return "Normal"
