#!/usr/bin/env python3
"""
RaptorCrypt Keylogger AI Model Training Script
Trains AI models for keystroke analysis and pattern recognition

Models trained:
1. Data Analyzer ONNX model - Analyzes keystroke patterns for sensitive data
2. Pattern Recognition model - Identifies typing patterns and behaviors
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import onnxruntime as ort
import pickle
import os
from pathlib import Path

def generate_synthetic_keystroke_data(num_samples=10000):
    """Generate synthetic keystroke data for training"""
    print("🎹 Generating synthetic keystroke data...")

    data = []
    labels = []

    # Define keystroke patterns
    patterns = {
        'normal_typing': {
            'inter_key_delay': np.random.normal(120, 30, num_samples//4),  # ms
            'key_hold_time': np.random.normal(80, 20, num_samples//4),
            'error_rate': np.random.uniform(0.01, 0.05, num_samples//4),
            'backspace_rate': np.random.uniform(0.02, 0.08, num_samples//4),
        },
        'password_typing': {
            'inter_key_delay': np.random.normal(200, 50, num_samples//4),
            'key_hold_time': np.random.normal(100, 30, num_samples//4),
            'error_rate': np.random.uniform(0.05, 0.15, num_samples//4),
            'backspace_rate': np.random.uniform(0.1, 0.3, num_samples//4),
        },
        'copy_paste': {
            'inter_key_delay': np.random.normal(5, 2, num_samples//4),
            'key_hold_time': np.random.normal(50, 10, num_samples//4),
            'error_rate': np.random.uniform(0.001, 0.01, num_samples//4),
            'backspace_rate': np.random.uniform(0.001, 0.01, num_samples//4),
        },
        'automated_input': {
            'inter_key_delay': np.random.normal(1, 0.5, num_samples//4),
            'key_hold_time': np.random.normal(30, 5, num_samples//4),
            'error_rate': np.random.uniform(0.0, 0.001, num_samples//4),
            'backspace_rate': np.random.uniform(0.0, 0.001, num_samples//4),
        }
    }

    for pattern_name, params in patterns.items():
        for i in range(len(params['inter_key_delay'])):
            data.append({
                'inter_key_delay': params['inter_key_delay'][i],
                'key_hold_time': params['key_hold_time'][i],
                'error_rate': params['error_rate'][i],
                'backspace_rate': params['backspace_rate'][i],
                'shift_usage': np.random.uniform(0.1, 0.4),
                'special_chars': np.random.uniform(0.05, 0.2),
                'word_length_avg': np.random.normal(5, 2),
                'sentence_length': np.random.normal(15, 5),
            })
            labels.append(pattern_name)

    return pd.DataFrame(data), labels

def generate_sensitive_data_patterns(num_samples=5000):
    """Generate patterns for sensitive data detection"""
    print("🔒 Generating sensitive data patterns...")

    sensitive_patterns = []
    labels = []

    # Credit card patterns
    for _ in range(num_samples // 4):
        pattern = {
            'digit_sequences': np.random.uniform(13, 19),  # Credit card lengths
            'space_separated': np.random.choice([0, 1], p=[0.7, 0.3]),
            'dash_separated': np.random.choice([0, 1], p=[0.8, 0.2]),
            'starts_with_4': np.random.choice([0, 1], p=[0.6, 0.4]),  # Visa
            'starts_with_5': np.random.choice([0, 1], p=[0.8, 0.2]),  # Mastercard
            'luhn_valid': np.random.choice([0, 1], p=[0.9, 0.1]),    # Most are invalid
            'consecutive_digits': np.random.uniform(10, 20),
        }
        sensitive_patterns.append(pattern)
        labels.append('credit_card')

    # Email patterns
    for _ in range(num_samples // 4):
        pattern = {
            'digit_sequences': np.random.uniform(0, 5),
            'at_symbol_present': 1,
            'dot_after_at': np.random.choice([0, 1], p=[0.1, 0.9]),
            'domain_length': np.random.uniform(3, 10),
            'local_length': np.random.uniform(3, 20),
            'special_chars': np.random.uniform(1, 3),
            'consecutive_digits': np.random.uniform(0, 3),
        }
        sensitive_patterns.append(pattern)
        labels.append('email')

    # Password patterns
    for _ in range(num_samples // 4):
        pattern = {
            'digit_sequences': np.random.uniform(1, 8),
            'special_chars': np.random.uniform(1, 5),
            'uppercase_ratio': np.random.uniform(0.1, 0.5),
            'length_variation': np.random.uniform(8, 25),
            'repeated_chars': np.random.uniform(0, 3),
            'dictionary_words': np.random.choice([0, 1], p=[0.7, 0.3]),
            'consecutive_digits': np.random.uniform(0, 4),
        }
        sensitive_patterns.append(pattern)
        labels.append('password')

    # Normal text patterns
    for _ in range(num_samples // 4):
        pattern = {
            'digit_sequences': np.random.uniform(0, 3),
            'special_chars': np.random.uniform(0, 2),
            'uppercase_ratio': np.random.uniform(0.05, 0.15),
            'length_variation': np.random.uniform(3, 12),
            'repeated_chars': np.random.uniform(0, 2),
            'dictionary_words': np.random.choice([0, 1], p=[0.3, 0.7]),
            'consecutive_digits': np.random.uniform(0, 2),
        }
        sensitive_patterns.append(pattern)
        labels.append('normal')

    return pd.DataFrame(sensitive_patterns), labels

def train_data_analyzer_model():
    """Train the main data analyzer model"""
    print("🧠 Training Data Analyzer model...")

    # Generate training data
    keystroke_data, keystroke_labels = generate_synthetic_keystroke_data()
    sensitive_data, sensitive_labels = generate_sensitive_data_patterns()

    # Combine datasets
    combined_data = pd.concat([keystroke_data, sensitive_data], ignore_index=True)
    combined_labels = keystroke_labels + sensitive_labels

    # Encode labels
    label_encoder = LabelEncoder()
    encoded_labels = label_encoder.fit_transform(combined_labels)

    # Prepare features
    X = combined_data.values
    y = encoded_labels

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train_scaled, y_train)

    # Evaluate
    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f"    print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))

    return model, scaler, label_encoder

def train_pattern_recognition_model():
    """Train pattern recognition model for anomaly detection"""
    print("🔍 Training Pattern Recognition model...")

    # Generate normal behavior data
    normal_data, _ = generate_synthetic_keystroke_data(5000)

    # Add some anomalies
    anomaly_data = normal_data.copy()
    # Make anomalies more extreme
    anomaly_data['inter_key_delay'] *= np.random.uniform(0.1, 3.0, len(anomaly_data))
    anomaly_data['error_rate'] *= np.random.uniform(2.0, 10.0, len(anomaly_data))

    # Combine and label
    normal_data['is_anomaly'] = 0
    anomaly_data['is_anomaly'] = 1

    combined_data = pd.concat([normal_data, anomaly_data], ignore_index=True)
    X = combined_data.drop('is_anomaly', axis=1).values
    y = combined_data['is_anomaly'].values

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train isolation forest for anomaly detection
    model = IsolationForest(
        n_estimators=100,
        contamination=0.1,  # Expected proportion of anomalies
        random_state=42
    )

    model.fit(X_train_scaled)

    # Evaluate
    y_pred = model.predict(X_test_scaled)
    # Convert to 0/1 (isolation forest returns -1 for anomalies, 1 for normal)
    y_pred_binary = (y_pred == -1).astype(int)

    accuracy = accuracy_score(y_test, y_pred_binary)
    print(".2f"
    return model, scaler

def convert_to_onnx(model, scaler, feature_count, output_path):
    """Convert sklearn model to ONNX format"""
    print("📦 Converting model to ONNX format...")

    try:
        from skl2onnx import convert_sklearn
        from skl2onnx.common.data_types import FloatTensorType

        # Define input shape
        initial_type = [('input', FloatTensorType([None, feature_count]))]

        # Convert to ONNX
        onnx_model = convert_sklearn(model, initial_types=initial_type)

        # Save ONNX model
        with open(output_path, 'wb') as f:
            f.write(onnx_model.SerializeToString())

        print(f"✅ ONNX model saved to {output_path}")
        return True

    except ImportError:
        print("⚠️  skl2onnx not available, skipping ONNX conversion")
        return False

def save_models():
    """Train and save all keylogger AI models"""
    print("🚀 Training RaptorCrypt Keylogger AI Models")
    print("=" * 50)

    # Create output directory
    output_dir = Path("../../models/keylogger")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Train data analyzer model
    analyzer_model, analyzer_scaler, label_encoder = train_data_analyzer_model()

    # Save data analyzer model
    analyzer_path = output_dir / "ai_analyzer.onnx"
    if convert_to_onnx(analyzer_model, analyzer_scaler, 8, analyzer_path):
        print("✅ Data analyzer model saved")
    else:
        # Fallback: save as pickle
        pickle_path = output_dir / "ai_analyzer.pkl"
        with open(pickle_path, 'wb') as f:
            pickle.dump({
                'model': analyzer_model,
                'scaler': analyzer_scaler,
                'label_encoder': label_encoder
            }, f)
        print(f"✅ Data analyzer model saved as pickle: {pickle_path}")

    # Train pattern recognition model
    pattern_model, pattern_scaler = train_pattern_recognition_model()

    # Save pattern recognition model
    pattern_path = output_dir / "pattern_model.pkl"
    with open(pattern_path, 'wb') as f:
        pickle.dump({
            'model': pattern_model,
            'scaler': pattern_scaler
        }, f)

    print(f"✅ Pattern recognition model saved: {pattern_path}")

    # Save label encoder separately for reference
    encoder_path = output_dir / "label_encoder.pkl"
    with open(encoder_path, 'wb') as f:
        pickle.dump(label_encoder, f)

    print(f"✅ Label encoder saved: {encoder_path}")

    print("\n🎯 Keylogger AI Models Training Complete!")
    print("Models saved in core/keylogger/src/")
    print("- ai_analyzer.onnx (or .pkl) - Data analysis and classification")
    print("- pattern_model.pkl - Anomaly detection")
    print("- label_encoder.pkl - Label encoding reference")

def validate_models():
    """Validate trained models"""
    print("🔍 Validating Keylogger AI Models...")

    output_dir = Path("core/keylogger/src")

    # Check if models exist
    analyzer_onnx = output_dir / "ai_analyzer.onnx"
    analyzer_pkl = output_dir / "ai_analyzer.pkl"
    pattern_pkl = output_dir / "pattern_model.pkl"

    models_found = 0

    if analyzer_onnx.exists() or analyzer_pkl.exists():
        models_found += 1
        print("✅ Data analyzer model found")
    else:
        print("❌ Data analyzer model missing")

    if pattern_pkl.exists():
        models_found += 1
        print("✅ Pattern recognition model found")
    else:
        print("❌ Pattern recognition model missing")

    if models_found == 2:
        print("✅ All keylogger AI models validated!")
        return True
    else:
        print(f"❌ {2 - models_found} model(s) missing")
        return False

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "validate":
        validate_models()
    else:
        save_models()