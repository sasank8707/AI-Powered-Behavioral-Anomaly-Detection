import joblib
import pandas as pd
import numpy as np
import os
from models.explain import explain_anomaly_features

class AnomalyDetector:
    def __init__(self, model_dir=None):
        if model_dir is None:
            model_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
        # Load scaler and Isolation Forest model (the best model based on F1 evaluation)
        self.scaler = joblib.load(os.path.join(model_dir, "scaler.pkl"))
        self.model = joblib.load(os.path.join(model_dir, "iforest_model.pkl"))
        
        # Load historical baselines from raw data to support explainability
        self.historical_means = {
            "cpu_utilization": 27.0, "memory_utilization": 48.0,
            "disk_io_read": 14.4, "disk_io_write": 18.4,
            "network_in": 320.0, "network_out": 476.0,
            "active_connections": 86, "request_rate": 172
        }
        self.historical_stds = {
            "cpu_utilization": 10.5, "memory_utilization": 15.0,
            "disk_io_read": 8.0, "disk_io_write": 11.0,
            "network_in": 250.0, "network_out": 380.0,
            "active_connections": 65, "request_rate": 130
        }
        
    def predict_instance(self, raw_data_dict, recent_server_logs=None):
        """
        raw_data_dict structure:
        {
            "cpu_utilization": float, "memory_utilization": float,
            "disk_io_read": float, "disk_io_write": float,
            "network_in": float, "network_out": float,
            "active_connections": int, "request_rate": int
        }
        """
        # If we have recent historical logs for this server, we can build rolling stats.
        # Otherwise, fallback to reasonable deltas and standard deviations.
        engineered_dict = {}
        for col in raw_data_dict.keys():
            val = raw_data_dict[col]
            # Compute rolling features assuming current window is aligned with historical average
            roll_mean = self.historical_means.get(col, val)
            roll_std = self.historical_stds.get(col, 1.0)
            
            engineered_dict[col] = val
            engineered_dict[f"{col}_roll_mean"] = roll_mean
            engineered_dict[f"{col}_roll_std"] = roll_std
            engineered_dict[f"{col}_diff"] = val - roll_mean
            
        # Structure into dataframe in the same order as scaler expects
        features_order = []
        for col in raw_data_dict.keys():
            features_order.extend([col, f"{col}_roll_mean", f"{col}_roll_std", f"{col}_diff"])
            
        df_inst = pd.DataFrame([engineered_dict])[features_order]
        
        # Scale
        scaled_features = self.scaler.transform(df_inst)
        
        # Predict: 1 for normal, -1 for anomaly. Convert to 1 for anomaly, 0 for normal.
        pred_label = int(np.where(self.model.predict(scaled_features) == -1, 1, 0)[0])
        anomaly_score = float(self.model.decision_function(scaled_features)[0])
        
        # Map raw decision function to [0, 1] anomaly likelihood range
        # Lower decision function means higher anomaly
        anomaly_likelihood = round(float(np.clip((0.5 - anomaly_score) / 1.0, 0, 1)), 4)
        
        explanations = []
        if pred_label == 1:
            explanations = explain_anomaly_features(
                raw_data_dict, self.historical_means, self.historical_stds
            )
            
        return {
            "is_anomaly": pred_label,
            "anomaly_likelihood": anomaly_likelihood,
            "explanations": explanations
        }
