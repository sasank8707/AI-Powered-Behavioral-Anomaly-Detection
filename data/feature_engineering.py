import pandas as pd
import numpy as np
import os
import joblib
from sklearn.preprocessing import StandardScaler

def engineer_features(input_path="data/server_metrics.csv", output_path="data/engineered_metrics.csv"):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found: {input_path}")
        
    df = pd.read_csv(input_path)
    
    # Sort values chronologically to calculate rolling metrics correctly
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values(by=['server_id', 'timestamp']).reset_index(drop=True)
    
    feature_cols = [
        "cpu_utilization", "memory_utilization", 
        "disk_io_read", "disk_io_write", 
        "network_in", "network_out", 
        "active_connections", "request_rate"
    ]
    
    # Calculate rolling statistics grouped by server (window size = 6, i.e., 1 minute window for 10s intervals)
    for col in feature_cols:
        # Rolling mean
        df[f"{col}_roll_mean"] = df.groupby('server_id')[col].transform(lambda x: x.rolling(window=6, min_periods=1).mean())
        # Rolling standard deviation (fill NaNs with 0)
        df[f"{col}_roll_std"] = df.groupby('server_id')[col].transform(lambda x: x.rolling(window=6, min_periods=1).std()).fillna(0.0)
        # Delta from rolling mean
        df[f"{col}_diff"] = df[col] - df[f"{col}_roll_mean"]
        
    # Engineered feature list
    engineered_features = []
    for col in feature_cols:
        engineered_features.extend([col, f"{col}_roll_mean", f"{col}_roll_std", f"{col}_diff"])
        
    # Scale features
    scaler = StandardScaler()
    df_scaled_features = pd.DataFrame(scaler.fit_transform(df[engineered_features]), columns=engineered_features)
    
    # Save the scaler
    os.makedirs("models", exist_ok=True)
    joblib.dump(scaler, "models/scaler.pkl")
    print("StandardScaler saved to models/scaler.pkl")
    
    # Recombine metadata and labels
    metadata_cols = ["timestamp", "server_id", "is_anomaly", "anomaly_class"]
    df_final = pd.concat([df[metadata_cols], df_scaled_features], axis=1)
    
    # Convert timestamp back to string
    df_final['timestamp'] = df_final['timestamp'].dt.strftime("%Y-%m-%d %H:%M:%S")
    
    df_final.to_csv(output_path, index=False)
    print(f"Feature engineering complete. File saved to {output_path}. Total columns: {len(df_final.columns)}")
    
if __name__ == "__main__":
    engineer_features()
