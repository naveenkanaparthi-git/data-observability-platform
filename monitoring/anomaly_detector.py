"""
Anomaly Detection

Detects anomalies in data using statistical methods and ML.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Detects anomalies in data."""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.model = IsolationForest(contamination=0.1, random_state=42)
        
    def detect_volume_anomaly(self, historical_counts: List[int], current_count: int,
                              threshold_std: float = 2.0) -> Dict:
        """Detect volume anomalies using statistical methods."""
        if len(historical_counts) < 10:
            return {'anomaly': False, 'reason': 'Insufficient historical data'}
        
        mean_count = np.mean(historical_counts)
        std_count = np.std(historical_counts)
        
        z_score = (current_count - mean_count) / std_count if std_count > 0 else 0
        is_anomaly = abs(z_score) > threshold_std
        
        return {
            'anomaly': is_anomaly,
            'current_count': current_count,
            'mean_count': mean_count,
            'std_count': std_count,
            'z_score': z_score,
            'threshold_std': threshold_std
        }
        
    def detect_drift(self, reference_data: pd.DataFrame, current_data: pd.DataFrame,
                    columns: List[str]) -> Dict:
        """Detect data drift between reference and current data."""
        drift_results = {}
        
        for column in columns:
            if column not in reference_data.columns or column not in current_data.columns:
                continue
                
            # Kolmogorov-Smirnov test for distribution drift
            from scipy import stats
            
            reference_values = reference_data[column].dropna()
            current_values = current_data[column].dropna()
            
            if len(reference_values) > 0 and len(current_values) > 0:
                ks_statistic, p_value = stats.ks_2samp(reference_values, current_values)
                
                drift_results[column] = {
                    'drift_detected': p_value < 0.05,
                    'ks_statistic': ks_statistic,
                    'p_value': p_value,
                    'reference_mean': reference_values.mean(),
                    'current_mean': current_values.mean(),
                    'reference_std': reference_values.std(),
                    'current_std': current_values.std()
                }
        
        return drift_results
        
    def detect_schema_change(self, reference_schema: Dict, current_schema: Dict) -> Dict:
        """Detect schema changes."""
        reference_columns = set(reference_schema.keys())
        current_columns = set(current_schema.keys())
        
        added_columns = current_columns - reference_columns
        removed_columns = reference_columns - current_columns
        changed_types = {}
        
        for col in reference_columns & current_columns:
            if reference_schema[col] != current_schema[col]:
                changed_types[col] = {
                    'old_type': reference_schema[col],
                    'new_type': current_schema[col]
                }
        
        has_changes = len(added_columns) > 0 or len(removed_columns) > 0 or len(changed_types) > 0
        
        return {
            'schema_change': has_changes,
            'added_columns': list(added_columns),
            'removed_columns': list(removed_columns),
            'changed_types': changed_types
        }
        
    def detect_ml_anomalies(self, data: pd.DataFrame, features: List[str]) -> Dict:
        """Detect anomalies using ML (Isolation Forest)."""
        if len(data) < 10:
            return {'anomalies': [], 'reason': 'Insufficient data'}
        
        # Prepare features
        feature_data = data[features].dropna()
        
        if len(feature_data) == 0:
            return {'anomalies': [], 'reason': 'No valid feature data'}
        
        # Scale features
        scaled_data = self.scaler.fit_transform(feature_data)
        
        # Fit model
        self.model.fit(scaled_data)
        
        # Predict anomalies
        predictions = self.model.predict(scaled_data)
        anomaly_indices = np.where(predictions == -1)[0]
        
        return {
            'anomalies': int(len(anomaly_indices)),
            'anomaly_ratio': len(anomaly_indices) / len(feature_data),
            'anomaly_indices': anomaly_indices.tolist()
        }
        
    def detect_quality_anomaly(self, historical_quality_scores: List[float],
                              current_score: float, threshold: float = 0.1) -> Dict:
        """Detect quality score anomalies."""
        if len(historical_quality_scores) < 5:
            return {'anomaly': False, 'reason': 'Insufficient historical data'}
        
        mean_score = np.mean(historical_quality_scores)
        score_drop = mean_score - current_score
        
        is_anomaly = score_drop > threshold
        
        return {
            'anomaly': is_anomaly,
            'current_score': current_score,
            'mean_score': mean_score,
            'score_drop': score_drop,
            'threshold': threshold
        }


def main():
    """Example usage."""
    detector = AnomalyDetector()
    
    # Volume anomaly detection
    historical = [1000, 1050, 980, 1020, 990, 1010, 1005, 995, 1015, 1000]
    current = 500  # Anomaly
    result = detector.detect_volume_anomaly(historical, current)
    print(f"Volume anomaly: {result}")
    
    # Schema change detection
    ref_schema = {'id': 'string', 'name': 'string', 'age': 'integer'}
    curr_schema = {'id': 'string', 'name': 'string', 'age': 'float', 'email': 'string'}
    result = detector.detect_schema_change(ref_schema, curr_schema)
    print(f"Schema change: {result}")


if __name__ == "__main__":
    main()
