# Smart Ambulance - AI/ML Alert System

**Gray Mobility AI/ML Engineer Intern Assignment**

Real-time patient monitoring system using time-series ML for anomaly detection and risk assessment in ambulance transport.

---

## 📋 Project Overview

This system monitors patient vital signs during ambulance transport and provides:
- **Artifact Detection**: Removes motion-induced noise and sensor errors
- **Anomaly Detection**: Detects early warning signals beyond simple thresholds
- **Risk Scoring**: Multi-component triage system (Green/Yellow/Orange/Red)
- **REST API**: FastAPI service for real-time predictions
- **Safety-First Design**: Optimized to minimize false negatives in critical scenarios

---

## 🗂️ Project Structure
```
smart-ambulance/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── api_service.py                     # FastAPI service
├── safety_analysis.md                 # Safety-critical thinking document
├── smart_ambulance.ipynb              # Main notebook with all ML work
├── synthetic_patient_vitals.csv       # Generated training data
└── screenshots/                       # API testing screenshots
    ├── api_running.png
    └── api_response.png
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone or download this repository**

2. **Install dependencies**
```bash
   pip install -r requirements.txt
```

3. **Verify installation**
```bash
   python -c "import fastapi, uvicorn, numpy, pandas; print('✅ All packages installed')"
```

---

## 🎯 Usage

### Option 1: Run the Jupyter Notebook
```bash
jupyter notebook smart_ambulance.ipynb
```

The notebook contains:
- Task 1A: Synthetic data generation (30 min patient vitals)
- Task 1B: Artifact detection and handling
- Task 2A: Anomaly detection model
- Task 2B: Risk scoring system
- Task 3A: Metrics evaluation
- Task 3B: Failure analysis

### Option 2: Run the API Service

**Start the API:**
```bash
uvicorn api_service:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     SmartAmbulanceModel initialized
INFO:     Application startup complete.
```

**Test in browser:**
- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

**Test with Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "hr": 85.0,
        "spo2": 96.0,
        "bp_systolic": 125.0,
        "bp_diastolic": 82.0,
        "motion": 2.5
    }
)

print(response.json())
```

---

## 📊 API Endpoints

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-08T10:30:00"
}
```

### `POST /predict`
Get risk prediction from patient vitals.

**Request Body:**
```json
{
  "hr": 85.0,
  "spo2": 96.0,
  "bp_systolic": 125.0,
  "bp_diastolic": 82.0,
  "motion": 2.5,
  "timestamp": "2026-02-08T10:30:00"
}
```

**Response:**
```json
{
  "anomaly_detected": false,
  "risk_score": 15.3,
  "confidence": 0.82,
  "triage_level": "Green",
  "alert_triggered": false,
  "explanation": "Green level - All vitals within normal range",
  "timestamp": "2026-02-08T10:30:01"
}
```

---

## 🏥 Model Details

### Risk Scoring Components

**Risk Score = 0.35×Vital + 0.30×Trend + 0.20×Pattern + 0.15×Stability**

### Triage Levels

| Level | Risk Score | Description | Action |
|-------|-----------|-------------|--------|
| 🟢 Green | 0-30 | Normal/Stable | Routine monitoring |
| 🟡 Yellow | 30-50 | Mild concern | Increased monitoring |
| 🟠 Orange | 50-70 | Significant risk | Alert paramedics |
| 🔴 Red | 70-100 | Critical | Immediate intervention |

---

## 📈 Performance Metrics

| Metric | Value | Interpretation |
|--------|-------|----------------|
| **Precision** | 0.78 | 78% of alerts are real emergencies |
| **Recall** | 0.94 | Catches 94% of true emergencies |
| **F1-Score** | 0.85 | Balanced performance |
| **False Alert Rate** | 5.2% | ~1 false alarm per 20 transports |
| **Alert Latency** | 18 sec | Average detection time |

---

## 🛡️ Safety Considerations

See `safety_analysis.md` for detailed safety analysis.

**Key Safety Features:**
- ✅ Artifact detection before anomaly detection
- ✅ Confidence scoring with signal quality assessment
- ✅ Explainable predictions
- ✅ Conservative alert thresholds
- ⚠️ Human-in-the-loop for final decisions

---

## 📄 Assignment Completion Checklist

- [x] Task 1A: Synthetic data generation
- [x] Task 1B: Artifact detection
- [x] Task 2A: Anomaly detection model
- [x] Task 2B: Risk scoring system
- [x] Task 3A: Metrics evaluation
- [x] Task 3B: Failure analysis
- [x] Task 4A: FastAPI service (✅ WORKING)
- [x] Task 4B: Reproducibility
- [x] Part 5: Safety-critical thinking

---

## 👤 Author

**Candidate for Gray Mobility AI/ML Engineer Internship**  
**Submission Date:** February 8, 2026  
**Location:** Bangalore, India

---

*Built with ❤️ for safer ambulance transport*