import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from flask import Flask, request, jsonify
from flask_cors import CORS

import pandas as pd
import numpy as np
from models.detect import AnomalyDetector


app = Flask(__name__)
CORS(app)

# Initialize detector
detector = AnomalyDetector()

# Load engineered dataset to feed historical logs for metrics dashboard
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
df_metrics = pd.read_csv(os.path.join(BASE_DIR, "..", "data", "server_metrics.csv"))


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.json
    if not data:
        return jsonify({"error": "No JSON payload provided"}), 400
        
    required_fields = [
        "cpu_utilization", "memory_utilization", "disk_io_read", 
        "disk_io_write", "network_in", "network_out", 
        "active_connections", "request_rate"
    ]
    
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required metric: {field}"}), 400
            
    # Normalize inputs to correct types
    raw_dict = {
        "cpu_utilization": float(data["cpu_utilization"]),
        "memory_utilization": float(data["memory_utilization"]),
        "disk_io_read": float(data["disk_io_read"]),
        "disk_io_write": float(data["disk_io_write"]),
        "network_in": float(data["network_in"]),
        "network_out": float(data["network_out"]),
        "active_connections": int(data["active_connections"]),
        "request_rate": int(data["request_rate"])
    }
    
    res = detector.predict_instance(raw_dict)
    return jsonify(res)

@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    # Return overall stats
    total_logs = len(df_metrics)
    anomalies_count = int(df_metrics["is_anomaly"].sum())
    anomaly_rate = round(anomalies_count / total_logs, 4)
    
    # Calculate health per server
    servers = list(df_metrics["server_id"].unique())
    server_health = {}
    for srv in servers:
        srv_data = df_metrics[df_metrics["server_id"] == srv]
        srv_anomalies = int(srv_data["is_anomaly"].sum())
        # Health score drops if anomalies are high
        health_score = max(0, 100 - int((srv_anomalies / len(srv_data)) * 300))
        
        # Get latest metrics
        latest_row = srv_data.iloc[-1]
        server_health[srv] = {
            "health": health_score,
            "status": "Online" if health_score > 85 else ("Degraded" if health_score > 60 else "Critical"),
            "cpu": float(latest_row["cpu_utilization"]),
            "memory": float(latest_row["memory_utilization"]),
            "active_connections": int(latest_row["active_connections"]),
            "request_rate": int(latest_row["request_rate"])
        }
        
    # Get last 30 intervals aggregated anomalies count
    df_metrics["time_dt"] = pd.to_datetime(df_metrics["timestamp"])
    recent_trend = df_metrics.groupby("timestamp")["is_anomaly"].sum().reset_index().tail(20)
    trend_data = [
        {"time": row["timestamp"].split(" ")[1], "anomalies": int(row["is_anomaly"])}
        for _, row in recent_trend.iterrows()
    ]
    
    return jsonify({
        "total_records_analyzed": total_logs,
        "anomalies_detected": anomalies_count,
        "anomaly_rate": anomaly_rate,
        "server_status": server_health,
        "recent_anomaly_trend": trend_data
    })

@app.route("/api/raw_logs", methods=["GET"])
def get_raw_logs():
    limit = int(request.args.get("limit", 15))
    # Return last N logs containing some anomalies as well
    logs_slice = df_metrics.tail(limit * 3).sample(limit).sort_values(by="timestamp", ascending=False)
    
    result = []
    for _, row in logs_slice.iterrows():
        result.append({
            "timestamp": row["timestamp"],
            "server_id": row["server_id"],
            "cpu_utilization": float(row["cpu_utilization"]),
            "memory_utilization": float(row["memory_utilization"]),
            "network_out": float(row["network_out"]),
            "request_rate": int(row["request_rate"]),
            "is_anomaly": int(row["is_anomaly"]),
            "anomaly_class": str(row["anomaly_class"])
        })
    return jsonify(result)

if __name__ == "__main__":
    # In Windows, we can run on local host port 5000
    app.run(host="0.0.0.0", port=5000, debug=False)
