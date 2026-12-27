#!/usr/bin/env python3
"""
RaptorCrypt Cryptojacking AI Model Trainer with RL-Enhanced Self-Learning
Trains AI models for mining optimization and pool analysis with autonomous learning and reinforcement learning capabilities
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, accuracy_score
import onnxruntime as ort
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
import pickle
import os
from pathlib import Path
import time
from self_learning_framework import get_self_learning_model, start_self_learning, save_all_self_learning_models, create_rl_enhanced_model

class RLEnhancedCryptojackingAIModelTrainer:
    def __init__(self):
        print("🔧 Initializing RLEnhancedCryptojackingAIModelTrainer...")
        self.models_dir = Path(__file__).parent.parent.parent / "models" / "cryptojacking"
        self.models_dir.mkdir(exist_ok=True)

        # Initialize RL-enhanced self-learning models
        print("🤖 Creating RL-enhanced self-learning models...")
        self.mining_optimizer = create_rl_enhanced_model("cryptojacking_mining_optimizer", "regressor")
        print("✅ RL-enhanced mining optimizer created")
        self.pool_analyzer_score = create_rl_enhanced_model("cryptojacking_pool_score", "regressor")
        print("✅ RL-enhanced pool analyzer score created")
        self.pool_analyzer_switch = create_rl_enhanced_model("cryptojacking_pool_switch", "classifier")
        print("✅ RL-enhanced pool analyzer switch created")

        # Learning parameters
        self.learning_active = True
        self.performance_threshold = 0.8
        print("🎯 RLEnhancedCryptojackingAIModelTrainer initialized")

    def generate_synthetic_mining_data(self, n_samples=10000):
        """Generate synthetic data for mining optimization"""
        print("🔧 Generating synthetic mining optimization data...")

        np.random.seed(42)

        # System parameters
        cpu_usage = np.random.uniform(10, 95, n_samples)
        memory_usage = np.random.uniform(20, 90, n_samples)
        temperature = np.random.uniform(30, 85, n_samples)
        power_consumption = np.random.uniform(50, 300, n_samples)
        network_latency = np.random.uniform(10, 500, n_samples)

        # Optimal mining parameters (targets)
        cpu_priority = np.clip(cpu_usage / 100 * 0.8 + np.random.normal(0, 0.1), 0, 1)
        memory_limit = np.clip(memory_usage / 100 * 0.7 + np.random.normal(0, 0.1), 0, 1)
        thermal_threshold = np.clip((90 - temperature) / 60 + np.random.normal(0, 0.1), 0, 1)
        stealth_level = np.random.uniform(0.5, 1.0, n_samples)

        X = np.column_stack([cpu_usage, memory_usage, temperature, power_consumption, network_latency])
        y = np.column_stack([cpu_priority, memory_limit, thermal_threshold, stealth_level])

        return X, y

    def generate_pool_analysis_data(self, n_samples=5000):
        """Generate synthetic data for pool profitability analysis"""
        print("🔧 Generating synthetic pool analysis data...")

        np.random.seed(123)

        # Pool parameters
        hashrate = np.random.uniform(100, 10000, n_samples)  # MH/s
        latency = np.random.uniform(20, 1000, n_samples)     # ms
        fee = np.random.uniform(0.5, 3.0, n_samples)         # %
        uptime = np.random.uniform(95, 99.9, n_samples)      # %
        payout_frequency = np.random.uniform(1, 24, n_samples)  # hours

        # Profitability score (0-1)
        profitability = (
            (100 - fee) / 100 *           # Lower fee is better
            uptime / 100 *                # Higher uptime is better
            (1000 / latency) *            # Lower latency is better
            (24 / payout_frequency)       # More frequent payouts are better
        )
        profitability = np.clip(profitability / np.max(profitability), 0, 1)

        # Should switch pool (binary classification)
        should_switch = (profitability < 0.3).astype(int)

        X = np.column_stack([hashrate, latency, fee, uptime, payout_frequency])
        y_score = profitability
        y_switch = should_switch

        return X, y_score, y_switch

    def train_mining_optimizer(self):
        """Train the mining optimization AI model with self-learning"""
        print("🧠 Training mining optimization AI model with self-learning...")

        X, y = self.generate_synthetic_mining_data()

        # Initial batch training
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Fit the self-learning model (this will initialize and train both online and batch models)
        self.mining_optimizer.fit(X_train, y_train)

        # Evaluate initial performance using batch model
        X_test_scaled = self.mining_optimizer.scaler.transform(X_test)
        y_pred = self.mining_optimizer.batch_model.predict(X_test_scaled)
        mse = mean_squared_error(y_test, y_pred)
        accuracy = self.mining_optimizer.evaluate_performance(X_test[0], y_test[0])
        print(f"   Initial mining optimizer MSE: {mse:.4f}, Accuracy: {accuracy:.4f}")

        # Simulate online learning with RL feedback
        print("🔄 Starting RL-enhanced online learning simulation...")
        for i in range(min(100, len(X_test))):  # Learn from 100 samples
            sample_X = X_test[i]
            sample_y = y_test[i]

            # Calculate reward based on prediction accuracy
            current_pred = self.mining_optimizer.rl_enhanced_predict(sample_X.reshape(1, -1))
            prediction_error = np.mean(np.abs(current_pred.flatten() - sample_y.flatten()))
            reward = 1.0 - min(prediction_error, 1.0)  # Reward between 0 and 1

            # RL-enhanced learning with reward feedback
            self.mining_optimizer.rl_enhanced_partial_fit(
                sample_X.reshape(1, -1),
                sample_y.reshape(1, -1),
                reward
            )

            if (i + 1) % 20 == 0:
                print(f"   RL-enhanced learning from {i+1} samples (avg reward: {reward:.3f})...")

        # Final evaluation
        final_accuracy = self.mining_optimizer.evaluate_performance(X_test[0], y_test[0])
        print(f"   Final mining optimizer accuracy: {final_accuracy:.4f}")

        # Convert to ONNX for deployment
        initial_type = [('float_input', FloatTensorType([None, 5]))]
        onnx_model = convert_sklearn(self.mining_optimizer.batch_model, initial_types=initial_type)

        # Save ONNX model
        model_path = self.models_dir / "ai_mining_optimizer.onnx"
        with open(model_path, "wb") as f:
            f.write(onnx_model.SerializeToString())

        print(f"✅ Self-learning mining optimizer model saved to {model_path}")

        # Test ONNX model
        self.test_onnx_model(model_path, X_test[:5])

        return self.mining_optimizer

    def train_pool_analyzer(self):
        """Train the pool profitability analyzer AI model with self-learning"""
        print("🧠 Training pool profitability analyzer with self-learning...")

        X, y_score, y_switch = self.generate_pool_analysis_data()

        # Initialize self-learning models
        if self.pool_analyzer_score.online_model is None:
            self.pool_analyzer_score.initialize_models(X.shape[1])
        if self.pool_analyzer_switch.online_model is None:
            self.pool_analyzer_switch.initialize_models(X.shape[1])

        # Train profitability score predictor with self-learning
        X_train, X_test, y_train, y_test = train_test_split(X, y_score, test_size=0.2, random_state=42)

        self.pool_analyzer_score.scaler.fit(X_train)
        X_train_scaled = self.pool_analyzer_score.scaler.transform(X_train)
        self.pool_analyzer_score.batch_model.fit(X_train_scaled, y_train)

        # Evaluate initial performance
        X_test_scaled = self.pool_analyzer_score.scaler.transform(X_test)
        y_pred = self.pool_analyzer_score.batch_model.predict(X_test_scaled)
        mse = mean_squared_error(y_test, y_pred)
        print(f"   Initial pool profitability predictor MSE: {mse:.4f}")

        # RL-enhanced online learning for score predictor
        print("🔄 RL-enhanced online learning for profitability predictor...")
        for i in range(min(50, len(X_test))):
            sample_X = X_test[i]
            sample_y = y_test[i]

            # Calculate reward based on prediction accuracy
            current_pred = self.pool_analyzer_score.rl_enhanced_predict(sample_X.reshape(1, -1))
            prediction_error = np.mean(np.abs(current_pred.flatten() - sample_y.flatten()))
            reward = 1.0 - min(prediction_error, 1.0)  # Reward between 0 and 1

            # RL-enhanced learning with reward feedback
            self.pool_analyzer_score.rl_enhanced_partial_fit(
                sample_X.reshape(1, -1),
                sample_y.reshape(1, -1),
                reward
            )

            if (i + 1) % 10 == 0:
                print(f"   Score predictor RL learning: {i+1} samples (reward: {reward:.3f})")

        # Train pool switching classifier with self-learning
        X_train, X_test, y_train, y_test = train_test_split(X, y_switch, test_size=0.2, random_state=42)

        self.pool_analyzer_switch.scaler.fit(X_train)
        X_train_scaled = self.pool_analyzer_switch.scaler.transform(X_train)
        self.pool_analyzer_switch.batch_model.fit(X_train_scaled, y_train)

        # Evaluate initial performance
        X_test_scaled = self.pool_analyzer_switch.scaler.transform(X_test)
        y_pred = self.pool_analyzer_switch.batch_model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"   Initial pool switch classifier accuracy: {accuracy:.4f}")

        # RL-enhanced online learning for switch classifier
        print("🔄 RL-enhanced online learning for switch classifier...")
        for i in range(min(50, len(X_test))):
            sample_X = X_test[i]
            sample_y = y_test[i]

            # Calculate reward based on classification accuracy
            current_pred = self.pool_analyzer_switch.rl_enhanced_predict(sample_X.reshape(1, -1))
            correct = (current_pred[0] == sample_y)
            reward = 1.0 if correct else -0.5  # Positive for correct, negative for wrong

            # RL-enhanced learning with reward feedback
            self.pool_analyzer_switch.rl_enhanced_partial_fit(
                sample_X.reshape(1, -1),
                np.array([sample_y]),
                reward
            )

            if (i + 1) % 10 == 0:
                print(f"   Switch classifier RL learning: {i+1} samples (reward: {reward:.1f})")

        # Create combined ONNX model for pool analysis
        initial_type = [('float_input', FloatTensorType([None, 5]))]
        onnx_score_model = convert_sklearn(self.pool_analyzer_score.batch_model, initial_types=initial_type)

        # Save ONNX model for pool analyzer
        pool_model_path = self.models_dir / "ai_pool_analyzer.onnx"
        with open(pool_model_path, "wb") as f:
            f.write(onnx_score_model.SerializeToString())

        print(f"✅ Self-learning pool analyzer ONNX model saved to {pool_model_path}")

        return self.pool_analyzer_score, self.pool_analyzer_switch

    def test_onnx_model(self, model_path, test_data):
        """Test ONNX model inference"""
        print("🧪 Testing ONNX model inference...")

        session = ort.InferenceSession(str(model_path))
        input_name = session.get_inputs()[0].name

        for i, sample in enumerate(test_data):
            sample = sample.reshape(1, -1).astype(np.float32)
            result = session.run(None, {input_name: sample})
            print(f"  Sample {i}: Input {sample.flatten()[:3]} -> Output {result[0].flatten()[:2]}")

    def train_all_models(self):
        """Train all cryptojacking AI models with self-learning"""
        print("🚀 Training all cryptojacking AI models with self-learning...")

        # Train mining optimizer
        mining_model = self.train_mining_optimizer()

        # Train pool analyzer
        pool_score_model, pool_switch_model = self.train_pool_analyzer()

        # Start continuous learning
        start_self_learning()

        print("✅ All cryptojacking AI models trained with self-learning capabilities!")
        print("🔄 Continuous learning is now active for ongoing adaptation")

        return mining_model, pool_score_model, pool_switch_model

def main():
    trainer = RLEnhancedCryptojackingAIModelTrainer()
    trainer.train_all_models()

    # Save all RL-enhanced self-learning models
    save_all_self_learning_models()
    print("💾 All RL-enhanced self-learning models saved")

if __name__ == "__main__":
    main()