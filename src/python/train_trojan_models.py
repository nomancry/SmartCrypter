#!/usr/bin/env python3
"""
RaptorCrypt Trojan AI Model Training Script with Self-Learning
Trains AI models for behavior analysis, evasion optimization, and anomaly detection with autonomous learning

Models trained:
1. Behavior Analyzer ONNX model - Classifies system behavior as normal or suspicious
2. Evasion Optimizer model - Optimizes evasion strategies based on environment
3. Anomaly Detector model - Detects anomalous system behavior patterns
4. Self-learning capabilities for continuous adaptation
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.ensemble import IsolationForest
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

def generate_behavior_data(num_samples=7000):
    """Generate synthetic behavior analysis data"""
    print("🤖 Generating synthetic behavior analysis data...")

    data = []
    labels = []

    # Define behavior patterns
    behaviors = {
        'normal_user': {
            'cpu_usage': np.random.uniform(5, 25, num_samples//3),
            'memory_usage': np.random.uniform(30, 60, num_samples//3),
            'network_connections': np.random.poisson(3, num_samples//3),
            'file_operations': np.random.poisson(10, num_samples//3),
            'registry_access': np.random.poisson(2, num_samples//3),
            'suspicious': 0
        },
        'suspicious_activity': {
            'cpu_usage': np.random.uniform(15, 45, num_samples//3),
            'memory_usage': np.random.uniform(40, 80, num_samples//3),
            'network_connections': np.random.poisson(8, num_samples//3),
            'file_operations': np.random.poisson(25, num_samples//3),
            'registry_access': np.random.poisson(6, num_samples//3),
            'suspicious': 1
        },
        'malicious_behavior': {
            'cpu_usage': np.random.uniform(30, 80, num_samples//3),
            'memory_usage': np.random.uniform(60, 95, num_samples//3),
            'network_connections': np.random.poisson(15, num_samples//3),
            'file_operations': np.random.poisson(50, num_samples//3),
            'registry_access': np.random.poisson(12, num_samples//3),
            'suspicious': 1
        }
    }

    for behavior_name, config in behaviors.items():
        for i in range(len(config['cpu_usage'])):
            features = {
                'cpu_usage': config['cpu_usage'][i],
                'memory_usage': config['memory_usage'][i],
                'network_connections': config['network_connections'][i],
                'file_operations': config['file_operations'][i],
                'registry_access': config['registry_access'][i],
                'process_count': np.random.poisson(20),
                'thread_count': np.random.poisson(50),
                'disk_io': np.random.exponential(1000),
                'behavior_hash': hash(behavior_name) % 1000 / 1000.0
            }

            data.append(features)
            labels.append(config['suspicious'])

    return pd.DataFrame(data), labels

def generate_evasion_data(num_samples=5000):
    """Generate synthetic evasion optimization data"""
    print("🛡️ Generating synthetic evasion optimization data...")

    data = []
    targets = []

    for _ in range(num_samples):
        # Current environment factors
        security_software = np.random.uniform(0.1, 1.0)
        network_monitoring = np.random.uniform(0.1, 1.0)
        system_load = np.random.uniform(0.1, 1.0)
        user_activity = np.random.uniform(0.1, 1.0)
        detection_history = np.random.uniform(0.0, 0.5)

        # Current evasion parameters
        sleep_interval = np.random.uniform(30, 300)
        cpu_limit = np.random.uniform(10, 50)
        memory_limit = np.random.uniform(20, 60)
        network_quiet_period = np.random.uniform(60, 600)

        # Target optimization metrics (lower detection risk, maintain functionality)
        target_detection_risk = security_software * 0.3 + network_monitoring * 0.4 + detection_history * 0.3
        target_detection_risk = min(target_detection_risk, 0.9)  # Cap at 90%
        target_functionality = 1.0 - (sleep_interval / 600) * 0.5 - (cpu_limit / 100) * 0.3 - (memory_limit / 100) * 0.2
        target_stealth = 1.0 - system_load * 0.4 - user_activity * 0.6
        target_efficiency = (target_functionality + target_stealth) / 2

        features = {
            'security_software': security_software,
            'network_monitoring': network_monitoring,
            'system_load': system_load,
            'user_activity': user_activity,
            'detection_history': detection_history,
            'current_sleep_interval': sleep_interval,
            'current_cpu_limit': cpu_limit,
            'current_memory_limit': memory_limit,
            'current_network_quiet': network_quiet_period
        }

        targets.append({
            'target_detection_risk': target_detection_risk,
            'target_functionality': target_functionality,
            'target_stealth': target_stealth,
            'target_efficiency': target_efficiency
        })

        data.append(features)

    return pd.DataFrame(data), pd.DataFrame(targets)

def generate_anomaly_data(num_samples=6000):
    """Generate synthetic anomaly detection data"""
    print("🔍 Generating synthetic anomaly detection data...")

    data = []
    labels = []

    for _ in range(num_samples):
        # Normal system behavior
        if np.random.random() < 0.9:  # 90% normal
            cpu_usage = np.random.normal(15, 5)
            memory_usage = np.random.normal(45, 10)
            network_traffic = np.random.exponential(100)
            file_access = np.random.poisson(8)
            process_creation = np.random.poisson(2)
            is_anomaly = 0
        else:  # 10% anomalous
            cpu_usage = np.random.normal(60, 15)
            memory_usage = np.random.normal(85, 10)
            network_traffic = np.random.exponential(1000)
            file_access = np.random.poisson(30)
            process_creation = np.random.poisson(10)
            is_anomaly = 1

        features = {
            'cpu_usage': cpu_usage,
            'memory_usage': memory_usage,
            'network_traffic': network_traffic,
            'file_access_count': file_access,
            'process_creation_count': process_creation,
            'disk_io_operations': np.random.poisson(15),
            'registry_operations': np.random.poisson(3),
            'system_calls': np.random.poisson(1000),
            'entropy_score': np.random.uniform(0.1, 0.9)
        }

        data.append(features)
        labels.append(is_anomaly)

    return pd.DataFrame(data), labels

def train_behavior_analyzer_model():
    """Train the behavior analyzer model with self-learning"""
    print("🤖 Training Behavior Analyzer model with self-learning...")

    # Initialize self-learning model
    behavior_analyzer = get_self_learning_model("trojan_behavior_analyzer", "classifier", 0.01)

    # Generate training data
    behavior_data, behavior_labels = generate_behavior_data()

    # Prepare features
    X = behavior_data.values
    y = np.array(behavior_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    behavior_analyzer.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = behavior_analyzer.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for behavior adaptation
    print("🔄 Starting online learning for behavior analysis...")
    for i in range(min(35, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        behavior_type = "suspicious_behavior" if sample_y == 1 else "normal_behavior"
        feedback = {
            'behavior_type': behavior_type,
            'detection_risk': 'high' if sample_y == 1 else 'low',
            'learning_stage': 'behavior_adaptation'
        }

        behavior_analyzer.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} behavior patterns...")

    # Final evaluation
    final_accuracy = behavior_analyzer.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final behavior analyzer accuracy: {final_accuracy:.4f}")

    return behavior_analyzer, behavior_analyzer.scaler

def train_evasion_optimizer_model():
    """Train the evasion optimizer model with self-learning"""
    print("🛡️ Training Evasion Optimizer model with self-learning...")

    # Initialize self-learning model for multi-output regression
    evasion_optimizer = get_self_learning_model("trojan_evasion_optimizer", "regressor", 0.01)

    # Generate training data
    evasion_data, evasion_targets = generate_evasion_data()

    # Prepare features and targets
    X = evasion_data.values
    y = evasion_targets.values  # Multi-output: detection_risk, functionality, stealth, efficiency

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    evasion_optimizer.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = evasion_optimizer.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    print(".4f")

    # Online learning for evasion optimization
    print("🔄 Starting online learning for evasion optimization...")
    for i in range(min(25, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        feedback = {
            'optimization_type': 'adaptive_evasion',
            'environment_type': 'hostile' if sample_X[0] > 0.7 else 'normal',
            'learning_stage': 'evasion_optimization'
        }

        evasion_optimizer.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 8 == 0:
            print(f"   Learned from {i+1} evasion samples...")

    # Final evaluation
    final_mse = mean_squared_error([y_test[0]], evasion_optimizer.predict(np.array([X_test[0]])))
    print(f"   Final evasion optimizer MSE: {final_mse:.4f}")

    return evasion_optimizer, evasion_optimizer.scaler

def train_anomaly_detector_model():
    """Train the anomaly detector model with self-learning"""
    print("🔍 Training Anomaly Detector model with self-learning...")

    # Initialize self-learning model
    anomaly_detector = get_self_learning_model("trojan_anomaly_detector", "classifier", 0.01)

    # Generate training data
    anomaly_data, anomaly_labels = generate_anomaly_data()

    # Prepare features
    X = anomaly_data.values
    y = np.array(anomaly_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    anomaly_detector.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = anomaly_detector.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for anomaly adaptation
    print("🔄 Starting online learning for anomaly detection...")
    for i in range(min(30, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        anomaly_type = "anomalous_behavior" if sample_y == 1 else "normal_behavior"
        feedback = {
            'anomaly_type': anomaly_type,
            'detection_sensitivity': 'high' if sample_y == 1 else 'normal',
            'learning_stage': 'anomaly_adaptation'
        }

        anomaly_detector.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} anomaly patterns...")

    # Final evaluation
    final_accuracy = anomaly_detector.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final anomaly detector accuracy: {final_accuracy:.4f}")

    return anomaly_detector, anomaly_detector.scaler

class SelfLearningTrojanTrainer:
    """Self-learning trojan AI model trainer"""

    def __init__(self):
        self.models = {}

    def train_all_models(self):
        """Train all trojan AI models with self-learning"""
        print("🐎 Training RaptorCrypt Trojan AI Models with Self-Learning")
        print("=" * 65)

        # Train behavior analyzer model
        behavior_model, behavior_scaler = train_behavior_analyzer_model()
        self.models['behavior_analyzer'] = {
            'model': behavior_model,
            'scaler': behavior_scaler
        }

        # Train evasion optimizer model
        evasion_model, evasion_scaler = train_evasion_optimizer_model()
        self.models['evasion_optimizer'] = {
            'model': evasion_model,
            'scaler': evasion_scaler
        }

        # Train anomaly detector model
        anomaly_model, anomaly_scaler = train_anomaly_detector_model()
        self.models['anomaly_detector'] = {
            'model': anomaly_model,
            'scaler': anomaly_scaler
        }

        # Save models
        self.save_models()

        print("✅ All trojan models trained with self-learning capabilities!")

    def save_models(self):
        """Save all trained models"""
        script_dir = Path(__file__).parent
        output_dir = script_dir / "../../models/trojan"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save behavior analyzer model
        behavior_path = output_dir / "behavior_analyzer.pkl"
        with open(behavior_path, 'wb') as f:
            pickle.dump({
                'model': self.models['behavior_analyzer']['model'],
                'scaler': self.models['behavior_analyzer']['scaler'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_behavior_path = output_dir / "behavior_analyzer.onnx"
        n_features = self.models['behavior_analyzer']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['behavior_analyzer']['model'].batch_model, initial_types=initial_type)
        with open(onnx_behavior_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        # Save evasion optimizer model
        evasion_path = output_dir / "evasion_optimizer.pkl"
        with open(evasion_path, 'wb') as f:
            pickle.dump({
                'model': self.models['evasion_optimizer']['model'],
                'scaler': self.models['evasion_optimizer']['scaler'],
                'self_learning': True
            }, f)

        # Save anomaly detector model
        anomaly_path = output_dir / "anomaly_detector.pkl"
        with open(anomaly_path, 'wb') as f:
            pickle.dump({
                'model': self.models['anomaly_detector']['model'],
                'scaler': self.models['anomaly_detector']['scaler'],
                'self_learning': True
            }, f)

        print("💾 Trojan models saved successfully!")

def save_models():
    """Train and save all trojan AI models with self-learning"""
    trainer = SelfLearningTrojanTrainer()
    trainer.train_all_models()

if __name__ == "__main__":
    save_models()