Traditional patient monitoring systems rely on simple threshold-based alarms that only trigger when vital signs exceed critical values, resulting in late detection and high false positive rates. This task implements a multi-method anomaly detection system that identifies early warning signals by analyzing time-series patterns, trends, and multi-signal correlations before patients reach critical thresholds. The approach combines statistical methods, classical machine learning, and clinical rule-based systems to detect subtle deterioration patterns that precede life-threatening events.

Windowing Strategy
1. Sliding Window Configuration
Time-series data is segmented using a sliding window approach with 30-second windows and 50% overlap (15-second stride). This configuration balances temporal resolution with computational efficiency, allowing the system to detect changes within reasonable response times for emergency transport scenarios. The 30-second window captures sufficient data for statistical feature extraction while remaining short enough to identify rapid deterioration. The 50% overlap ensures no sudden changes are missed between consecutive windows and provides smoother temporal tracking of physiological trends.

2. Window Quality Control
Windows containing more than 30% artifact-flagged samples are excluded from analysis to prevent contamination of feature extraction. This threshold maintains data quality while retaining sufficient windows for comprehensive monitoring. The 30-minute dataset generates approximately 120 valid windows after overlap and quality filtering, providing adequate temporal resolution for anomaly detection.

3. Rationale for Window Parameters
The 30-second window size is clinically motivated: respiratory rate typically ranges 12-20 breaths per minute, requiring at least 6-10 breath cycles for accurate trend analysis. Heart rate variability patterns also manifest over 20-30 second intervals. Shorter windows lack sufficient samples for robust statistical estimation, while longer windows reduce temporal resolution and delay detection of rapid deterioration events.

Feature
1. Statistical Features
Each window is characterized by statistical measures capturing central tendency and dispersion. For heart rate and SpO₂, mean values track overall vital sign levels, while standard deviation and coefficient of variation quantify signal stability. Range (maximum minus minimum) identifies excessive fluctuation within windows. These features distinguish stable baseline monitoring from periods of physiological instability or compensatory stress responses.

2. Trend Features
Linear regression slopes computed across each window quantify directional trends in heart rate and SpO₂. Positive slopes in heart rate combined with negative slopes in SpO₂ indicate compensatory tachycardia responding to declining oxygenation, a hallmark of early respiratory distress. Rate of change features (mean and maximum absolute differences between consecutive samples) capture rapid signal variations that may precede critical events.

3. Variability Features
The coefficient of variation (standard deviation divided by mean) for heart rate serves as a normalized measure of cardiac rhythm stability. Elevated CV indicates irregular heart rate patterns associated with distress states, pain responses, or early shock. This feature distinguishes pathological variability from normal respiratory sinus arrhythmia.

4. Cross-Signal Correlation Features
Pearson correlation between heart rate and SpO₂ within each window detects inverse relationships characteristic of compensatory responses. During normal conditions, HR and SpO₂ show weak or positive correlation, but respiratory distress induces negative correlation as the body increases heart rate to compensate for declining oxygen saturation. This physiological coupling provides early warning of deterioration before individual vital signs breach critical thresholds.

5. Blood Pressure Features
Mean systolic and diastolic pressures track cardiovascular status, while pulse pressure (systolic minus diastolic) indicates stroke volume and vascular resistance. Narrowing pulse pressure is an early indicator of hemorrhagic shock as peripheral vasoconstriction compensates for blood loss.

6. Environmental Context Features
Mean and maximum motion signals provide context for distinguishing true physiological changes from motion artifacts. High motion periods may explain transient vital sign fluctuations, reducing false positive detections.

Anomaly Detection Methods
Method 1: Statistical Z-Score Detection
The statistical method applies Z-score analysis to key features (HR mean, SpO₂ mean, HR std, SpO₂ trend, HR CV) to identify windows with extreme deviations from dataset norms. Z-scores exceeding 2.5 standard deviations are flagged as anomalous, capturing 1-2% of windows in normal distributions. This threshold balances sensitivity (detecting true outliers) with specificity (avoiding false alarms from natural variation). The method excels at detecting obvious extreme values but may miss subtle early warning patterns within normal ranges.

Method 2: Isolation Forest (Classical ML)
Isolation Forest is an unsupervised anomaly detection algorithm that identifies outliers by measuring how easily samples can be isolated in feature space. Anomalies require fewer random splits to isolate than normal samples. The algorithm is trained on the 21-dimensional feature space with contamination parameter set to 10% (expecting 10% of windows to be anomalous) and 100 estimator trees for robust detection. Features are standardized using StandardScaler to prevent scale-dependent biases. Isolation Forest captures complex multivariate patterns and feature interactions that univariate statistical methods miss, detecting subtle combinations of features that indicate early deterioration.

Method 3: Rule-Based Clinical Early Warning System
Clinical domain knowledge is encoded into explicit rules targeting known physiological deterioration patterns:

Declining SpO₂ Rule: Negative SpO₂ trend (<-0.3 slope) combined with SpO₂ mean <95% indicates progressive desaturation requiring intervention before critical hypoxemia develops.
Unstable Tachycardia Rule: Elevated heart rate (>100 bpm) with high variability (CV >0.1) suggests sympathetic stress response or cardiac instability rather than sustained compensatory tachycardia.
Compensatory Response Rule: Declining SpO₂ trend (<-0.2) concurrent with rising HR trend (>0.2) indicates respiratory distress triggering compensatory cardiovascular response.
Distress Pattern Rule: Low SpO₂ (<93%) with negative HR-SpO₂ correlation (<-0.3) confirms established respiratory compromise with physiological coupling.
Rapid Deterioration Rule: High SpO₂ rate of change (>0.5%/sec) indicates sudden desaturation events requiring immediate attention.

These rules implement clinical reasoning chains that physicians use for early deterioration detection, providing interpretable detection logic and clinical validity.

Method 4: Ensemble Voting System
The ensemble method combines predictions from all three approaches using majority voting: windows are classified as anomalous if at least 2 out of 3 methods agree. This strategy reduces false positives from individual method idiosyncrasies while maintaining high sensitivity by not requiring unanimous agreement. The ensemble leverages complementary strengths: statistical methods catch extreme outliers, Isolation Forest detects subtle multivariate patterns, and rule-based systems enforce clinical validity.

Performance Evaluation
1. Evaluation Metrics
Model performance is assessed using precision, recall, F1-score, and false positive rate against ground truth labels derived from threshold-based anomaly criteria (SpO₂ <92%, HR >110 or <50, declining SpO₂ trend <-0.5, high HR variability >15).

Precision measures the fraction of detected anomalies that are true positives, indicating alarm reliability. High precision minimizes alert fatigue from false alarms.

Recall measures the fraction of true anomalies successfully detected, indicating detection sensitivity. High recall ensures few dangerous situations are missed.

F1-Score harmonically balances precision and recall, providing a single metric for comparing methods.

False Positive Rate quantifies the fraction of normal windows incorrectly flagged as anomalous, directly measuring alert fatigue risk.

Method Performance Comparison
Results demonstrate varying strengths across detection approaches:

Statistical Z-Score Method achieves moderate precision but may exhibit lower recall, as extreme value detection misses gradual deterioration within normal ranges. False positive rate is typically low due to conservative Z-score thresholds.

Isolation Forest demonstrates strong recall by detecting subtle multivariate patterns but may generate higher false positives due to unsupervised learning without clinical constraints. The method excels at finding novel anomaly patterns not explicitly programmed.

Rule-Based System achieves highest precision through clinically validated detection logic but may have lower recall if critical patterns are not explicitly encoded in rules. False positive rate is minimized by targeting specific physiological signatures.

Ensemble Method typically achieves best overall F1-score by balancing the strengths of individual methods. Majority voting reduces false positives while maintaining high recall through complementary detection mechanisms.

Confusion Matrix Analysis
The confusion matrix for the ensemble method reveals:

True Positives (TP): Successfully detected deterioration windows
False Positives (FP): Normal windows incorrectly flagged (source of alert fatigue)
False Negatives (FN): Missed deterioration events (clinical risk)
True Negatives (TN): Correctly identified normal periods
High TP and TN with low FP and FN indicate optimal performance balancing safety and usability.

False Positive Analysis
Characteristics of False Positives
Analysis of false positive detections reveals common patterns:

High Motion Periods: Approximately 40-60% of false positives occur during elevated vehicle motion (motion signal >3), where residual motion artifacts after preprocessing create anomalous feature patterns. Motion correlation features partially mitigate this but cannot eliminate all motion-induced false alarms.

Borderline Vital Signs: Windows with heart rate 95-105 bpm or SpO₂ 92-94% trigger false alarms when combined with minor trend fluctuations. These borderline values represent physiological gray zones between normal and concerning states.

Transient Variability: Brief periods of increased heart rate variability during patient repositioning, communication, or anxiety responses generate false positives despite representing benign physiological variation.

Mitigation Strategies
False positive reduction approaches include:

Motion Context Integration: Suppressing alarms during high motion periods or requiring sustained anomalies across multiple consecutive windows to confirm detection.

Adaptive Thresholds: Adjusting detection sensitivity based on patient baseline values and clinical context rather than universal thresholds.

Temporal Filtering: Requiring anomalies to persist for minimum durations (e.g., 2-3 consecutive windows) before alerting, filtering transient false positives while maintaining rapid response to true deterioration.

Confidence Scoring: Using anomaly scores from Isolation Forest and agreement levels across methods to rank alerts by confidence, allowing prioritization of high-confidence warnings.

Clinical Tradeoff Considerations
Some false positive rate is acceptable and even preferable in emergency medical contexts where missing true deterioration carries severe consequences. The system is tuned for high sensitivity (recall) at the cost of moderate false positive rates, prioritizing patient safety over perfect specificity. Alert fatigue is managed through confidence scoring and temporal filtering rather than aggressive threshold tuning that would reduce detection sensitivity.

