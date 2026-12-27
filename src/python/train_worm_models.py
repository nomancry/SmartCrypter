#!/usr/bin/env python3
"""
RaptorCrypt Worm AI Model Training Script with Self-Learning
Trains AI models for target selection, propagation optimization, and behavior analysis with autonomous learning

Models trained:
1. Target Selection model - Intelligent host targeting for worm propagation
2. Propagation Optimizer model - Optimizes worm spreading strategies
3. Behavior Analysis model - Analyzes and adapts worm behavior patterns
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

def generate_target_selection_data(num_samples=8000):
    """Generate synthetic target selection data"""
    print("🎯 Generating synthetic target selection data...")

    data = []
    labels = []

    # Network environment types
    network_types = {
        'corporate_network': {
            'vulnerability_density': np.random.uniform(0.3, 0.8, num_samples//4),
            'security_level': np.random.uniform(0.4, 0.9, num_samples//4),
            'host_count': np.random.uniform(100, 10000, num_samples//4),
            'network_segment_type': 'internal',
            'target_priority': 1
        },
        'home_network': {
            'vulnerability_density': np.random.uniform(0.1, 0.5, num_samples//4),
            'security_level': np.random.uniform(0.1, 0.4, num_samples//4),
            'host_count': np.random.uniform(1, 20, num_samples//4),
            'network_segment_type': 'home',
            'target_priority': 0
        },
        'public_network': {
            'vulnerability_density': np.random.uniform(0.5, 0.9, num_samples//4),
            'security_level': np.random.uniform(0.1, 0.3, num_samples//4),
            'host_count': np.random.uniform(10, 1000, num_samples//4),
            'network_segment_type': 'public',
            'target_priority': 1
        },
        'secure_enterprise': {
            'vulnerability_density': np.random.uniform(0.05, 0.3, num_samples//4),
            'security_level': np.random.uniform(0.7, 1.0, num_samples//4),
            'host_count': np.random.uniform(500, 50000, num_samples//4),
            'network_segment_type': 'enterprise',
            'target_priority': 0
        }
    }

    for network_type, config in network_types.items():
        for i in range(len(config['vulnerability_density'])):
            features = {
                'vulnerability_density': config['vulnerability_density'][i],
                'security_level': config['security_level'][i],
                'host_count': config['host_count'][i],
                'network_segment_encoded': hash(config['network_segment_type']) % 100 / 100.0,
                'response_time_ms': np.random.uniform(1, 5000),
                'open_ports_count': np.random.poisson(15),
                'os_diversity': np.random.uniform(0.1, 1.0),
                'bandwidth_capacity': np.random.uniform(1, 1000),  # Mbps
                'detection_probability': np.random.uniform(0.01, 0.95),
                'geographic_distance': np.random.uniform(0, 10000)  # km
            }

            data.append(features)
            labels.append(config['target_priority'])

    return pd.DataFrame(data), labels

def generate_propagation_optimization_data(num_samples=7000):
    """Generate synthetic propagation optimization data"""
    print("🚀 Generating synthetic propagation optimization data...")

    data = []
    targets = []

    for _ in range(num_samples):
        # Current propagation context
        current_infections = np.random.uniform(1, 10000)
        network_size = np.random.uniform(10, 100000)
        bandwidth_available = np.random.uniform(1, 10000)  # Mbps
        detection_risk = np.random.uniform(0.01, 0.99)
        time_since_start = np.random.uniform(0, 168)  # hours

        # Propagation parameters
        scan_rate = np.random.uniform(1, 1000)  # hosts per minute
        infection_attempts = np.random.uniform(1, 100)
        payload_size = np.random.uniform(1000, 10000000)  # bytes
        stealth_level = np.random.uniform(0.1, 1.0)

        # Target optimization metrics
        target_spread_rate = min(scan_rate * (1 - detection_risk) * (bandwidth_available / 1000), 1000)
        target_resource_efficiency = 1.0 / (payload_size / 1000000) * stealth_level
        target_detection_avoidance = 1.0 - detection_risk * 0.8 - (scan_rate / 1000) * 0.2
        target_overall_performance = (target_spread_rate + target_resource_efficiency + target_detection_avoidance) / 3

        features = {
            'current_infections': current_infections,
            'network_size': network_size,
            'bandwidth_available_mbps': bandwidth_available,
            'detection_risk': detection_risk,
            'time_since_start_hours': time_since_start,
            'scan_rate_hosts_per_min': scan_rate,
            'infection_attempts': infection_attempts,
            'payload_size_bytes': payload_size,
            'stealth_level': stealth_level,
            'network_topology_complexity': np.random.uniform(0.1, 1.0)
        }

        targets.append({
            'target_spread_rate': target_spread_rate,
            'target_resource_efficiency': target_resource_efficiency,
            'target_detection_avoidance': target_detection_avoidance,
            'target_overall_performance': target_overall_performance
        })

        data.append(features)

    return pd.DataFrame(data), pd.DataFrame(targets)

def generate_behavior_analysis_data(num_samples=6000):
    """Generate synthetic behavior analysis data"""
    print("🧠 Generating synthetic behavior analysis data...")

    data = []
    labels = []

    for _ in range(num_samples):
        # Environmental factors
        detection_probability = np.random.uniform(0.01, 0.99)
        network_stability = np.random.uniform(0.1, 1.0)
        resource_availability = np.random.uniform(0.1, 1.0)
        time_pressure = np.random.uniform(0.1, 1.0)  # urgency to spread

        # Internal state
        infection_success_rate = np.random.uniform(0.0, 1.0)
        current_energy_level = np.random.uniform(0.1, 1.0)  # computational resources
        mutation_history = np.random.poisson(5)
        adaptation_attempts = np.random.poisson(10)

        # Behavioral context
        peer_infection_rate = np.random.uniform(0.0, 1.0)
        environmental_threats = np.random.poisson(3)
        opportunity_score = np.random.uniform(0.1, 1.0)

        # Determine optimal behavior (multi-class: 0=aggressive, 1=stealthy, 2=conservative, 3=evasive, 4=dormant)
        threat_score = detection_probability * 0.4 + environmental_threats * 0.1
        opportunity_score = infection_success_rate * 0.3 + peer_infection_rate * 0.2 + opportunity_score * 0.3
        resource_score = current_energy_level * 0.4 + resource_availability * 0.3 + network_stability * 0.3

        if threat_score > 0.7:
            optimal_behavior = 3  # evasive
        elif threat_score > 0.5:
            optimal_behavior = 1  # stealthy
        elif opportunity_score > 0.8 and resource_score > 0.7:
            optimal_behavior = 0  # aggressive
        elif resource_score < 0.4:
            optimal_behavior = 4  # dormant
        else:
            optimal_behavior = 2  # conservative

        features = {
            'detection_probability': detection_probability,
            'network_stability': network_stability,
            'resource_availability': resource_availability,
            'time_pressure': time_pressure,
            'infection_success_rate': infection_success_rate,
            'current_energy_level': current_energy_level,
            'mutation_history_count': mutation_history,
            'adaptation_attempts': adaptation_attempts,
            'peer_infection_rate': peer_infection_rate,
            'environmental_threats': environmental_threats,
            'opportunity_score': opportunity_score
        }

        data.append(features)
        labels.append(optimal_behavior)

    return pd.DataFrame(data), labels

def train_target_selection_model():
    """Train the target selection model with self-learning"""
    print("🎯 Training Target Selection model with self-learning...")

    # Initialize self-learning model
    target_selection = get_self_learning_model("worm_target_selection", "classifier", 0.01)

    # Generate training data
    selection_data, selection_labels = generate_target_selection_data()

    # Prepare features
    X = selection_data.values
    y = np.array(selection_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    target_selection.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = target_selection.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for target selection adaptation
    print("🔄 Starting online learning for target selection...")
    for i in range(min(45, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        network_type = "high_value_network" if sample_y == 1 else "low_value_network"
        feedback = {
            'network_type': network_type,
            'infection_potential': 'high' if sample_y == 1 else 'low',
            'learning_stage': 'target_selection_optimization'
        }

        target_selection.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 12 == 0:
            print(f"   Learned from {i+1} target selection samples...")

    # Final evaluation
    final_accuracy = target_selection.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final target selection accuracy: {final_accuracy:.4f}")

    return target_selection, target_selection.scaler

def train_propagation_optimizer_model():
    """Train the propagation optimizer model with self-learning"""
    print("🚀 Training Propagation Optimizer model with self-learning...")

    # Initialize self-learning model for multi-output regression
    propagation_optimizer = get_self_learning_model("worm_propagation_optimizer", "regressor", 0.01)

    # Generate training data
    optimizer_data, optimizer_targets = generate_propagation_optimization_data()

    # Prepare features and targets
    X = optimizer_data.values
    y = optimizer_targets.values  # Multi-output: spread_rate, efficiency, avoidance, performance

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    propagation_optimizer.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = propagation_optimizer.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    print(".4f")

    # Online learning for propagation optimization
    print("🔄 Starting online learning for propagation optimization...")
    for i in range(min(35, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        feedback = {
            'propagation_type': 'adaptive_spreading',
            'network_conditions': 'high_bandwidth' if sample_X[2] > 500 else 'constrained',
            'learning_stage': 'propagation_optimization'
        }

        propagation_optimizer.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} propagation samples...")

    # Final evaluation
    final_mse = mean_squared_error([y_test[0]], propagation_optimizer.predict(np.array([X_test[0]])))
    print(f"   Final propagation optimizer MSE: {final_mse:.4f}")

    return propagation_optimizer, propagation_optimizer.scaler

def train_behavior_analysis_model():
    """Train the behavior analysis model with self-learning"""
    print("🧠 Training Behavior Analysis model with self-learning...")

    # Initialize self-learning model
    behavior_analysis = get_self_learning_model("worm_behavior_analysis", "classifier", 0.01)

    # Generate training data
    analysis_data, analysis_labels = generate_behavior_analysis_data()

    # Prepare features
    X = analysis_data.values
    y = np.array(analysis_labels)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Fit the self-learning model
    behavior_analysis.fit(X_train, y_train)

    # Evaluate initial performance
    y_pred = behavior_analysis.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(".2f")

    # Online learning for behavior adaptation
    print("🔄 Starting online learning for behavior analysis...")
    for i in range(min(40, len(X_test))):
        sample_X = X_test[i]
        sample_y = y_test[i]

        behavior_types = ["aggressive", "stealthy", "conservative", "evasive", "dormant"]
        behavior_type = behavior_types[sample_y]
        feedback = {
            'behavior_type': behavior_type,
            'adaptation_success': 'effective' if np.random.rand() > 0.3 else 'needs_adjustment',
            'learning_stage': 'behavior_analysis_optimization'
        }

        behavior_analysis.learn_from_experience(sample_X, sample_y, feedback)

        if (i + 1) % 10 == 0:
            print(f"   Learned from {i+1} behavior analysis samples...")

    # Final evaluation
    final_accuracy = behavior_analysis.evaluate_performance(X_test[0], y_test[0])
    print(f"   Final behavior analysis accuracy: {final_accuracy:.4f}")

    return behavior_analysis, behavior_analysis.scaler

class SelfLearningWormTrainer:
    """Self-learning worm AI model trainer"""

    def __init__(self):
        self.models = {}

    def train_all_models(self):
        """Train all worm AI models with self-learning"""
        print("🪱 Training RaptorCrypt Worm AI Models with Self-Learning")
        print("=" * 63)

        # Train target selection model
        selection_model, selection_scaler = train_target_selection_model()
        self.models['target_selection'] = {
            'model': selection_model,
            'scaler': selection_scaler
        }

        # Train propagation optimizer model
        optimizer_model, optimizer_scaler = train_propagation_optimizer_model()
        self.models['propagation_optimizer'] = {
            'model': optimizer_model,
            'scaler': optimizer_scaler
        }

        # Train behavior analysis model
        analysis_model, analysis_scaler = train_behavior_analysis_model()
        self.models['behavior_analysis'] = {
            'model': analysis_model,
            'scaler': analysis_scaler
        }

        # Save models
        self.save_models()

        print("✅ All worm models trained with self-learning capabilities!")

    def save_models(self):
        """Save all trained models"""
        script_dir = Path(__file__).parent
        output_dir = script_dir / "../../models/worm"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save target selection model
        selection_path = output_dir / "target_selection.pkl"
        with open(selection_path, 'wb') as f:
            pickle.dump({
                'model': self.models['target_selection']['model'],
                'scaler': self.models['target_selection']['scaler'],
                'self_learning': True
            }, f)

        # Convert to ONNX
        onnx_selection_path = output_dir / "target_selection.onnx"
        n_features = self.models['target_selection']['scaler'].mean_.shape[0]
        initial_type = [('float_input', FloatTensorType([None, n_features]))]
        onnx_model = convert_sklearn(self.models['target_selection']['model'].batch_model, initial_types=initial_type)
        with open(onnx_selection_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        # Save propagation optimizer model
        optimizer_path = output_dir / "propagation_optimizer.pkl"
        with open(optimizer_path, 'wb') as f:
            pickle.dump({
                'model': self.models['propagation_optimizer']['model'],
                'scaler': self.models['propagation_optimizer']['scaler'],
                'self_learning': True
            }, f)

        # Save behavior analysis model
        analysis_path = output_dir / "behavior_analysis.pkl"
        with open(analysis_path, 'wb') as f:
            pickle.dump({
                'model': self.models['behavior_analysis']['model'],
                'scaler': self.models['behavior_analysis']['scaler'],
                'self_learning': True
            }, f)

        print("💾 Worm models saved successfully!")

def save_models():
    """Train and save all worm AI models with self-learning"""
    trainer = SelfLearningWormTrainer()
    trainer.train_all_models()

if __name__ == "__main__":
    save_models()