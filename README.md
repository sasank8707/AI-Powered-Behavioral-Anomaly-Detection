# AI-Powered Behavioral Anomaly Detection

A production telemetry-based anomaly detection engine designed to identify outlier behaviors in server logs (such as memory leaks, network exfiltrations, request floods, disk chokes, and CPU mining loads) before they lead to active service disruption. 

Developed by a team of systems engineering students for the 2026 Hackathon.

## System Architecture

The application has a lightweight three-tier layout:
1. **Engine Pipeline**: Rolling feature scaling and unsupervised anomaly scores evaluated through a pre-trained Isolation Forest.
2. **Flask REST API**: Listens on port `5000` to serve predictions and dashboard metrics.
3. **HTML5 Telemetry Panel**: Custom dark dashboard displaying node health states, recent incident feeds, anomaly rate trends, and custom metrics predictions.

## Setup Instructions

### Prerequisites
* Python 3.10+
* Node.js (for simple static file deployment)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate and Scale Data
```bash
python data/generate_data.py
python data/feature_engineering.py
```

### 3. Model Training
Fit the models on scaled metrics to generate serialized models and visualization plots:
```bash
python models/train_models.py
```

### 4. Run API Backend Server
Launch the Flask backend server on local host port `5000`:
```bash
python server/app.py
```

### 5. Open Web Dashboard
Deploy the dashboard directory locally or open `dashboard/index.html` directly in any web browser.

### 6. Build Project Artifacts
Generates `Presentation.pptx` and `Report.pdf`:
```bash
python scripts/generate_docs.py
```

## Performance Results

* **Isolation Forest**: F1 Score: `0.7720`, Precision: `0.7720`, Recall: `0.7720`
* **One-Class SVM**: F1 Score: `0.4940`, Precision: `0.4921`, Recall: `0.4960`
* **Local Outlier Factor**: F1 Score: `0.0582`, Precision: `0.0631`, Recall: `0.0540`
