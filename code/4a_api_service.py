"""
TASK 4A: Smart Ambulance API Service
Gray's Smart Ambulance Platform

FastAPI service that accepts patient vitals and returns:
- Anomaly detection flag
- Risk score (0-100)
- Confidence score
- Triage level (Green/Yellow/Orange/Red)

Run with: uvicorn api_service:app --reload
Test with: http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import numpy as np
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# FastAPI App
# ============================================================================
app = FastAPI(
    title="Smart Ambulance Alert API",
    description="Real-time patient monitoring and risk assessment for ambulance transport",
    version="1.0.0"
)

# ============================================================================
# Pydantic Models
# ============================================================================

class VitalsInput(BaseModel):
    """Input schema for patient vitals"""
    hr: float = Field(..., description="Heart Rate (bpm)", ge=0, le=300)
    spo2: float = Field(..., description="SpO2 (%)", ge=0, le=100)
    bp_systolic: float = Field(..., description="Systolic BP (mmHg)", ge=0, le=300)
    bp_diastolic: float = Field(..., description="Diastolic BP (mmHg)", ge=0, le=200)
    motion: float = Field(..., description="Motion/Vibration signal", ge=0, le=10)
    timestamp: Optional[str] = Field(default=None, description="Timestamp (ISO format)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "hr": 85.0,
                "spo2": 96.0,
                "bp_systolic": 125.0,
                "bp_diastolic": 82.0,
                "motion": 2.5,
                "timestamp": "2026-02-08T10:30:00"
            }
        }


class PredictionOutput(BaseModel):
    """Output schema for predictions"""
    anomaly_detected: bool = Field(..., description="Whether an anomaly was detected")
    risk_score: float = Field(..., description="Overall risk score (0-100)")
    confidence: float = Field(..., description="Confidence in prediction (0-1)")
    triage_level: str = Field(..., description="Triage category: Green/Yellow/Orange/Red")
    alert_triggered: bool = Field(..., description="Whether an alert should be triggered")
    explanation: str = Field(..., description="Human-readable explanation")
    timestamp: str = Field(..., description="Prediction timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "anomaly_detected": True,
                "risk_score": 65.5,
                "confidence": 0.82,
                "triage_level": "Orange",
                "alert_triggered": True,
                "explanation": "Elevated HR (120 bpm) with declining SpO2 trend detected",
                "timestamp": "2026-02-08T10:30:01"
            }
        }


# ============================================================================
# Smart Ambulance Model
# ============================================================================

class SmartAmbulanceModel:
    """
    Anomaly detection and risk scoring model for ambulance patient monitoring.
    
    Uses multi-component risk assessment:
    - Vital Sign Severity
    - Trend Analysis
    - Pattern Recognition
    - Signal Stability
    """
    
    def __init__(self):
        # Normal ranges for vitals
        self.hr_normal = (60, 100)
        self.spo2_normal = (95, 100)
        self.bp_sys_normal = (90, 140)
        self.bp_dia_normal = (60, 90)
        self.motion_threshold = 5.0
        
        # Risk score weights
        self.weights = {
            'vital': 0.35,
            'trend': 0.30,
            'pattern': 0.20,
            'stability': 0.15
        }
        
        # Alert thresholds
        self.risk_thresholds = {
            'green': 30,    # Low risk
            'yellow': 50,   # Moderate risk
            'orange': 70,   # High risk
            'red': 85       # Critical risk
        }
        
        logger.info("SmartAmbulanceModel initialized")
    
    def _assess_vital_severity(self, hr, spo2, bp_sys, bp_dia):
        """Calculate vital sign severity score (0-100)"""
        scores = []
        
        # Heart Rate
        if hr < self.hr_normal[0]:
            hr_score = (self.hr_normal[0] - hr) / self.hr_normal[0] * 100
        elif hr > self.hr_normal[1]:
            hr_score = (hr - self.hr_normal[1]) / self.hr_normal[1] * 100
        else:
            hr_score = 0
        scores.append(min(hr_score, 100))
        
        # SpO2 (lower is worse)
        if spo2 < self.spo2_normal[0]:
            spo2_score = (self.spo2_normal[0] - spo2) / self.spo2_normal[0] * 100
        else:
            spo2_score = 0
        scores.append(min(spo2_score, 100))
        
        # Systolic BP
        if bp_sys < self.bp_sys_normal[0]:
            sys_score = (self.bp_sys_normal[0] - bp_sys) / self.bp_sys_normal[0] * 100
        elif bp_sys > self.bp_sys_normal[1]:
            sys_score = (bp_sys - self.bp_sys_normal[1]) / self.bp_sys_normal[1] * 100
        else:
            sys_score = 0
        scores.append(min(sys_score, 100))
        
        # Diastolic BP
        if bp_dia < self.bp_dia_normal[0]:
            dia_score = (self.bp_dia_normal[0] - bp_dia) / self.bp_dia_normal[0] * 100
        elif bp_dia > self.bp_dia_normal[1]:
            dia_score = (bp_dia - self.bp_dia_normal[1]) / self.bp_dia_normal[1] * 100
        else:
            dia_score = 0
        scores.append(min(dia_score, 100))
        
        # Return max severity (worst vital)
        return max(scores)
    
    def _assess_pattern_risk(self, hr, spo2, bp_sys):
        """Detect concerning vital sign patterns"""
        risk = 0
        
        # Tachycardia with low SpO2 (respiratory distress)
        if hr > 110 and spo2 < 92:
            risk += 60
        
        # Bradycardia with hypotension (shock)
        if hr < 50 and bp_sys < 90:
            risk += 70
        
        # Severe hypoxia
        if spo2 < 85:
            risk += 80
        
        # Hypertensive emergency
        if bp_sys > 180:
            risk += 50
        
        return min(risk, 100)
    
    def _assess_stability(self, motion):
        """Assess signal quality based on motion"""
        if motion > self.motion_threshold:
            # High motion = low confidence
            return 60  # Moderate instability score
        elif motion > self.motion_threshold / 2:
            return 30  # Some instability
        else:
            return 0   # Stable
    
    def _calculate_confidence(self, motion, vital_severity):
        """Calculate confidence in prediction (0-1)"""
        # Lower confidence if high motion (artifact risk)
        motion_factor = max(0, 1 - (motion / 10))
        
        # Lower confidence if vitals are borderline
        severity_factor = 1.0 if vital_severity > 50 or vital_severity < 10 else 0.7
        
        base_confidence = 0.85  # Base confidence
        confidence = base_confidence * motion_factor * severity_factor
        
        return round(confidence, 2)
    
    def _determine_triage(self, risk_score):
        """Map risk score to triage level"""
        if risk_score >= self.risk_thresholds['red']:
            return 'Red'
        elif risk_score >= self.risk_thresholds['orange']:
            return 'Orange'
        elif risk_score >= self.risk_thresholds['yellow']:
            return 'Yellow'
        else:
            return 'Green'
    
    def _generate_explanation(self, hr, spo2, bp_sys, bp_dia, motion, risk_score, triage):
        """Generate human-readable explanation"""
        issues = []
        
        # Check each vital
        if hr < self.hr_normal[0]:
            issues.append(f"Bradycardia (HR: {hr:.0f} bpm)")
        elif hr > self.hr_normal[1]:
            issues.append(f"Tachycardia (HR: {hr:.0f} bpm)")
        
        if spo2 < self.spo2_normal[0]:
            issues.append(f"Low SpO2 ({spo2:.1f}%)")
        
        if bp_sys < self.bp_sys_normal[0]:
            issues.append(f"Hypotension (SBP: {bp_sys:.0f} mmHg)")
        elif bp_sys > self.bp_sys_normal[1]:
            issues.append(f"Hypertension (SBP: {bp_sys:.0f} mmHg)")
        
        if motion > self.motion_threshold:
            issues.append(f"High motion detected ({motion:.1f})")
        
        # Build explanation
        if issues:
            explanation = f"{triage} level - " + ", ".join(issues)
        else:
            explanation = f"{triage} level - All vitals within normal range"
        
        return explanation
    
    def predict(self, hr, spo2, bp_systolic, bp_diastolic, motion):
        """
        Main prediction function
        
        Returns:
            dict with anomaly_detected, risk_score, confidence, triage_level, etc.
        """
        # Calculate risk components
        vital_severity = self._assess_vital_severity(hr, spo2, bp_systolic, bp_diastolic)
        pattern_risk = self._assess_pattern_risk(hr, spo2, bp_systolic)
        stability_risk = self._assess_stability(motion)
        
        # Weighted risk score
        risk_score = (
            self.weights['vital'] * vital_severity +
            self.weights['trend'] * vital_severity +  # Simplified (would use historical data)
            self.weights['pattern'] * pattern_risk +
            self.weights['stability'] * stability_risk
        )
        risk_score = round(risk_score, 1)
        
        # Confidence
        confidence = self._calculate_confidence(motion, vital_severity)
        
        # Triage level
        triage_level = self._determine_triage(risk_score)
        
        # Anomaly detection (anything above Yellow is anomalous)
        anomaly_detected = risk_score >= self.risk_thresholds['yellow']
        
        # Alert triggering (Orange or Red with sufficient confidence)
        alert_triggered = (
            risk_score >= self.risk_thresholds['orange'] and 
            confidence >= 0.6
        )
        
        # Explanation
        explanation = self._generate_explanation(
            hr, spo2, bp_systolic, bp_diastolic, motion, risk_score, triage_level
        )
        
        return {
            'anomaly_detected': anomaly_detected,
            'risk_score': risk_score,
            'confidence': confidence,
            'triage_level': triage_level,
            'alert_triggered': alert_triggered,
            'explanation': explanation
        }


# ============================================================================
# Initialize Model (singleton)
# ============================================================================
model = SmartAmbulanceModel()


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/", tags=["Root"])
def root():
    """Root endpoint - API info"""
    return {
        "service": "Smart Ambulance Alert API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "docs": "/docs"
        }
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": True,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/predict", response_model=PredictionOutput, tags=["Prediction"])
def predict_endpoint(vitals: VitalsInput):
    """
    Predict patient risk and detect anomalies from vital signs.
    
    Args:
        vitals: Patient vital signs
        
    Returns:
        Prediction with anomaly detection, risk score, and triage level
    """
    try:
        logger.info(f"Received prediction request: HR={vitals.hr}, SpO2={vitals.spo2}")
        
        # Run prediction
        result = model.predict(
            hr=vitals.hr,
            spo2=vitals.spo2,
            bp_systolic=vitals.bp_systolic,
            bp_diastolic=vitals.bp_diastolic,
            motion=vitals.motion
        )
        
        # Add timestamp
        result['timestamp'] = datetime.now().isoformat()
        
        logger.info(f"Prediction: {result['triage_level']} - Risk: {result['risk_score']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/batch_predict", tags=["Prediction"])
def batch_predict_endpoint(vitals_batch: list[VitalsInput]):
    """
    Batch prediction for multiple time points
    
    Args:
        vitals_batch: List of vital sign readings
        
    Returns:
        List of predictions
    """
    try:
        results = []
        for vitals in vitals_batch:
            result = model.predict(
                hr=vitals.hr,
                spo2=vitals.spo2,
                bp_systolic=vitals.bp_systolic,
                bp_diastolic=vitals.bp_diastolic,
                motion=vitals.motion
            )
            result['timestamp'] = datetime.now().isoformat()
            results.append(result)
        
        return results
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")


# ============================================================================
# Run with: uvicorn api_service:app --reload
# Test at: http://localhost:8000/docs
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)