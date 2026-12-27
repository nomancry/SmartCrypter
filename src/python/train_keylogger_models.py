#!/usr/bin/env python3
"""
RaptorCrypt Keylogger AI Model Training Script with Federated Self-Learning
Trains AI models for keystroke analysis and pattern recognition with distributed privacy-preserving learning

Models trained:
1. Data Analyzer ONNX model - Analyzes keystroke patterns for sensitive data
2. Pattern Recognition model - Identifies typing patterns and behaviors
3. Federated self-learning capabilities for distributed training with privacy
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os
from pathlib import Path
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
import onnxruntime as ort
from self_learning_framework import get_self_learning_model, start_self_learning, save_all_self_learning_models, create_federated_model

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
    """Train the main data analyzer model with self-learning"""
    print("🧠 Training Data Analyzer model with self-learning...")

    # Initialize federated self-learning model
    data_analyzer = create_federated_model("keylogger_data_analyzer", "classifier")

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

    # Fit the federated self-learning model
    data_analyzer.federated_fit(X_train, y_train, rounds=5)

    # Evaluate initial performance
    y_pred = data_analyzer.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Scale training data for ONNX conversion
    data_analyzer.scaler.fit(X_train)
    X_train_scaled = data_analyzer.scaler.transform(X_train)

    return data_analyzer, data_analyzer.scaler, label_encoder, X_train_scaled

def train_pattern_recognition_model():
    """Train pattern recognition model for anomaly detection with self-learning"""
    print("🔍 Training Pattern Recognition model with self-learning...")

    # Initialize federated self-learning model for anomaly detection
    pattern_detector = create_federated_model("keylogger_pattern_detector", "classifier")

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

    # Initialize self-learning model
    if pattern_detector.online_model is None:
        pattern_detector.initialize_models(X.shape[1])

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Federated training for pattern recognition
    pattern_detector.federated_fit(X_train, y_train, rounds=5)

    # Evaluate initial performance
    X_test_scaled = pattern_detector.scaler.transform(X_test)
    y_pred = pattern_detector.batch_model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")
    # Online learning for anomaly patterns
    print("🔄 Starting online learning for pattern recognition...")
    for i in range(min(50, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        anomaly_type = "suspicious_pattern" if sample_y == 1 else "normal_behavior"
        feedback = {
            'anomaly_type': anomaly_type,
            'behavior_category': 'automated_input' if sample_X[0] < 10 else 'human_typing',
            'learning_stage': 'anomaly_adaptation'
        }

        pattern_detector.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 15 == 0:
            print(f"   Learned from {i+1} behavior patterns...")

    # Final evaluation
    final_accuracy = pattern_detector.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final pattern detector accuracy: {final_accuracy:.4f}")
    return pattern_detector, pattern_detector.scaler

def save_models():
    """Train and save all keylogger AI models with self-learning"""
    print("🚀 Training RaptorCrypt Keylogger AI Models with Self-Learning")
    print("=" * 60)

    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir / "../../models/keylogger"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Train data analyzer model
    analyzer_model, analyzer_scaler, label_encoder, X_train_scaled = train_data_analyzer_model()

    # Save data analyzer model with federated self-learning
    analyzer_path = output_dir / "ai_analyzer.pkl"
    try:
        with open(analyzer_path, 'wb') as f:
            pickle.dump({
                'model': analyzer_model,
                'scaler': analyzer_scaler,
                'label_encoder': label_encoder,
                'federated_learning': True,
                'federated_stats': analyzer_model.get_federated_stats()
            }, f)
        print(f"✅ Federated self-learning data analyzer model saved: {analyzer_path}")
    except Exception as e:
        print(f"⚠️  Could not pickle federated model, saving basic model: {e}")
        # Save just the sklearn components
        with open(analyzer_path, 'wb') as f:
            pickle.dump({
                'scaler': analyzer_scaler,
                'label_encoder': label_encoder,
                'federated_learning': True,
                'federated_stats': analyzer_model.get_federated_stats()
            }, f)
        print(f"✅ Federated model metadata saved: {analyzer_path}")

    # Convert to ONNX for Rust integration
    print("🔄 Converting to ONNX format...")
    # Use the number of features from the training data
    n_features = X_train_scaled.shape[1]
    initial_type = [('float_input', FloatTensorType([None, n_features]))]
    onnx_model = convert_sklearn(analyzer_model.batch_model, initial_types=initial_type)

    # Save ONNX model
    onnx_path = output_dir / "ai_keylogger_analyzer.onnx"
    with open(onnx_path, "wb") as f:
        f.write(onnx_model.SerializeToString())

    print(f"✅ ONNX model saved: {onnx_path}")

    # Test ONNX model
    print("🧪 Testing ONNX model inference...")
    session = ort.InferenceSession(str(onnx_path))
    input_name = session.get_inputs()[0].name

    # Test with sample data
    test_sample = X_train_scaled[:5]
    for i, sample in enumerate(test_sample):
        sample = sample.reshape(1, -1).astype(np.float32)
        result = session.run(None, {input_name: sample})
        print(f"  Sample {i}: Input shape {sample.shape} -> Output {result[0].flatten()[:3]}")

    # Train pattern recognition model
    pattern_model, pattern_scaler = train_pattern_recognition_model()

    # Save pattern recognition model with federated self-learning
    pattern_path = output_dir / "pattern_model.pkl"
    try:
        with open(pattern_path, 'wb') as f:
            pickle.dump({
                'model': pattern_model,
                'scaler': pattern_scaler,
                'federated_learning': True,
                'federated_stats': pattern_model.get_federated_stats()
            }, f)
        print(f"✅ Federated self-learning pattern recognition model saved: {pattern_path}")
    except Exception as e:
        print(f"⚠️  Could not pickle federated model, saving basic model: {e}")
        # Save just the sklearn components
        with open(pattern_path, 'wb') as f:
            pickle.dump({
                'scaler': pattern_scaler,
                'federated_learning': True,
                'federated_stats': pattern_model.get_federated_stats()
            }, f)
        print(f"✅ Federated model metadata saved: {pattern_path}")

    print(f"✅ Self-learning pattern recognition model saved: {pattern_path}")

    # Save label encoder separately for reference
    encoder_path = output_dir / "label_encoder.pkl"
    with open(encoder_path, 'wb') as f:
        pickle.dump(label_encoder, f)

    print(f"✅ Label encoder saved: {encoder_path}")

    # Start continuous learning
    start_self_learning()

    print("\n🎯 Keylogger AI Models Training Complete!")
    print("Models saved in models/keylogger/")
    print("- ai_analyzer.pkl - Self-learning data analysis and classification")
    print("- ai_keylogger_analyzer.onnx - ONNX model for Rust integration")
    print("- pattern_model.pkl - Self-learning anomaly detection")
    print("- label_encoder.pkl - Label encoding reference")
    print("🔄 Continuous learning is now active for ongoing adaptation")

def validate_models():
    """Validate trained models"""
    print("🔍 Validating Keylogger AI Models...")

    output_dir = Path("core/keylogger/src")

    # Check if models exist
    analyzer_pkl = output_dir / "ai_analyzer.pkl"
    pattern_pkl = output_dir / "pattern_model.pkl"

    models_found = 0

    if analyzer_pkl.exists():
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
        # Save all self-learning models
        save_all_self_learning_models()
        print("💾 All self-learning models saved")