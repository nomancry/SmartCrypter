#!/usr/bin/env python3
"""
RaptorCrypt Virus AI Model Training Script with Self-Learning
Trains AI models for file targeting, infection strategy, and payload timing with autonomous learning

Models trained:
1. File Targeting ONNX model - Intelligent file selection for infection
2. Infection Strategy model - Optimizes infection methods and patterns
3. Payload Timing model - Determines optimal payload activation times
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

def generate_file_targeting_data(num_samples=8000):
    """Generate synthetic file targeting data"""
    print("📁 Generating synthetic file targeting data...")

    data = []
    labels = []

    # Define file types and infection priorities
    file_types = {
        'system_executables': {
            'file_size': np.random.uniform(100000, 5000000, num_samples//5),
            'access_frequency': np.random.uniform(0.8, 1.0, num_samples//5),
            'modification_age': np.random.uniform(30, 365, num_samples//5),
            'is_system': 1,
            'has_dependencies': np.random.choice([0, 1], p=[0.2, 0.8], size=num_samples//5),
            'infection_priority': 1
        },
        'user_applications': {
            'file_size': np.random.uniform(50000, 1000000, num_samples//5),
            'access_frequency': np.random.uniform(0.6, 0.9, num_samples//5),
            'modification_age': np.random.uniform(7, 180, num_samples//5),
            'is_system': 0,
            'has_dependencies': np.random.choice([0, 1], p=[0.5, 0.5], size=num_samples//5),
            'infection_priority': 1
        },
        'documents': {
            'file_size': np.random.uniform(1000, 50000, num_samples//5),
            'access_frequency': np.random.uniform(0.3, 0.7, num_samples//5),
            'modification_age': np.random.uniform(1, 90, num_samples//5),
            'is_system': 0,
            'has_dependencies': np.random.choice([0, 1], p=[0.8, 0.2], size=num_samples//5),
            'infection_priority': 0
        },
        'temporary_files': {
            'file_size': np.random.uniform(100, 10000, num_samples//5),
            'access_frequency': np.random.uniform(0.1, 0.4, num_samples//5),
            'modification_age': np.random.uniform(0, 7, num_samples//5),
            'is_system': 0,
            'has_dependencies': np.random.choice([0, 1], p=[0.9, 0.1], size=num_samples//5),
            'infection_priority': 0
        },
        'backups': {
            'file_size': np.random.uniform(1000000, 10000000, num_samples//5),
            'access_frequency': np.random.uniform(0.05, 0.2, num_samples//5),
            'modification_age': np.random.uniform(1, 30, num_samples//5),
            'is_system': 0,
            'has_dependencies': np.random.choice([0, 1], p=[0.7, 0.3], size=num_samples//5),
            'infection_priority': 0
        }
    }

    for file_type, config in file_types.items():
        for i in range(len(config['file_size'])):
            features = {
                'file_size': config['file_size'][i],
                'access_frequency': config['access_frequency'][i],
                'modification_age_days': config['modification_age'][i],
                'is_system_file': config['is_system'],
                'has_dependencies': config['has_dependencies'][i],
                'entropy_score': np.random.uniform(0.1, 0.9),
                'already_infected': np.random.choice([0, 1], p=[0.95, 0.05]),
                'file_type_hash': hash(file_type) % 1000 / 1000.0,
                'path_complexity': np.random.poisson(3)
            }

            data.append(features)
            labels.append(config['infection_priority'])

    return pd.DataFrame(data), labels

def generate_infection_strategy_data(num_samples=6000):
    """Generate synthetic infection strategy data"""
    print("🦠 Generating synthetic infection strategy data...")

    data = []
    targets = []

    for _ in range(num_samples):
        # Current infection context
        target_file_size = np.random.uniform(1000, 10000000)
        target_file_type = np.random.choice(['exe', 'dll', 'doc', 'pdf', 'txt', 'other'])
        system_security = np.random.uniform(0.1, 1.0)
        av_present = np.random.choice([0, 1], p=[0.3, 0.7])
        sandbox_detected = np.random.choice([0, 1], p=[0.8, 0.2])

        # Current infection parameters
        infection_method = np.random.choice(['prepend', 'append', 'cavity', 'entry_point'])
        encryption_level = np.random.uniform(0.1, 1.0)
        polymorphism_level = np.random.uniform(0.1, 1.0)

        # Target optimization metrics
        target_detection_risk = system_security * 0.4 + (1 if av_present else 0) * 0.4 + (1 if sandbox_detected else 0) * 0.2
        target_detection_risk = min(target_detection_risk, 0.95)
        target_infection_success = 1.0 - target_detection_risk * 0.6 - (0.1 if target_file_type in ['exe', 'dll'] else 0.3)
        target_stealth = 1.0 - encryption_level * 0.2 - polymorphism_level * 0.1
        target_performance = (target_infection_success + target_stealth) / 2

        features = {
            'target_file_size': target_file_size,
            'target_file_type_encoded': hash(target_file_type) % 100 / 100.0,
            'system_security_level': system_security,
            'av_present': av_present,
            'sandbox_detected': sandbox_detected,
            'current_infection_method_encoded': hash(infection_method) % 100 / 100.0,
            'current_encryption_level': encryption_level,
            'current_polymorphism_level': polymorphism_level,
            'infection_attempts': np.random.poisson(5)
        }

        targets.append({
            'target_detection_risk': target_detection_risk,
            'target_infection_success': target_infection_success,
            'target_stealth': target_stealth,
            'target_performance': target_performance
        })

        data.append(features)

    return pd.DataFrame(data), pd.DataFrame(targets)

def generate_payload_timing_data(num_samples=5000):
    """Generate synthetic payload timing data"""
    print("⏰ Generating synthetic payload timing data...")

    data = []
    labels = []

    for _ in range(num_samples):
        # System and environmental factors
        system_uptime = np.random.uniform(0, 168)  # hours
        user_activity_level = np.random.uniform(0.1, 1.0)
        network_connectivity = np.random.choice([0, 1], p=[0.2, 0.8])
        security_monitoring = np.random.uniform(0.1, 1.0)
        time_of_day = np.random.uniform(0, 24)  # hours
        day_of_week = np.random.uniform(0, 7)  # 0=Monday, 6=Sunday

        # Infection context
        days_since_infection = np.random.uniform(0, 30)
        infection_triggers = np.random.poisson(3)
        system_load = np.random.uniform(0.1, 1.0)

        # Determine optimal timing (1 = good time to trigger, 0 = bad time)
        # Good times: low user activity, high uptime, network available, low security monitoring
        timing_score = (
            (1 - user_activity_level) * 0.3 +  # Low user activity is good
            min(system_uptime / 24, 1.0) * 0.2 +  # Some uptime is good
            network_connectivity * 0.2 +  # Network available is good
            (1 - security_monitoring) * 0.2 +  # Low security monitoring is good
            (1 if 2 <= time_of_day <= 6 else 0) * 0.1  # Night time is good
        )

        optimal_timing = 1 if timing_score > 0.6 else 0

        features = {
            'system_uptime_hours': system_uptime,
            'user_activity_level': user_activity_level,
            'network_connectivity': network_connectivity,
            'security_monitoring_level': security_monitoring,
            'time_of_day': time_of_day,
            'day_of_week': day_of_week,
            'days_since_infection': days_since_infection,
            'infection_triggers_count': infection_triggers,
            'current_system_load': system_load,
            'environmental_entropy': np.random.uniform(0.1, 0.9)
        }

        data.append(features)
        labels.append(optimal_timing)

    return pd.DataFrame(data), labels

def train_file_targeting_model():
    """Train the file targeting model with self-learning"""
    print("🎯 Training File Targeting model with self-learning...")

    # Initialize self-learning model
    file_targeting = get_self_learning_model("virus_file_targeting", "classifier", 0.01)

    # Generate training data
    targeting_data, targeting_labels = generate_file_targeting_data()

    # Prepare features
    X = targeting_data.values
    y = np.array(targeting_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    file_targeting.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = file_targeting.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for targeting adaptation
    print("🔄 Starting online learning for file targeting...")
    for i in range(min(40, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        targeting_type = "high_priority_target" if sample_y == 1 else "low_priority_target"
        feedback = {
            'targeting_type': targeting_type,
            'infection_success': 'likely' if sample_y == 1 else 'unlikely',
            'learning_stage': 'targeting_optimization'
        }

        file_targeting.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 12 == 0:
            print(f"   Learned from {i+1} targeting samples...")

    # Final evaluation
    final_accuracy = file_targeting.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final file targeting accuracy: {final_accuracy:.4f}")

    return file_targeting, file_targeting.scaler

def train_infection_strategy_model():
    """Train the infection strategy model with self-learning"""
    print("🦠 Training Infection Strategy model with self-learning...")

    # Initialize self-learning model for multi-output regression
    infection_strategy = get_self_learning_model("virus_infection_strategy", "regressor", 0.01)

    # Generate training data
    strategy_data, strategy_targets = generate_infection_strategy_data()

    # Prepare features and targets
    X = strategy_data.values
    y = strategy_targets.values  # Multi-output: detection_risk, infection_success, stealth, performance

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    infection_strategy.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = infection_strategy.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    print(".4f")

    # Online learning for strategy optimization
    print("🔄 Starting online learning for infection strategy...")
    for i in range(min(30, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        feedback = {
            'strategy_type': 'adaptive_infection',
            'environment_type': 'high_security' if sample_X[2] > 0.7 else 'normal',
            'learning_stage': 'strategy_optimization'
        }

        infection_strategy.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} strategy samples...")

    # Final evaluation
    final_mse = mean_squared_error([y_test[0]], infection_strategy.predict(np.array([X_test[0]])))
    print(f"   Final infection strategy MSE: {final_mse:.4f}")

    return infection_strategy, infection_strategy.scaler

def train_payload_timing_model():
    """Train the payload timing model with self-learning"""
    print("⏰ Training Payload Timing model with self-learning...")

    # Initialize self-learning model
    payload_timing = get_self_learning_model("virus_payload_timing", "classifier", 0.01)

    # Generate training data
    timing_data, timing_labels = generate_payload_timing_data()

    # Prepare features
    X = timing_data.values
    y = np.array(timing_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    payload_timing.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = payload_timing.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for timing adaptation
    print("🔄 Starting online learning for payload timing...")
    for i in range(min(35, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        timing_type = "optimal_timing" if sample_y == 1 else "poor_timing"
        feedback = {
            'timing_type': timing_type,
            'activation_success': 'high' if sample_y == 1 else 'low',
            'learning_stage': 'timing_optimization'
        }

        payload_timing.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} timing samples...")

    # Final evaluation
    final_accuracy = payload_timing.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final payload timing accuracy: {final_accuracy:.4f}")

    return payload_timing, payload_timing.scaler

class SelfLearningVirusTrainer:
    """Self-learning virus AI model trainer"""

    def __init__(self):
        self.models = {}

    def train_all_models(self):
        """Train all virus AI models with self-learning"""
        print("🦠 Training RaptorCrypt Virus AI Models with Self-Learning")
        print("=" * 63)

        # Train file targeting model
        targeting_model, targeting_scaler = train_file_targeting_model()
        self.models['file_targeting'] = {
            'model': targeting_model,
            'scaler': targeting_scaler
        }

        # Train infection strategy model
        strategy_model, strategy_scaler = train_infection_strategy_model()
        self.models['infection_strategy'] = {
            'model': strategy_model,
            'scaler': strategy_scaler
        }

        # Train payload timing model
        timing_model, timing_scaler = train_payload_timing_model()
        self.models['payload_timing'] = {
            'model': timing_model,
            'scaler': timing_scaler
        }

        # Save models
        self.save_models()

        print("✅ All virus models trained with self-learning capabilities!")

    def save_models(self):
        """Save all trained models"""
        script_dir = Path(__file__).parent
        output_dir = script_dir / "../../models/virus"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save file targeting model
        targeting_path = output_dir / "file_targeting.pkl"
        with open(targeting_path, 'wb') as f:
            pickle.dump({
                'model': self.models['file_targeting']['model'],
                'scaler': self.models['file_targeting']['scaler'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_targeting_path = output_dir / "file_targeting.onnx"
        n_features = self.models['file_targeting']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['file_targeting']['model'].batch_model, initial_types=initial_type)
        with open(onnx_targeting_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        # Save infection strategy model
        strategy_path = output_dir / "infection_strategy.pkl"
        with open(strategy_path, 'wb') as f:
            pickle.dump({
                'model': self.models['infection_strategy']['model'],
                'scaler': self.models['infection_strategy']['scaler'],
                'self_learning': True
            }, f)

        # Save payload timing model
        timing_path = output_dir / "payload_timing.pkl"
        with open(timing_path, 'wb') as f:
            pickle.dump({
                'model': self.models['payload_timing']['model'],
                'scaler': self.models['payload_timing']['scaler'],
                'self_learning': True
            }, f)

        print("💾 Virus models saved successfully!")

def save_models():
    """Train and save all virus AI models with self-learning"""
    trainer = SelfLearningVirusTrainer()
    trainer.train_all_models()

if __name__ == "__main__":
    save_models()