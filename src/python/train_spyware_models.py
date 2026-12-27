#!/usr/bin/env python3
"""
RaptorCrypt Spyware AI Model Training Script with Self-Learning
Trains AI models for keystroke analysis and sensitive pattern detection with autonomous learning

Models trained:
1. Keystroke Analyzer ONNX model - Analyzes keystroke patterns for sensitive data
2. Sensitive Pattern Analyzer model - Detects sensitive information patterns
3. Self-learning capabilities for continuous adaptation
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os
from pathlib import Path
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
import onnxruntime as ort
from self_learning_framework import get_self_learning_model, start_self_learning, save_all_self_learning_models

def generate_keystroke_data(num_samples=8000):
    """Generate synthetic keystroke data for training"""
    print("⌨️ Generating synthetic keystroke data...")

    data = []
    labels = []

    # Define keystroke patterns
    patterns = {
        'normal_typing': {
            'inter_key_delay': np.random.normal(120, 30, num_samples//4),
            'key_hold_time': np.random.normal(80, 20, num_samples//4),
            'error_rate': np.random.uniform(0.01, 0.05, num_samples//4),
            'contains_sensitive': 0
        },
        'password_entry': {
            'inter_key_delay': np.random.normal(200, 50, num_samples//4),
            'key_hold_time': np.random.normal(100, 30, num_samples//4),
            'error_rate': np.random.uniform(0.05, 0.15, num_samples//4),
            'contains_sensitive': 1
        },
        'credit_card_entry': {
            'inter_key_delay': np.random.normal(150, 40, num_samples//4),
            'key_hold_time': np.random.normal(90, 25, num_samples//4),
            'error_rate': np.random.uniform(0.02, 0.08, num_samples//4),
            'contains_sensitive': 1
        },
        'email_entry': {
            'inter_key_delay': np.random.normal(130, 35, num_samples//4),
            'key_hold_time': np.random.normal(85, 22, num_samples//4),
            'error_rate': np.random.uniform(0.03, 0.10, num_samples//4),
            'contains_sensitive': 1
        }
    }

    for pattern_name, config in patterns.items():
        for i in range(len(config['inter_key_delay'])):
            features = {
                'inter_key_delay': config['inter_key_delay'][i],
                'key_hold_time': config['key_hold_time'][i],
                'error_rate': config['error_rate'][i],
                'sequence_length': np.random.poisson(20),
                'has_special_chars': np.random.choice([0, 1], p=[0.7, 0.3]),
                'has_numbers': 1 if 'password' in pattern_name or 'credit' in pattern_name else np.random.choice([0, 1], p=[0.6, 0.4]),
                'has_at_symbol': 1 if 'email' in pattern_name else 0,
                'consecutive_numbers': np.random.poisson(4) if 'credit' in pattern_name else np.random.poisson(1),
                'pattern_type': hash(pattern_name) % 100 / 100.0
            }

            data.append(features)
            labels.append(config['contains_sensitive'])

    return pd.DataFrame(data), labels

def generate_sensitive_pattern_data(num_samples=6000):
    """Generate synthetic sensitive pattern data for training"""
    print("🔒 Generating synthetic sensitive pattern data...")

    data = []
    labels = []

    # Define sensitive data patterns
    patterns = {
        'credit_card': {
            'digit_ratio': np.random.uniform(0.6, 0.9, num_samples//6),
            'length_score': np.random.uniform(0.7, 1.0, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.3, 0.7], size=num_samples//6),
            'pattern_score': np.random.uniform(0.8, 1.0, num_samples//6),
            'sensitive_type': 1
        },
        'email': {
            'digit_ratio': np.random.uniform(0.1, 0.4, num_samples//6),
            'length_score': np.random.uniform(0.5, 0.9, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.9, 0.1], size=num_samples//6),
            'pattern_score': np.random.uniform(0.7, 1.0, num_samples//6),
            'sensitive_type': 2
        },
        'phone_number': {
            'digit_ratio': np.random.uniform(0.5, 0.8, num_samples//6),
            'length_score': np.random.uniform(0.6, 0.9, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.4, 0.6], size=num_samples//6),
            'pattern_score': np.random.uniform(0.6, 0.9, num_samples//6),
            'sensitive_type': 3
        },
        'password': {
            'digit_ratio': np.random.uniform(0.2, 0.6, num_samples//6),
            'length_score': np.random.uniform(0.4, 0.8, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.95, 0.05], size=num_samples//6),
            'pattern_score': np.random.uniform(0.5, 0.8, num_samples//6),
            'sensitive_type': 4
        },
        'social_security': {
            'digit_ratio': np.random.uniform(0.7, 1.0, num_samples//6),
            'length_score': np.random.uniform(0.8, 1.0, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.5, 0.5], size=num_samples//6),
            'pattern_score': np.random.uniform(0.9, 1.0, num_samples//6),
            'sensitive_type': 5
        },
        'normal_text': {
            'digit_ratio': np.random.uniform(0.05, 0.3, num_samples//6),
            'length_score': np.random.uniform(0.2, 0.7, num_samples//6),
            'has_spaces': np.random.choice([0, 1], p=[0.6, 0.4], size=num_samples//6),
            'pattern_score': np.random.uniform(0.1, 0.4, num_samples//6),
            'sensitive_type': 0
        }
    }

    for pattern_name, config in patterns.items():
        for i in range(len(config['digit_ratio'])):
            features = {
                'digit_ratio': config['digit_ratio'][i],
                'length_score': config['length_score'][i],
                'has_spaces': config['has_spaces'][i],
                'pattern_score': config['pattern_score'][i],
                'word_count': np.random.poisson(5),
                'capital_ratio': np.random.uniform(0.05, 0.3),
                'special_char_ratio': np.random.uniform(0.01, 0.2),
                'entropy_score': np.random.uniform(0.1, 0.9),
                'pattern_hash': hash(pattern_name) % 1000 / 1000.0
            }

            data.append(features)
            labels.append(config['sensitive_type'])

    return pd.DataFrame(data), labels

def train_keystroke_analyzer_model():
    """Train the keystroke analyzer model with self-learning"""
    print("⌨️ Training Keystroke Analyzer model with self-learning...")

    # Initialize self-learning model
    keystroke_analyzer = get_self_learning_model("spyware_keystroke_analyzer", "classifier", 0.01)

    # Generate training data
    keystroke_data, keystroke_labels = generate_keystroke_data()

    # Prepare features
    X = keystroke_data.values
    y = np.array(keystroke_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    keystroke_analyzer.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = keystroke_analyzer.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for keystroke adaptation
    print("🔄 Starting online learning for keystroke analysis...")
    for i in range(min(40, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        sensitivity = "sensitive_data" if sample_y == 1 else "normal_input"
        feedback = {
            'input_type': sensitivity,
            'behavior_pattern': 'automated_detection',
            'learning_stage': 'keystroke_adaptation'
        }

        keystroke_analyzer.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 12 == 0:
            print(f"   Learned from {i+1} keystroke patterns...")

    # Final evaluation
    final_accuracy = keystroke_analyzer.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final keystroke analyzer accuracy: {final_accuracy:.4f}")

    return keystroke_analyzer, keystroke_analyzer.scaler

def train_sensitive_pattern_analyzer_model():
    """Train the sensitive pattern analyzer model with self-learning"""
    print("🔍 Training Sensitive Pattern Analyzer model with self-learning...")

    # Initialize self-learning model
    pattern_analyzer = get_self_learning_model("spyware_pattern_analyzer", "classifier", 0.01)

    # Generate training data
    pattern_data, pattern_labels = generate_sensitive_pattern_data()

    # Encode labels
    label_encoder = LabelEncoder()
    encoded_labels = label_encoder.fit_transform(pattern_labels)

    # Prepare features
    X = pattern_data.values
    y = encoded_labels

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    pattern_analyzer.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = pattern_analyzer.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for pattern adaptation
    print("🔄 Starting online learning for pattern analysis...")
    for i in range(min(35, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        pattern_type = label_encoder.inverse_transform([sample_y])[0]
        feedback = {
            'pattern_type': str(pattern_type),
            'detection_confidence': 'high' if pattern_type != 0 else 'low',
            'learning_stage': 'pattern_adaptation'
        }

        pattern_analyzer.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} pattern samples...")

    # Final evaluation
    final_accuracy = pattern_analyzer.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final pattern analyzer accuracy: {final_accuracy:.4f}")

    return pattern_analyzer, pattern_analyzer.scaler, label_encoder

class SelfLearningSpywareTrainer:
    """Self-learning spyware AI model trainer"""

    def __init__(self):
        self.models = {}

    def train_all_models(self):
        """Train all spyware AI models with self-learning"""
        print("👁️ Training RaptorCrypt Spyware AI Models with Self-Learning")
        print("=" * 65)

        # Train keystroke analyzer model
        keystroke_model, keystroke_scaler = train_keystroke_analyzer_model()
        self.models['keystroke_analyzer'] = {
            'model': keystroke_model,
            'scaler': keystroke_scaler
        }

        # Train sensitive pattern analyzer model
        pattern_model, pattern_scaler, pattern_encoder = train_sensitive_pattern_analyzer_model()
        self.models['pattern_analyzer'] = {
            'model': pattern_model,
            'scaler': pattern_scaler,
            'encoder': pattern_encoder
        }

        # Save models
        self.save_models()

        print("✅ All spyware models trained with self-learning capabilities!")

    def save_models(self):
        """Save all trained models"""
        script_dir = Path(__file__).parent
        output_dir = script_dir / "../../models/spyware"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save keystroke analyzer model
        keystroke_path = output_dir / "keystroke_analyzer.pkl"
        with open(keystroke_path, 'wb') as f:
            pickle.dump({
                'model': self.models['keystroke_analyzer']['model'],
                'scaler': self.models['keystroke_analyzer']['scaler'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_keystroke_path = output_dir / "keystroke_analyzer.onnx"
        n_features = self.models['keystroke_analyzer']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['keystroke_analyzer']['model'].batch_model, initial_types=initial_type)
        with open(onnx_keystroke_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        # Save sensitive pattern analyzer model
        pattern_path = output_dir / "sensitive_pattern_analyzer.pkl"
        with open(pattern_path, 'wb') as f:
            pickle.dump({
                'model': self.models['pattern_analyzer']['model'],
                'scaler': self.models['pattern_analyzer']['scaler'],
                'encoder': self.models['pattern_analyzer']['encoder'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_pattern_path = output_dir / "sensitive_pattern_analyzer.onnx"
        n_features = self.models['pattern_analyzer']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['pattern_analyzer']['model'].batch_model, initial_types=initial_type)
        with open(onnx_pattern_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        print("💾 Spyware models saved successfully!")

def save_models():
    """Train and save all spyware AI models with self-learning"""
    trainer = SelfLearningSpywareTrainer()
    trainer.train_all_models()

if __name__ == "__main__":
    save_models()