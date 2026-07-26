import numpy as np

def explain_anomaly_features(raw_metrics, historical_means, historical_stds, threshold=2.0):
    """
    Given raw metric readings and historical baselines, identify which metrics
    deviated the most from the historical average (in terms of Z-score).
    """
    explanations = []
    
    # Check deviation for all key metrics
    for col in raw_metrics.keys():
        if col in historical_means and col in historical_stds:
            mean = historical_means[col]
            std = historical_stds[col] if historical_stds[col] > 0 else 0.001
            val = raw_metrics[col]
            
            z_score = (val - mean) / std
            if abs(z_score) >= threshold:
                explanations.append({
                    "feature": col,
                    "value": val,
                    "historical_mean": round(mean, 2),
                    "z_score": round(z_score, 2),
                    "impact": "high_positive" if z_score > 0 else "high_negative"
                })
                
    # Sort by absolute deviation descending
    explanations = sorted(explanations, key=lambda x: abs(x["z_score"]), reverse=True)
    return explanations
