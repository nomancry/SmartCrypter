#!/usr/bin/env python3
"""
RaptorCrypt Self-Learning AI Framework
Implements autonomous learning capabilities for all malware AI models

Features:
- Online learning with incremental updates
- Reinforcement learning from success/failure feedback
- Continuous adaptation to changing environments
- Model evolution and optimization
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import SGDClassifier, SGDRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, mean_squared_error
import pickle
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
import threading
import time
from typing import Dict, List, Any, Optional, Union, Tuple
import onnxruntime as ort
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

# PyTorch imports for federated learning
try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("⚠️  PyTorch not available, federated learning will be limited")

class SelfLearningModel(BaseEstimator):
    """
    Base class for self-learning AI models with online learning capabilities
    """

    def __init__(self, model_type: str = "classifier", learning_rate: float = 0.01,
                 adaptation_threshold: float = 0.1, memory_size: int = 10000):
        self.model_type = model_type
        self.learning_rate = learning_rate
        self.adaptation_threshold = adaptation_threshold
        self.memory_size = memory_size

        # Learning components
        self.online_model = None
        self.batch_model = None
        self.scaler = StandardScaler()

        # Experience memory
        self.experience_buffer = []
        self.feedback_history = []

        # Performance tracking
        self.performance_history = []
        self.last_update = datetime.now()
        self.learning_active = True

        # Model metadata
        self.version = 1
        self.training_samples = 0
        self.accuracy_trend = []
        self.all_classes = None  # Store all possible classes
        self.online_initialized = False  # Track if online model has been initialized

    def initialize_models(self, input_dim: int, output_dim: int = 1):
        """Initialize online and batch models"""
        if self.model_type == "classifier":
            self.online_model = SGDClassifier(
                loss='log_loss',
                learning_rate='constant',
                eta0=self.learning_rate,
                random_state=42
            )
            self.batch_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
        else:  # regressor
            if output_dim == 1:
                # Single output regression
                self.online_model = SGDRegressor(
                    loss='squared_error',
                    learning_rate='constant',
                    eta0=self.learning_rate,
                    random_state=42
                )
                self.batch_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
            else:
                # Multi-output regression - create separate models for each output
                self.online_model = [SGDRegressor(
                    loss='squared_error',
                    learning_rate='constant',
                    eta0=self.learning_rate,
                    random_state=42 + i
                ) for i in range(output_dim)]
                self.batch_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
                self.output_dim = output_dim

    def fit(self, X: np.ndarray, y: np.ndarray):
        """Fit the self-learning model"""
        # Handle NaN values in input data
        if np.any(np.isnan(X)):
            X = np.nan_to_num(X, nan=0.0)

        # Determine output dimension for multi-output regression
        if self.model_type == "regressor" and y.ndim > 1:
            output_dim = y.shape[1]
        else:
            output_dim = 1

        # Initialize models
        input_dim = X.shape[1]
        self.initialize_models(input_dim, output_dim)

        # Initial training
        X_scaled = self.scaler.fit_transform(X)

        if self.model_type == "classifier":
            self.online_model.partial_fit(X_scaled, y, classes=np.unique(y))
            self.online_initialized = True
            self.batch_model.fit(X_scaled, y)
        else:  # regressor
            if isinstance(self.online_model, list):
                # Multi-output regression
                for i, regressor in enumerate(self.online_model):
                    regressor.fit(X_scaled, y[:, i])
                self.batch_model.fit(X_scaled, y)
            else:
                # Single output regression
                self.online_model.fit(X_scaled, y)
                self.batch_model.fit(X_scaled, y)

        self.last_update = datetime.now()
        # Store all classes for future reference
        if self.model_type == "classifier":
            self.all_classes = np.unique(y)
        return self

    def learn_from_experience(self, X: np.ndarray, y: Union[np.ndarray, List],
                            feedback: Optional[Dict[str, Any]] = None):
        """
        Online learning from new experience
        """
        if not self.learning_active:
            return

        # Store experience
        experience = {
            'X': X.copy() if hasattr(X, 'copy') else np.array(X),
            'y': y.copy() if hasattr(y, 'copy') else np.array(y),
            'timestamp': datetime.now(),
            'feedback': feedback or {}
        }

        self.experience_buffer.append(experience)

        # Maintain memory size
        if len(self.experience_buffer) > self.memory_size:
            self.experience_buffer.pop(0)

        # Online learning update
        if self.online_model is not None:
            try:
                X_scaled = self.scaler.transform(X.reshape(1, -1))  # Use existing scaler
                # Handle NaN values
                if np.any(np.isnan(X_scaled)):
                    X_scaled = np.nan_to_num(X_scaled, nan=0.0)
                if self.model_type == "classifier":
                    y_target = np.array([y]).flatten()  # Ensure y is 1D
                    # Use all possible classes from initial training
                    if not self.online_initialized and self.all_classes is not None:
                        self.online_model.partial_fit(X_scaled, y_target, classes=self.all_classes)
                        self.online_initialized = True
                    else:
                        self.online_model.partial_fit(X_scaled, y_target)
                else:  # regressor
                    if isinstance(self.online_model, list):
                        # Multi-output regression
                        y_target = np.array(y).flatten()  # Ensure y is 1D array
                        for i, regressor in enumerate(self.online_model):
                            regressor.partial_fit(X_scaled, [y_target[i]])
                    else:
                        # Single output regression
                        y_target = np.array([y]).flatten()  # Ensure y is 1D
                        self.online_model.partial_fit(X_scaled, y_target)
            except:
                # Initialize scaler and model if not done
                self.scaler.fit(X.reshape(1, -1))
                X_scaled = self.scaler.transform(X.reshape(1, -1))
                # Handle NaN values
                if np.any(np.isnan(X_scaled)):
                    X_scaled = np.nan_to_num(X_scaled, nan=0.0)
                if self.model_type == "classifier":
                    y_target = np.array([y]).flatten()  # Ensure y is 1D
                    if self.all_classes is not None:
                        self.online_model.partial_fit(X_scaled, y_target, classes=self.all_classes)
                    else:
                        # Fallback: assume binary classification
                        self.online_model.partial_fit(X_scaled, y_target, classes=np.array([0, 1]))
                    self.online_initialized = True
                else:  # regressor
                    if isinstance(self.online_model, list):
                        # Multi-output regression
                        y_target = np.array(y).flatten()  # Ensure y is 1D array
                        for i, regressor in enumerate(self.online_model):
                            regressor.partial_fit(X_scaled, [y_target[i]])
                    else:
                        # Single output regression
                        y_target = np.array([y]).flatten()  # Ensure y is 1D
                        self.online_model.partial_fit(X_scaled, y_target)

        self.training_samples += 1

        # Check if batch retraining is needed
        if self.should_retrain():
            self.retrain_batch_model()

    def get_all_labels(self) -> np.ndarray:
        """Get all unique labels from experience buffer"""
        if not self.experience_buffer:
            return np.array([0, 1])  # Default binary classes

        all_labels = []
        for exp in self.experience_buffer:
            if isinstance(exp['y'], (list, np.ndarray)):
                all_labels.extend(exp['y'])
            else:
                all_labels.append(exp['y'])

        return np.unique(all_labels)

    def should_retrain(self) -> bool:
        """Determine if batch model should be retrained"""
        if len(self.experience_buffer) < 100:  # Minimum samples
            return False

        # Check time since last update
        time_since_update = datetime.now() - self.last_update
        if time_since_update > timedelta(hours=1):  # Retrain every hour
            return True

        # Check performance degradation
        if len(self.performance_history) > 5:
            recent_performance = np.mean(self.performance_history[-5:])
            overall_performance = np.mean(self.performance_history)

            if overall_performance - recent_performance > self.adaptation_threshold:
                return True

        return False

    def retrain_batch_model(self):
        """Retrain the batch model with accumulated experience"""
        if len(self.experience_buffer) < 50:
            return

        print(f"🔄 Retraining {self.model_type} model with {len(self.experience_buffer)} samples...")

        # Prepare training data
        X_data = []
        y_data = []

        for exp in self.experience_buffer[-1000:]:  # Use last 1000 samples
            X_data.append(exp['X'].flatten())
            y_data.append(exp['y'])

        X_train = np.array(X_data)
        y_train = np.array(y_data)

        # Scale features
        X_scaled = self.scaler.fit_transform(X_train)

        # Train batch model
        self.batch_model.fit(X_scaled, y_train)
        self.last_update = datetime.now()
        self.version += 1

        print(f"✅ Model retrained (version {self.version})")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions using ensemble of online and batch models"""
        if self.batch_model is None and self.online_model is None:
            raise ValueError("Model not trained yet")

        # Handle single sample vs multiple samples
        if X.ndim == 1:
            X = X.reshape(1, -1)
            single_sample = True
        else:
            single_sample = False

        X_scaled = self.scaler.transform(X)

        predictions = []

        # Get predictions from available models
        if self.online_model is not None:
            try:
                if isinstance(self.online_model, list):
                    # Multi-output regression - collect predictions from each regressor
                    online_preds = []
                    for regressor in self.online_model:
                        pred = regressor.predict(X_scaled)
                        online_preds.append(pred)
                    predictions.append(np.array(online_preds).T)  # Transpose to (n_samples, n_outputs)
                else:
                    online_pred = self.online_model.predict(X_scaled)
                    predictions.append(online_pred)
            except:
                pass

        if self.batch_model is not None:
            try:
                batch_pred = self.batch_model.predict(X_scaled)
                predictions.append(batch_pred)
            except:
                pass

        if not predictions:
            raise ValueError("No valid predictions available")

        # Ensemble predictions
        if self.model_type == "classifier":
            # For each sample, do majority vote
            final_preds = []
            for sample_idx in range(X_scaled.shape[0]):
                pred_counts = {}
                for pred in predictions:
                    if isinstance(pred, np.ndarray):
                        if pred.ndim == 1:
                            # 1D array of class labels, one per sample
                            pred_val = int(pred[sample_idx])
                        else:
                            # Higher dimensional - take first element or argmax
                            pred_sample = pred[sample_idx] if pred.ndim > 1 else pred
                            if isinstance(pred_sample, np.ndarray):
                                pred_val = int(np.argmax(pred_sample)) if pred_sample.size > 1 else int(pred_sample.item())
                            else:
                                pred_val = int(pred_sample)
                    else:
                        # Scalar prediction (same for all samples)
                        pred_val = int(pred)

                    pred_counts[pred_val] = pred_counts.get(pred_val, 0) + 1

                final_pred = max(pred_counts.keys(), key=lambda k: pred_counts[k])
                final_preds.append(final_pred)

            result = np.array(final_preds)
        else:
            # Average predictions for regression
            if len(predictions) == 1:
                result = predictions[0]
            else:
                result = np.mean(predictions, axis=0)

        return result[0] if single_sample and result.ndim > 0 else result

    def evaluate_performance(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
        """Evaluate model performance"""
        try:
            y_pred = self.predict(X_test)

            if self.model_type == "classifier":
                accuracy = accuracy_score(y_test, y_pred)
                self.performance_history.append(accuracy)
                return accuracy
            else:
                mse = mean_squared_error(y_test, y_pred)
                # Convert MSE to accuracy-like score (lower MSE = higher score)
                accuracy = 1.0 / (1.0 + mse)
                self.performance_history.append(accuracy)
                return accuracy

        except Exception as e:
            print(f"Performance evaluation failed: {e}")
            return 0.0

    def save_model(self, filepath: str):
        """Save the self-learning model"""
        model_data = {
            'model_type': self.model_type,
            'learning_rate': self.learning_rate,
            'adaptation_threshold': self.adaptation_threshold,
            'memory_size': self.memory_size,
            'version': self.version,
            'training_samples': self.training_samples,
            'last_update': self.last_update.isoformat(),
            'performance_history': self.performance_history[-100:],  # Keep last 100
            'experience_count': len(self.experience_buffer),
            'scaler': self.scaler,
            'online_model': self.online_model,
            'batch_model': self.batch_model
        }

        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)

        print(f"💾 Self-learning model saved to {filepath}")

    def load_model(self, filepath: str):
        """Load the self-learning model"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)

        self.model_type = model_data['model_type']
        self.learning_rate = model_data['learning_rate']
        self.adaptation_threshold = model_data['adaptation_threshold']
        self.memory_size = model_data['memory_size']
        self.version = model_data['version']
        self.training_samples = model_data['training_samples']
        self.last_update = datetime.fromisoformat(model_data['last_update'])
        self.performance_history = model_data['performance_history']
        self.scaler = model_data['scaler']
        self.online_model = model_data['online_model']
        self.batch_model = model_data['batch_model']

        print(f"📂 Self-learning model loaded from {filepath} (version {self.version})")

    def get_learning_stats(self) -> Dict[str, Any]:
        """Get learning statistics"""
        return {
            'version': self.version,
            'training_samples': self.training_samples,
            'experience_buffer_size': len(self.experience_buffer),
            'last_update': self.last_update.isoformat(),
            'average_performance': np.mean(self.performance_history) if self.performance_history else 0.0,
            'learning_active': self.learning_active,
            'online_model_trained': self.online_model is not None,
            'batch_model_trained': self.batch_model is not None
        }

class SelfLearningManager:
    """
    Manager for coordinating self-learning across multiple AI models
    """

    def __init__(self, models_dir: str = "models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        self.active_models = {}
        self.learning_thread = None
        self.learning_active = False

    def create_self_learning_model(self, model_name: str, model_type: str = "classifier",
                                 learning_rate: float = 0.01) -> SelfLearningModel:
        """Create a new self-learning model"""
        model = SelfLearningModel(model_type=model_type, learning_rate=learning_rate)
        self.active_models[model_name] = model
        return model

    def load_or_create_model(self, model_name: str, model_type: str = "classifier",
                           learning_rate: float = 0.01) -> SelfLearningModel:
        """Load existing model or create new one"""
        model_path = self.models_dir / f"{model_name}_self_learning.pkl"

        if model_path.exists():
            model = SelfLearningModel()
            model.load_model(str(model_path))
            self.active_models[model_name] = model
            return model
        else:
            return self.create_self_learning_model(model_name, model_type, learning_rate)

    def save_all_models(self):
        """Save all active models"""
        for model_name, model in self.active_models.items():
            model_path = self.models_dir / f"{model_name}_self_learning.pkl"
            model.save_model(str(model_path))

    def start_continuous_learning(self):
        """Start continuous learning thread"""
        if self.learning_active:
            return

        self.learning_active = True
        self.learning_thread = threading.Thread(target=self._continuous_learning_loop)
        self.learning_thread.daemon = True
        self.learning_thread.start()
        print("🧠 Continuous learning started")

    def stop_continuous_learning(self):
        """Stop continuous learning"""
        self.learning_active = False
        if self.learning_thread:
            self.learning_thread.join(timeout=5)
        print("🛑 Continuous learning stopped")

    def _continuous_learning_loop(self):
        """Main continuous learning loop"""
        while self.learning_active:
            try:
                # Periodic model updates and maintenance
                for model_name, model in self.active_models.items():
                    if model.should_retrain():
                        model.retrain_batch_model()

                # Save models periodically
                if int(time.time()) % 3600 == 0:  # Every hour
                    self.save_all_models()

                time.sleep(60)  # Check every minute

            except Exception as e:
                print(f"Continuous learning error: {e}")
                time.sleep(300)  # Wait 5 minutes on error

    def get_system_stats(self) -> Dict[str, Any]:
        """Get overall system statistics"""
        stats = {
            'total_models': len(self.active_models),
            'learning_active': self.learning_active,
            'models': {}
        }

        for name, model in self.active_models.items():
            stats['models'][name] = model.get_learning_stats()

        return stats

# Global self-learning manager instance
self_learning_manager = SelfLearningManager()

def get_self_learning_model(model_name: str, model_type: str = "classifier",
                          learning_rate: float = 0.01) -> SelfLearningModel:
    """Get or create a self-learning model"""
    return self_learning_manager.load_or_create_model(model_name, model_type, learning_rate)

def start_self_learning():
    """Start the self-learning system"""
    self_learning_manager.start_continuous_learning()

def stop_self_learning():
    """Stop the self-learning system"""
    self_learning_manager.stop_continuous_learning()

def save_all_self_learning_models():
    """Save all self-learning models"""
    self_learning_manager.save_all_models()

def get_self_learning_stats() -> Dict[str, Any]:
    """Get self-learning system statistics"""
    return self_learning_manager.get_system_stats()


class RLEnhancedSelfLearningModel(SelfLearningModel):
    """
    Enhanced self-learning model with Reinforcement Learning capabilities
    Combines online learning, batch learning, and RL for optimal adaptation
    """

    def __init__(self, model_type: str = "classifier", learning_rate: float = 0.01,
                 adaptation_threshold: float = 0.1, memory_size: int = 10000,
                 rl_enabled: bool = True, rl_state_dim: int = 20, rl_action_dim: int = 10):
        super().__init__(model_type, learning_rate, adaptation_threshold, memory_size)

        self.rl_enabled = rl_enabled
        self.rl_state_dim = rl_state_dim
        self.rl_action_dim = rl_action_dim

        # RL components
        self.rl_agent = None
        self.rl_environment = None
        self.rl_training_active = False

        # RL-specific memory
        self.rl_experience_buffer = []
        self.rl_rewards_history = []

        # Import RL framework if available
        try:
            from reinforcement_learning_framework import ReinforcementLearningTrainer, MalwareEnvironment
            self.rl_trainer_class = ReinforcementLearningTrainer
            self.rl_env_class = MalwareEnvironment
            self.rl_available = True
        except ImportError:
            self.rl_available = False
            print("⚠️  RL framework not available, running without RL enhancement")

    def initialize_rl_components(self):
        """Initialize RL components if available"""
        if not self.rl_available or not self.rl_enabled:
            return

        try:
            self.rl_environment = self.rl_env_class(self.rl_state_dim, self.rl_action_dim)
            self.rl_agent = self.rl_trainer_class(
                state_dim=self.rl_state_dim,
                action_dim=self.rl_action_dim,
                hidden_dim=64,  # Smaller network for integration
                epsilon_start=0.5,  # Less exploration since we have existing knowledge
                epsilon_end=0.01
            )
            print("🧠 RL components initialized for enhanced self-learning")
        except Exception as e:
            print(f"⚠️  Failed to initialize RL components: {e}")
            self.rl_available = False

    def rl_enhanced_predict(self, X: np.ndarray) -> np.ndarray:
        """Make prediction with RL enhancement"""
        if not self.rl_available or self.rl_agent is None:
            return self.predict(X)

        # Get base prediction
        base_prediction = self.predict(X)

        # Use RL to adjust prediction based on current state
        try:
            # Create state representation from input features
            state = self._create_rl_state(X)

            # Get RL action (evasion/adaptation strategy)
            rl_strategy = self.rl_agent.get_evasion_strategy(state)

            # Adjust prediction based on RL strategy
            adjusted_prediction = self._apply_rl_strategy(base_prediction, rl_strategy)

            return adjusted_prediction

        except Exception as e:
            print(f"⚠️  RL prediction failed, using base prediction: {e}")
            return base_prediction

    def _create_rl_state(self, X: np.ndarray) -> np.ndarray:
        """Create RL state representation from input features"""
        # Aggregate features into state vector
        if X.ndim == 1:
            state = X.copy()
        else:
            # Use statistical features of the batch
            state = np.array([
                np.mean(X, axis=0),      # Mean features
                np.std(X, axis=0),       # Standard deviation
                np.min(X, axis=0),       # Min values
                np.max(X, axis=0),       # Max values
            ]).flatten()

        # Pad or truncate to match state dimension
        if len(state) < self.rl_state_dim:
            state = np.pad(state, (0, self.rl_state_dim - len(state)))
        else:
            state = state[:self.rl_state_dim]

        return state

    def _apply_rl_strategy(self, prediction: np.ndarray, rl_strategy: Dict) -> np.ndarray:
        """Apply RL strategy to adjust prediction"""
        technique = rl_strategy['technique']
        confidence = rl_strategy['confidence']

        # Adjust prediction based on technique
        adjustment_factor = confidence * 0.1  # Small adjustment to avoid over-correction

        if technique in ['code_obfuscation', 'signature_morphing']:
            # Increase confidence in evasion
            if self.model_type == "classifier":
                prediction = prediction * (1 + adjustment_factor)
            else:
                prediction = prediction * (1 + adjustment_factor)

        elif technique in ['timing_variation', 'adaptive_execution']:
            # Adjust timing-related predictions
            if self.model_type == "regressor":
                prediction = prediction * (1 - adjustment_factor * 0.5)

        elif technique in ['behavior_mimicry', 'anti_debugging']:
            # Enhance behavioral predictions
            prediction = prediction * (1 + adjustment_factor * 0.8)

        return prediction

    def rl_enhanced_partial_fit(self, X: np.ndarray, y: np.ndarray, reward: Optional[float] = None):
        """Enhanced partial fit with RL feedback"""
        # Perform base self-learning using learn_from_experience
        feedback = {
            'rl_enhanced': True,
            'reward': reward,
            'learning_stage': 'rl_adaptation'
        }
        self.learn_from_experience(X, y, feedback)

        # RL enhancement if available
        if self.rl_available and self.rl_agent is not None and reward is not None:
            try:
                # Create state and get RL action
                state = self._create_rl_state(X)
                action = self.rl_agent.select_action(state)

                # Simulate next state (simplified)
                next_state = state + np.random.normal(0, 0.01, len(state))

                # Store RL experience
                done = np.random.random() < 0.05  # Small chance of episode end
                self.rl_agent.replay_buffer.push(state, action, reward, next_state, done)

                # Train RL agent occasionally
                if len(self.rl_agent.replay_buffer) > self.rl_agent.batch_size:
                    self.rl_agent.train_step()

                # Store reward history
                self.rl_rewards_history.append(reward)

            except Exception as e:
                print(f"⚠️  RL partial fit failed: {e}")

    def get_rl_stats(self) -> Dict[str, Any]:
        """Get RL-specific statistics"""
        if not self.rl_available or self.rl_agent is None:
            return {"rl_enabled": False}

        return {
            "rl_enabled": True,
            "episodes_trained": len(self.rl_agent.episode_rewards) if hasattr(self.rl_agent, 'episode_rewards') else 0,
            "avg_reward": np.mean(self.rl_rewards_history) if self.rl_rewards_history else 0,
            "current_epsilon": getattr(self.rl_agent, 'epsilon', 0),
            "buffer_size": len(self.rl_agent.replay_buffer) if hasattr(self.rl_agent, 'replay_buffer') else 0
        }


class RLEnhancedManager(SelfLearningManager):
    """
    Enhanced manager with RL capabilities for all malware models
    """

    def __init__(self):
        super().__init__()
        self.rl_models = {}

    def create_rl_enhanced_model(self, model_name: str, model_type: str = "classifier",
                                rl_enabled: bool = True) -> RLEnhancedSelfLearningModel:
        """Create RL-enhanced self-learning model"""
        model = RLEnhancedSelfLearningModel(
            model_type=model_type,
            rl_enabled=rl_enabled
        )

        # Initialize RL components
        model.initialize_rl_components()

        self.active_models[model_name] = model
        self.rl_models[model_name] = model

        print(f"🧠 Created RL-enhanced {model_type} model: {model_name}")
        return model

    def get_rl_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive RL system statistics"""
        base_stats = self.get_system_stats()

        rl_stats = {}
        for name, model in self.rl_models.items():
            rl_stats[name] = model.get_rl_stats()

        return {
            **base_stats,
            "rl_models": rl_stats,
            "total_rl_models": len(self.rl_models)
        }


# Global RL-enhanced manager
rl_enhanced_manager = RLEnhancedManager()

def create_rl_enhanced_model(model_name: str, model_type: str = "classifier") -> RLEnhancedSelfLearningModel:
    """Create RL-enhanced self-learning model"""
    return rl_enhanced_manager.create_rl_enhanced_model(model_name, model_type)

def get_rl_enhanced_stats() -> Dict[str, Any]:
    """Get RL-enhanced system statistics"""
    return rl_enhanced_manager.get_rl_system_stats()


class FederatedSelfLearningModel(SelfLearningModel):
    """
    Self-learning model with federated learning capabilities
    Enables distributed training across multiple clients while maintaining privacy
    """

    def __init__(self, model_type: str = "classifier", learning_rate: float = 0.01,
                 adaptation_threshold: float = 0.1, memory_size: int = 10000,
                 federated_enabled: bool = True, client_id: Optional[str] = None):
        super().__init__(model_type, learning_rate, adaptation_threshold, memory_size)

        self.federated_enabled = federated_enabled
        self.client_id = client_id or f"client_{id(self)}"

        # Federated learning components
        self.federated_system = None
        self.is_global_model = False
        self.local_epochs = 3
        self.privacy_budget = 1.0

        # Import federated framework if available
        try:
            from federated_learning_framework import MalwareFederatedLearner, FederatedClient
            self.federated_available = True
            self.FederatedLearner = MalwareFederatedLearner
            self.FederatedClient = FederatedClient
        except ImportError:
            self.federated_available = False
            print("⚠️  Federated learning framework not available, running without federation")

    def initialize_federated_client(self, input_dim: int, output_dim: int = 1):
        """Initialize as a federated learning client"""
        if not self.federated_available or not self.federated_enabled:
            return

        try:
            # Create federated client
            self.federated_client = self.FederatedClient(
                client_id=self.client_id,
                model_template=self._create_torch_model(input_dim, output_dim),
                local_epochs=self.local_epochs,
                privacy_budget=self.privacy_budget
            )
            print(f"🌐 Federated client {self.client_id} initialized")
        except Exception as e:
            print(f"⚠️  Failed to initialize federated client: {e}")
            self.federated_available = False

    def _create_torch_model(self, input_dim: int, output_dim: int):
        """Create PyTorch model for federated learning"""
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch not available for federated learning")

        class SimpleNet(nn.Module):
            def __init__(self, input_dim, output_dim):
                super(SimpleNet, self).__init__()
                self.layers = nn.Sequential(
                    nn.Linear(input_dim, 32),
                    nn.ReLU(),
                    nn.Linear(32, output_dim)
                )

            def forward(self, x):
                return self.layers(x)

        return SimpleNet(input_dim, output_dim)

    def federated_fit(self, X: np.ndarray, y: np.ndarray, rounds: int = 10):
        """Train using federated learning"""
        if not self.federated_available or not self.federated_enabled:
            # Fall back to regular training
            return self.fit(X, y)

        try:
            # Initialize federated system
            output_dim = y.shape[1] if len(y.shape) > 1 else 1
            self.federated_system = self.FederatedLearner(
                input_dim=X.shape[1],
                output_dim=output_dim,
                num_clients=5,  # Simulate 5 clients
                rounds=rounds
            )

            self.federated_system.initialize_federated_network()

            # Train federated model
            training_history = self.federated_system.train_federated_model()

            # Update local model with global parameters
            global_state = self.federated_system.server.global_model.state_dict()
            self._load_torch_params(global_state)

            print(f"🌐 Federated training completed: {len(training_history)} rounds")
            return self

        except Exception as e:
            print(f"⚠️  Federated training failed, falling back to local training: {e}")
            return self.fit(X, y)

    def _load_torch_params(self, torch_params: Dict[str, torch.Tensor]):
        """Load PyTorch parameters into sklearn model (simplified)"""
        # This is a simplified mapping - in practice, you'd need proper model conversion
        try:
            # For demonstration, we'll just mark that federated training was used
            self.federated_trained = True
            self.federated_rounds = len(torch_params) if torch_params else 0
        except:
            pass

    def federated_partial_fit(self, X: np.ndarray, y: np.ndarray):
        """Federated version of partial fit"""
        if self.federated_available and hasattr(self, 'federated_client'):
            try:
                # Set local data
                self.federated_client.set_local_data(X, y)

                # Local training
                stats = self.federated_client.local_train()

                # In a real implementation, this would send updates to the server
                # For now, we'll just do local training
                self.partial_fit(X, y)

                return stats
            except Exception as e:
                print(f"⚠️  Federated partial fit failed: {e}")

        # Fall back to regular partial fit
        return self.partial_fit(X, y)

    def get_federated_stats(self) -> Dict[str, Any]:
        """Get federated learning statistics"""
        if not self.federated_available or not self.federated_enabled:
            return {"federated_enabled": False}

        stats = {
            "federated_enabled": True,
            "client_id": self.client_id,
            "privacy_budget": self.privacy_budget,
            "local_epochs": self.local_epochs
        }

        if hasattr(self, 'federated_system') and self.federated_system:
            fed_stats = self.federated_system.get_federated_stats()
            stats.update(fed_stats)

        return stats


class FederatedSelfLearningManager(SelfLearningManager):
    """
    Enhanced manager with federated learning capabilities across all malware models
    """

    def __init__(self):
        super().__init__()
        self.federated_models = {}
        self.federated_systems = {}

    def create_federated_model(self, model_name: str, model_type: str = "classifier",
                              federated_enabled: bool = True) -> FederatedSelfLearningModel:
        """Create federated self-learning model"""
        model = FederatedSelfLearningModel(
            model_type=model_type,
            federated_enabled=federated_enabled,
            client_id=f"{model_name}_client"
        )

        self.active_models[model_name] = model
        self.federated_models[model_name] = model

        print(f"🌐 Created federated {model_type} model: {model_name}")
        return model

    def federated_train_all_models(self, training_data: Dict[str, Tuple[np.ndarray, np.ndarray]],
                                  rounds: int = 10):
        """Train all models using federated learning"""
        print(f"🌐 Starting federated training for {len(self.federated_models)} models")

        for model_name, model in self.federated_models.items():
            if model_name in training_data:
                X, y = training_data[model_name]
                print(f"📚 Federated training {model_name}...")
                model.federated_fit(X, y, rounds=rounds)

        print("✅ Federated training completed for all models")

    def get_federated_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive federated system statistics"""
        base_stats = self.get_system_stats()

        federated_stats = {}
        for name, model in self.federated_models.items():
            federated_stats[name] = model.get_federated_stats()

        return {
            **base_stats,
            "federated_models": federated_stats,
            "total_federated_models": len(self.federated_models)
        }


# Global federated manager
federated_manager = FederatedSelfLearningManager()

def create_federated_model(model_name: str, model_type: str = "classifier") -> FederatedSelfLearningModel:
    """Create federated self-learning model"""
    return federated_manager.create_federated_model(model_name, model_type)

def get_federated_stats() -> Dict[str, Any]:
    """Get federated system statistics"""
    return federated_manager.get_federated_system_stats()


if __name__ == "__main__":
    print("🧠 RaptorCrypt RL-Enhanced Self-Learning AI Framework")
    print("====================================================")

    # Example usage with RL enhancement
    manager = RLEnhancedManager()

    # Create RL-enhanced models
    cryptojacking_model = manager.create_rl_enhanced_model("cryptojacking_optimizer", "regressor")
    keylogger_model = manager.create_rl_enhanced_model("keylogger_analyzer", "classifier")

    print("✅ RL-enhanced self-learning framework initialized")
    print(f"📊 Active models: {list(manager.active_models.keys())}")
    print(f"🤖 RL models: {list(manager.rl_models.keys())}")