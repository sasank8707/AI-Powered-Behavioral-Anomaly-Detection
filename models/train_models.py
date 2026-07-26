import pandas as pd
import numpy as np
import os
import joblib
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

def train_and_evaluate(data_path="data/engineered_metrics.csv"):
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found: {data_path}")
        
    df = pd.read_csv(data_path)
    
    # Separate identifiers, labels and features
    metadata_cols = ["timestamp", "server_id", "is_anomaly", "anomaly_class"]
    features = [col for col in df.columns if col not in metadata_cols]
    
    X = df[features]
    y_true = df["is_anomaly"]
    
    # Train Isolation Forest
    print("Training Isolation Forest...")
    # contamination rate is roughly 5%
    iforest = IsolationForest(contamination=0.05, random_state=42)
    iforest.fit(X)
    
    # Train One-Class SVM
    print("Training One-Class SVM...")
    ocsvm = OneClassSVM(nu=0.05, kernel="rbf", gamma="scale")
    ocsvm.fit(X)
    
    # Train Local Outlier Factor
    # For LOF, prediction in sklearn requires fit_predict or novelty=True to predict on new data.
    # We will use novelty=True so we can save it and predict on stream data.
    print("Training Local Outlier Factor...")
    lof = LocalOutlierFactor(n_neighbors=20, contamination=0.05, novelty=True)
    lof.fit(X)
    
    # Evaluate models (predict output is -1 for anomaly, 1 for normal)
    # Convert to 1 for anomaly, 0 for normal
    y_pred_if = np.where(iforest.predict(X) == -1, 1, 0)
    y_pred_svm = np.where(ocsvm.predict(X) == -1, 1, 0)
    y_pred_lof = np.where(lof.predict(X) == -1, 1, 0)
    
    # Save the models
    os.makedirs("models", exist_ok=True)
    joblib.dump(iforest, "models/iforest_model.pkl")
    joblib.dump(ocsvm, "models/ocsvm_model.pkl")
    joblib.dump(lof, "models/lof_model.pkl")
    
    print("\n--- Model Evaluation Results ---")
    
    for name, y_pred in [("Isolation Forest", y_pred_if), ("One-Class SVM", y_pred_svm), ("Local Outlier Factor", y_pred_lof)]:
        precision = precision_score(y_true, y_pred)
        recall = recall_score(y_true, y_pred)
        f1 = f1_score(y_true, y_pred)
        cm = confusion_matrix(y_true, y_pred)
        
        print(f"\nModel: {name}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  F1 Score:  {f1:.4f}")
        print(f"  Confusion Matrix:\n{cm}")
        
        # Save evaluation confusion matrix plots
        plt.figure(figsize=(5, 4))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", 
                    xticklabels=["Normal", "Anomaly"], yticklabels=["Normal", "Anomaly"])
        plt.title(f"{name} Confusion Matrix")
        plt.ylabel("True Class")
        plt.xlabel("Predicted Class")
        plt.tight_layout()
        
        plot_name = name.lower().replace(" ", "_")
        plt.savefig(f"models/{plot_name}_cm.png")
        plt.close()
        
    print("\nModels and confusion matrices saved to models/ directory.")

if __name__ == "__main__":
    train_and_evaluate()
