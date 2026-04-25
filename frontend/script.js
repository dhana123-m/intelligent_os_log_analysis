function getPrediction() {
    fetch("http://127.0.0.1:5000/predict-test")
        .then(response => response.json())
        .then(data => {
            console.log("Manual prediction:", data);
        });
}

function fetchDashboardData() {
    fetch("http://127.0.0.1:5000/dashboard-stats")
        .then(response => response.json())
        .then(data => {

            // -------- Update Counters --------
            document.getElementById("totalLogs").innerText = data.total_logs;
            document.getElementById("totalFailures").innerText = data.failures;
            document.getElementById("totalAnomalies").innerText = data.anomalies;

            // -------- Update System Status --------
            if (data.failures > 0) {
                document.getElementById("failure").innerText = "⚠ FAILURE DETECTED";
            } else {
                document.getElementById("failure").innerText = "✅ NORMAL";
            }

            if (data.anomalies > 0) {
                document.getElementById("anomaly").innerText = "🚨 SUSPICIOUS";
            } else {
                document.getElementById("anomaly").innerText = "✅ NORMAL";
            }

            // -------- Update Alert Table --------
            const tableBody = document.querySelector("#alertTable tbody");
            tableBody.innerHTML = "";

            data.alerts.forEach(alert => {
                const severityColor =
                    alert.severity === "CRITICAL" ? "red" :
                    alert.severity === "HIGH" ? "orange" :
                    alert.severity === "MEDIUM" ? "gold" : "green";

                const row = `
                    <tr>
                        <td>${alert.alert_type}</td>
                        <td>${alert.description}</td>
                        <td style="color:${severityColor}; font-weight:bold;">
                            ${alert.severity}
                        </td>
                        <td>${alert.created_at}</td>
                    </tr>
                `;
                tableBody.innerHTML += row;
            });
        })
        .catch(error => console.error("Dashboard error:", error));
}

// Run immediately
fetchDashboardData();

// Auto refresh every 5 seconds
setInterval(fetchDashboardData, 5000);
