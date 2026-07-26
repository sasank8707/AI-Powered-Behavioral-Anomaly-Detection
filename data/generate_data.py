import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_records=10000, seed=42):
    np.random.seed(seed)
    
    # 5 servers
    servers = [f"srv-0{i}" for i in range(1, 6)]
    
    # Standard parameters for normal server states
    # server: (cpu_mean, mem_mean, disk_read_mean, disk_write_mean, net_in_mean, net_out_mean, conn_mean, req_mean)
    normal_behaviors = {
        "srv-01": (25, 45, 10, 15, 200, 300, 50, 100),
        "srv-02": (35, 55, 15, 20, 400, 600, 120, 240),
        "srv-03": (15, 30, 5, 5, 50, 80, 20, 40),
        "srv-04": (40, 70, 30, 40, 800, 1200, 200, 400),
        "srv-05": (20, 40, 12, 12, 150, 200, 40, 80)
    }
    
    # Generate timestamps starting from 2026-07-26 00:00:00 every 10 seconds
    base_time = pd.Timestamp("2026-07-26 00:00:00")
    timestamps = [base_time + pd.Timedelta(seconds=10*i) for i in range(num_records)]
    
    data = []
    
    for i in range(num_records):
        ts = timestamps[i]
        # Assign servers sequentially to keep it clean
        srv = servers[i % len(servers)]
        
        cpu_m, mem_m, dr_m, dw_m, ni_m, no_m, conn_m, req_m = normal_behaviors[srv]
        
        # Base normal noise
        cpu = np.clip(np.random.normal(cpu_m, 5), 0, 100)
        mem = np.clip(np.random.normal(mem_m, 3), 0, 100)
        dr = np.clip(np.random.normal(dr_m, 2), 0, None)
        dw = np.clip(np.random.normal(dw_m, 3), 0, None)
        ni = np.clip(np.random.normal(ni_m, 50), 0, None)
        no = np.clip(np.random.normal(no_m, 70), 0, None)
        conn = np.clip(np.random.normal(conn_m, 10), 0, None)
        req = np.clip(np.random.normal(req_m, 20), 0, None)
        
        label = 0
        anomaly_type = "normal"
        
        # Inject anomalies (~5% of the data)
        # We inject structured anomalies based on index
        if i % 20 == 0:
            label = 1
            anomaly_choice = (i // 20) % 5
            
            if anomaly_choice == 0:
                # CPU Spike / Mining behavior
                cpu = np.clip(np.random.normal(95, 2), 80, 100)
                anomaly_type = "cpu_spike"
            elif anomaly_choice == 1:
                # Memory Leak
                mem = np.clip(np.random.normal(98, 1), 90, 100)
                anomaly_type = "mem_leak"
            elif anomaly_choice == 2:
                # Data Exfiltration (huge outbound network spike)
                no = np.clip(np.random.normal(no_m * 15, no_m * 2), no_m * 10, None)
                anomaly_type = "data_exfil"
            elif anomaly_choice == 3:
                # Brute force attack / Request flood
                req = np.clip(np.random.normal(req_m * 8, req_m), req_m * 5, None)
                conn = np.clip(np.random.normal(conn_m * 6, conn_m), conn_m * 4, None)
                anomaly_type = "request_flood"
            elif anomaly_choice == 4:
                # Disk failure / massive IO write choke
                dw = np.clip(np.random.normal(dw_m * 12, dw_m * 2), dw_m * 8, None)
                cpu = np.clip(np.random.normal(cpu_m + 30, 5), 0, 100)
                anomaly_type = "disk_choke"
                
        data.append({
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "server_id": srv,
            "cpu_utilization": round(float(cpu), 2),
            "memory_utilization": round(float(mem), 2),
            "disk_io_read": round(float(dr), 2),
            "disk_io_write": round(float(dw), 2),
            "network_in": round(float(ni), 2),
            "network_out": round(float(no), 2),
            "active_connections": int(round(conn)),
            "request_rate": int(round(req)),
            "is_anomaly": label,
            "anomaly_class": anomaly_type
        })
        
    df = pd.DataFrame(data)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/server_metrics.csv", index=False)
    print(f"Generated {num_records} metrics logs to data/server_metrics.csv. Anomalies count: {df['is_anomaly'].sum()}")

if __name__ == "__main__":
    generate_synthetic_data()
