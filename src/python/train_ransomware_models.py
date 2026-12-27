#!/usr/bin/env python3
"""
RaptorCrypt Ransomware AI Model Training Script with Self-Learning
Trains AI models for target selection, EDR fingerprinting, and evolution with autonomous learning

Models trained:
1. Target Selection ONNX model - Intelligent file prioritization for encryption
2. EDR Fingerprinting model - Automated EDR detection and classification
3. Evolution Engine model - Self-adaptation and continuous improvement
4. Self-learning capabilities for continuous adaptation
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, accuracy_score, mean_squared_error
import pickle
import os
from pathlib import Path
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
import onnxruntime as ort
from self_learning_framework import get_self_learning_model, start_self_learning, save_all_self_learning_models

def generate_file_targeting_data(num_samples=10000):
    """Generate synthetic file targeting data for training"""
    print("📁 Generating synthetic file targeting data...")

    data = []
    labels = []

    # Define file types and their encryption priorities
    file_priorities = {
        'critical_system': {'priority': 1.0, 'encrypt': True},
        'user_documents': {'priority': 0.9, 'encrypt': True},
        'media_files': {'priority': 0.7, 'encrypt': True},
        'temporary_files': {'priority': 0.1, 'encrypt': False},
        'system_backups': {'priority': 0.8, 'encrypt': True},
        'application_data': {'priority': 0.6, 'encrypt': True},
        'cache_files': {'priority': 0.05, 'encrypt': False},
        'logs': {'priority': 0.3, 'encrypt': False}
    }

    for file_type, config in file_priorities.items():
        for _ in range(num_samples // len(file_priorities)):
            # File characteristics
            file_size = np.random.exponential(1000000)  # bytes
            access_time = np.random.uniform(0, 365)  # days since last access
            modification_time = np.random.uniform(0, 365)  # days since modification
            creation_time = np.random.uniform(0, 365)  # days since creation
            file_path_depth = np.random.poisson(3)  # directory depth
            has_backup = np.random.choice([0, 1], p=[0.7, 0.3])
            is_hidden = np.random.choice([0, 1], p=[0.9, 0.1])
            is_system = 1 if file_type == 'critical_system' else 0
            extension_risk = np.random.uniform(0, 1)  # risk score based on extension

            features = {
                'file_size': file_size,
                'access_time_days': access_time,
                'modification_time_days': modification_time,
                'creation_time_days': creation_time,
                'path_depth': file_path_depth,
                'has_backup': has_backup,
                'is_hidden': is_hidden,
                'is_system': is_system,
                'extension_risk': extension_risk,
                'file_type_encoded': hash(file_type) % 1000 / 1000.0
            }

            data.append(features)
            labels.append(config['encrypt'])

    return pd.DataFrame(data), labels

def generate_edr_fingerprinting_data(num_samples=5000):
    """Generate synthetic EDR fingerprinting data"""
    print("🔍 Generating synthetic EDR fingerprinting data...")

    data = []
    labels = []

    # EDR systems to detect
    edr_systems = ['crowdstrike', 'defender', 'sentinelone', 'mcafee', 'eset', 'kasperksy', 'bitdefender', 'trendmicro', 'none']

    for edr_type in edr_systems:
        for _ in range(num_samples // len(edr_systems)):
            # System characteristics that indicate EDR presence
            kernel_hooks = np.random.poisson(50) if edr_type != 'none' else np.random.poisson(5)
            userland_hooks = np.random.poisson(100) if edr_type != 'none' else np.random.poisson(10)
            network_filters = np.random.poisson(20) if edr_type != 'none' else np.random.poisson(2)
            process_injections = np.random.poisson(30) if edr_type != 'none' else np.random.poisson(3)
            registry_modifications = np.random.poisson(15) if edr_type != 'none' else np.random.poisson(1)
            driver_count = np.random.poisson(25) if edr_type != 'none' else np.random.poisson(8)
            service_count = np.random.poisson(40) if edr_type != 'none' else np.random.poisson(12)
            memory_scans = np.random.poisson(10) if edr_type != 'none' else 0

            features = {
                'kernel_hooks': kernel_hooks,
                'userland_hooks': userland_hooks,
                'network_filters': network_filters,
                'process_injections': process_injections,
                'registry_modifications': registry_modifications,
                'driver_count': driver_count,
                'service_count': service_count,
                'memory_scans': memory_scans,
                'entropy_score': np.random.uniform(0.1, 0.9),
                'signature_matches': np.random.poisson(5) if edr_type != 'none' else 0
            }

            data.append(features)
            labels.append(edr_type)

    return pd.DataFrame(data), labels

def generate_evolution_data(num_samples=3000):
    """Generate synthetic evolution engine data"""
    print("🔄 Generating synthetic evolution data...")

    data = []
    targets = []

    for _ in range(num_samples):
        # Current malware characteristics
        current_detection_rate = np.random.uniform(0.1, 0.9)
        current_size = np.random.exponential(1000000)  # bytes
        current_complexity = np.random.uniform(0.1, 1.0)
        current_entropy = np.random.uniform(0.1, 0.9)

        # Environment factors
        edr_strength = np.random.uniform(0.1, 1.0)
        system_hardening = np.random.uniform(0.1, 1.0)
        network_monitoring = np.random.uniform(0.1, 1.0)

        # Target evolution metrics
        target_detection_rate = current_detection_rate * np.random.uniform(0.5, 0.95)  # aim to reduce detection
        target_size = current_size * np.random.uniform(0.8, 1.2)  # slight size variation
        target_complexity = current_complexity * np.random.uniform(1.1, 1.5)  # increase complexity
        target_entropy = current_entropy * np.random.uniform(0.9, 1.1)  # slight entropy adjustment

        features = {
            'current_detection_rate': current_detection_rate,
            'current_size': current_size,
            'current_complexity': current_complexity,
            'current_entropy': current_entropy,
            'edr_strength': edr_strength,
            'system_hardening': system_hardening,
            'network_monitoring': network_monitoring
        }

        targets.append({
            'target_detection_rate': target_detection_rate,
            'target_size': target_size,
            'target_complexity': target_complexity,
            'target_entropy': target_entropy
        })

        data.append(features)

    return pd.DataFrame(data), pd.DataFrame(targets)

def train_target_selection_model():
    """Train the target selection model with self-learning"""
    print("🎯 Training Target Selection model with self-learning...")

    # Initialize self-learning model
    target_selector = get_self_learning_model("ransomware_target_selector", "classifier", 0.01)

    # Generate training data
    targeting_data, targeting_labels = generate_file_targeting_data()

    # Prepare features
    X = targeting_data.values
    y = np.array(targeting_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    target_selector.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = target_selector.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for target adaptation
    print("🔄 Starting online learning for target selection...")
    for i in range(min(50, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        file_type = "valuable_target" if sample_y == 1 else "low_value_target"
        feedback = {
            'target_type': file_type,
            'encryption_priority': 'high' if sample_y == 1 else 'low',
            'learning_stage': 'target_optimization'
        }

        target_selector.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 15 == 0:
            print(f"   Learned from {i+1} target samples...")

    # Final evaluation
    final_accuracy = target_selector.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final target selector accuracy: {final_accuracy:.4f}")

    return target_selector, target_selector.scaler

def train_edr_fingerprinting_model():
    """Train the EDR fingerprinting model with self-learning"""
    print("🔍 Training EDR Fingerprinting model with self-learning...")

    # Initialize self-learning model
    edr_detector = get_self_learning_model("ransomware_edr_detector", "classifier", 0.01)

    # Generate training data
    edr_data, edr_labels = generate_edr_fingerprinting_data()

    # Encode labels
    label_encoder = LabelEncoder()
    encoded_labels = label_encoder.fit_transform(edr_labels)

    # Prepare features
    X = edr_data.values
    y = encoded_labels

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    edr_detector.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = edr_detector.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for EDR adaptation
    print("🔄 Starting online learning for EDR detection...")
    for i in range(min(30, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        edr_type = label_encoder.inverse_transform([sample_y])[0]
        feedback = {
            'edr_type': edr_type,
            'detection_method': 'behavioral' if edr_type != 'none' else 'none',
            'learning_stage': 'edr_adaptation'
        }

        edr_detector.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} EDR samples...")

    # Final evaluation
    final_accuracy = edr_detector.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final EDR detector accuracy: {final_accuracy:.4f}")

    return edr_detector, edr_detector.scaler, label_encoder

def train_evolution_engine_model():
    """Train the evolution engine model with self-learning"""
    print("🔄 Training Evolution Engine model with self-learning...")

    # Initialize self-learning model for multi-output regression
    evolution_engine = get_self_learning_model("ransomware_evolution_engine", "regressor", 0.01)

    # Generate training data
    evolution_data, evolution_targets = generate_evolution_data()

    # Prepare features and targets
    X = evolution_data.values
    y = evolution_targets.values  # Multi-output: detection_rate, size, complexity, entropy

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    evolution_engine.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = evolution_engine.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    print(".4f")

    # Online learning for evolution optimization
    print("🔄 Starting online learning for evolution engine...")
    for i in range(min(25, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        feedback = {
            'evolution_type': 'adaptive_mutation',
            'optimization_target': 'stealth_improvement',
            'learning_stage': 'evolution_optimization'
        }

        evolution_engine.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 8 == 0:
            print(f"   Learned from {i+1} evolution samples...")

    # Final evaluation
    final_mse = mean_squared_error([y_test[0]], evolution_engine.predict(np.array([X_test[0]])))
    print(f"   Final evolution engine MSE: {final_mse:.4f}")

    return evolution_engine, evolution_engine.scaler

class SelfLearningRansomwareTrainer:
    """Self-learning ransomware AI model trainer"""

    def __init__(self):
        self.models = {}

    def train_all_models(self):
        """Train all ransomware AI models with self-learning"""
        print("💀 Training RaptorCrypt Ransomware AI Models with Self-Learning")
        print("=" * 70)

        # Train target selection model
        target_model, target_scaler = train_target_selection_model()
        self.models['target_selector'] = {
            'model': target_model,
            'scaler': target_scaler
        }

        # Train EDR fingerprinting model
        edr_model, edr_scaler, edr_encoder = train_edr_fingerprinting_model()
        self.models['edr_detector'] = {
            'model': edr_model,
            'scaler': edr_scaler,
            'encoder': edr_encoder
        }

        # Train evolution engine model
        evolution_model, evolution_scaler = train_evolution_engine_model()
        self.models['evolution_engine'] = {
            'model': evolution_model,
            'scaler': evolution_scaler
        }

        # Save models
        self.save_models()

        print("✅ All ransomware models trained with self-learning capabilities!")

    def save_models(self):
        """Save all trained models"""
        script_dir = Path(__file__).parent
        output_dir = script_dir / "../../models/ransomware"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save target selector model
        target_path = output_dir / "target_selector.pkl"
        with open(target_path, 'wb') as f:
            pickle.dump({
                'model': self.models['target_selector']['model'],
                'scaler': self.models['target_selector']['scaler'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_target_path = output_dir / "target_selector.onnx"
        n_features = self.models['target_selector']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['target_selector']['model'].batch_model, initial_types=initial_type)
        with open(onnx_target_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        # Save EDR detector model
        edr_path = output_dir / "edr_detector.pkl"
        with open(edr_path, 'wb') as f:
            pickle.dump({
                'model': self.models['edr_detector']['model'],
                'scaler': self.models['edr_detector']['scaler'],
                'encoder': self.models['edr_detector']['encoder'],
                'self_learning': True
            }, f)

        # Save evolution engine model
        evolution_path = output_dir / "evolution_engine.pkl"
        with open(evolution_path, 'wb') as f:
            pickle.dump({
                'model': self.models['evolution_engine']['model'],
                'scaler': self.models['evolution_engine']['scaler'],
                'self_learning': True
            }, f)

        print("💾 Ransomware models saved successfully!")

def save_models():
    """Train and save all ransomware AI models with self-learning"""
    trainer = SelfLearningRansomwareTrainer()
    trainer.train_all_models()

if __name__ == "__main__":
    save_models()