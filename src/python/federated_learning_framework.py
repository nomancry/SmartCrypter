"""
RaptorCrypt Federated Learning Framework
Distributed AI training across multiple clients for enhanced privacy and security
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import copy
import random
from typing import Dict, List, Tuple, Optional, Any
import logging
import threading
import time
from collections import defaultdict
import pickle
import os
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FederatedClient:
    """
    Individual client in the federated learning network
    Each client trains locally and shares model updates
    """

    def __init__(self, client_id: str, model_template: nn.Module,
                 local_epochs: int = 5, learning_rate: float = 0.01,
                 batch_size: int = 32, privacy_budget: float = 1.0):
        self.client_id = client_id
        self.model = copy.deepcopy(model_template)
        self.local_epochs = local_epochs
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.privacy_budget = privacy_budget

        self.optimizer = optim.SGD(self.model.parameters(), lr=learning_rate)
        self.criterion = nn.MSELoss() if hasattr(model_template, 'output_dim') else nn.CrossEntropyLoss()

        # Privacy-preserving components
        self.noise_multiplier = 0.1
        self.max_grad_norm = 1.0

        # Local data
        self.local_dataset = None
        self.data_size = 0

        # Training history
        self.training_history = []

        logger.info(f"🖥️  Federated client {client_id} initialized")

    def set_local_data(self, X: np.ndarray, y: np.ndarray):
        """Set local training data for this client"""
        # Convert y to proper format for PyTorch
        if len(y.shape) == 1:
            # Classification: convert to long tensor
            y_tensor = torch.LongTensor(y)
        else:
            # Regression or multi-class: keep as float
            y_tensor = torch.FloatTensor(y)

        self.local_dataset = TensorDataset(
            torch.FloatTensor(X),
            y_tensor
        )
        self.data_size = len(X)

        # Create data loader
        self.data_loader = DataLoader(
            self.local_dataset,
            batch_size=self.batch_size,
            shuffle=True
        )

    def local_train(self) -> Dict[str, Any]:
        """Perform local training on client's data"""
        if self.local_dataset is None:
            raise ValueError(f"Client {self.client_id} has no local data")

        self.model.train()
        epoch_losses = []

        for epoch in range(self.local_epochs):
            epoch_loss = 0.0
            num_batches = 0

            for batch_X, batch_y in self.data_loader:
                self.optimizer.zero_grad()

                # Forward pass
                outputs = self.model(batch_X)
                loss = self.criterion(outputs.squeeze(), batch_y)

                # Backward pass
                loss.backward()

                # Apply differential privacy (gradient clipping + noise)
                self._apply_differential_privacy()

                self.optimizer.step()

                epoch_loss += loss.item()
                num_batches += 1

            avg_epoch_loss = epoch_loss / num_batches
            epoch_losses.append(avg_epoch_loss)

        # Calculate training statistics
        training_stats = {
            'client_id': self.client_id,
            'epochs_trained': self.local_epochs,
            'final_loss': epoch_losses[-1],
            'avg_loss': np.mean(epoch_losses),
            'data_size': self.data_size,
            'privacy_budget_used': self.privacy_budget
        }

        self.training_history.append(training_stats)
        logger.info(f"📚 Client {self.client_id} completed local training - Loss: {epoch_losses[-1]:.4f}")

        return training_stats

    def _apply_differential_privacy(self):
        """Apply differential privacy to gradients"""
        total_norm = 0
        for p in self.model.parameters():
            if p.grad is not None:
                param_norm = p.grad.data.norm(2)
                total_norm += param_norm.item() ** 2
        total_norm = total_norm ** (1. / 2)

        # Clip gradients
        clip_coef = min(self.max_grad_norm / (total_norm + 1e-6), 1.0)
        for p in self.model.parameters():
            if p.grad is not None:
                p.grad.data.mul_(clip_coef)

        # Add noise
        for p in self.model.parameters():
            if p.grad is not None:
                noise = torch.normal(0, self.noise_multiplier * self.max_grad_norm, p.grad.shape)
                p.grad.data.add_(noise.to(p.grad.device))

    def get_model_update(self) -> Dict[str, torch.Tensor]:
        """Get model parameters for sharing with server"""
        return {name: param.clone() for name, param in self.model.named_parameters()}

    def update_model(self, global_params: Dict[str, torch.Tensor]):
        """Update local model with global parameters"""
        with torch.no_grad():
            for name, param in self.model.named_parameters():
                if name in global_params:
                    param.copy_(global_params[name])

    def generate_synthetic_data(self, n_samples: int, input_dim: int, output_dim: int = 1) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic local data for this client"""
        np.random.seed(hash(self.client_id) % 2**32)  # Deterministic seed per client

        # Generate data with client-specific patterns
        X = np.random.randn(n_samples, input_dim)

        # Add client-specific bias
        client_bias = hash(self.client_id) % 10
        X += client_bias * 0.1

        if output_dim == 1:
            # Regression target
            y = np.sum(X, axis=1) + np.random.randn(n_samples) * 0.1
            y = y.reshape(-1, 1)
        else:
            # Classification target
            y = np.zeros((n_samples, output_dim))
            for i in range(n_samples):
                # Client-specific class preferences
                class_probs = np.random.dirichlet(np.ones(output_dim) + client_bias)
                y[i] = class_probs

        return X, y


class FederatedServer:
    """
    Central server coordinating federated learning
    Aggregates model updates from clients using FedAvg
    """

    def __init__(self, global_model: nn.Module, num_clients: int = 10,
                 fraction_clients: float = 0.5, rounds: int = 100):
        self.global_model = global_model
        self.num_clients = num_clients
        self.fraction_clients = fraction_clients
        self.rounds = rounds

        # Client management
        self.clients = []
        self.active_clients = []

        # Aggregation parameters
        self.server_lr = 1.0  # FedAvg learning rate

        # Training statistics
        self.round_stats = []
        self.global_history = []

        # Security features
        self.client_auth_keys = {}
        self.round_number = 0

        logger.info(f"🏢 Federated server initialized for {num_clients} clients")

    def initialize_clients(self, input_dim: int, output_dim: int = 1,
                          data_distribution: str = 'iid'):
        """Initialize federated clients with local data"""
        for i in range(self.num_clients):
            client_id = f"client_{i:03d}"

            # Create client
            client = FederatedClient(
                client_id=client_id,
                model_template=self.global_model,
                local_epochs=random.randint(3, 8),
                learning_rate=random.uniform(0.005, 0.02)
            )

            # Generate local data
            if data_distribution == 'iid':
                # Independent and identically distributed
                n_samples = random.randint(500, 2000)
                X_local, y_local = client.generate_synthetic_data(n_samples, input_dim, output_dim)
            else:
                # Non-IID distribution (clients have different data distributions)
                n_samples = random.randint(500, 2000)
                X_local, y_local = client.generate_synthetic_data(n_samples, input_dim, output_dim)
                # Add distribution shift
                shift_factor = (i % 3) * 0.5
                X_local += shift_factor

            client.set_local_data(X_local, y_local)
            self.clients.append(client)

            # Generate authentication key
            self.client_auth_keys[client_id] = self._generate_auth_key()

        logger.info(f"👥 Initialized {len(self.clients)} federated clients")

    def _generate_auth_key(self) -> str:
        """Generate authentication key for client"""
        return ''.join(random.choices('0123456789abcdef', k=32))

    def select_clients(self) -> List[FederatedClient]:
        """Select fraction of clients for this round"""
        num_select = max(1, int(self.fraction_clients * len(self.clients)))
        selected_clients = random.sample(self.clients, num_select)
        self.active_clients = selected_clients

        logger.info(f"🎯 Selected {len(selected_clients)} clients for round {self.round_number}")
        return selected_clients

    def aggregate_updates(self, client_updates: List[Dict[str, torch.Tensor]],
                         client_weights: List[float]) -> Dict[str, torch.Tensor]:
        """Aggregate client updates using FedAvg algorithm"""
        global_update = {}

        # Normalize weights
        total_weight = sum(client_weights)
        normalized_weights = [w / total_weight for w in client_weights]

        # Aggregate parameters
        for param_name in client_updates[0].keys():
            aggregated_param = torch.zeros_like(client_updates[0][param_name])

            for update, weight in zip(client_updates, normalized_weights):
                aggregated_param += weight * update[param_name]

            global_update[param_name] = aggregated_param

        return global_update

    def update_global_model(self, aggregated_update: Dict[str, torch.Tensor]):
        """Update global model with aggregated updates"""
        with torch.no_grad():
            for name, param in self.global_model.named_parameters():
                if name in aggregated_update:
                    # FedAvg: w_global = w_global + server_lr * aggregated_update
                    param.add_(self.server_lr * aggregated_update[name])

    def evaluate_global_model(self, test_data: Tuple[np.ndarray, np.ndarray]) -> Dict[str, float]:
        """Evaluate global model performance"""
        X_test, y_test = test_data

        self.global_model.eval()
        with torch.no_grad():
            X_tensor = torch.FloatTensor(X_test)
            y_tensor = torch.FloatTensor(y_test) if len(y_test.shape) == 1 else torch.LongTensor(y_test.argmax(axis=1))

            outputs = self.global_model(X_tensor)

            if len(y_test.shape) == 1:
                # Regression
                loss = nn.MSELoss()(outputs.squeeze(), y_tensor)
                mse = loss.item()
                mae = torch.mean(torch.abs(outputs.squeeze() - y_tensor)).item()
                return {'mse': mse, 'mae': mae}
            else:
                # Classification
                loss = nn.CrossEntropyLoss()(outputs, y_tensor)
                loss_val = loss.item()
                preds = torch.argmax(outputs, dim=1)
                accuracy = (preds == y_tensor).float().mean().item()
                return {'loss': loss_val, 'accuracy': accuracy}

    def run_federated_round(self, test_data: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> Dict[str, Any]:
        """Run one round of federated learning"""
        self.round_number += 1

        # Select clients
        selected_clients = self.select_clients()

        # Local training
        client_updates = []
        client_weights = []
        client_stats = []

        for client in selected_clients:
            try:
                # Train locally
                stats = client.local_train()
                client_stats.append(stats)

                # Get model update
                update = client.get_model_update()
                client_updates.append(update)

                # Weight by data size
                client_weights.append(client.data_size)

            except Exception as e:
                logger.error(f"❌ Client {client.client_id} failed: {e}")
                continue

        if not client_updates:
            logger.error("❌ No client updates received")
            return {}

        # Aggregate updates
        aggregated_update = self.aggregate_updates(client_updates, client_weights)

        # Update global model
        self.update_global_model(aggregated_update)

        # Distribute updated model to clients
        for client in self.clients:
            client.update_model(self.global_model.state_dict())

        # Evaluate if test data provided
        eval_results = {}
        if test_data is not None:
            eval_results = self.evaluate_global_model(test_data)

        round_summary = {
            'round': self.round_number,
            'clients_participated': len(client_updates),
            'total_clients': len(self.clients),
            'avg_client_loss': np.mean([s['final_loss'] for s in client_stats]),
            'evaluation': eval_results
        }

        self.round_stats.append(round_summary)
        logger.info(f"🔄 Round {self.round_number} completed - Clients: {len(client_updates)}, "
                   f"Avg Loss: {round_summary['avg_client_loss']:.4f}")

        return round_summary

    def run_federated_learning(self, test_data: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> List[Dict]:
        """Run complete federated learning process"""
        logger.info(f"🚀 Starting federated learning for {self.rounds} rounds")

        for round_num in range(self.rounds):
            round_result = self.run_federated_round(test_data)
            self.global_history.append(round_result)

            if (round_num + 1) % 10 == 0:
                logger.info(f"📊 Round {round_num + 1}/{self.rounds} completed")

        logger.info("✅ Federated learning completed!")
        return self.global_history

    def save_global_model(self, filepath: str):
        """Save the trained global model"""
        torch.save({
            'model_state_dict': self.global_model.state_dict(),
            'round_stats': self.round_stats,
            'num_clients': self.num_clients,
            'rounds_completed': self.round_number
        }, filepath)
        logger.info(f"💾 Global model saved to {filepath}")

    def load_global_model(self, filepath: str):
        """Load a trained global model"""
        checkpoint = torch.load(filepath)
        self.global_model.load_state_dict(checkpoint['model_state_dict'])
        self.round_stats = checkpoint['round_stats']
        self.round_number = checkpoint['rounds_completed']
        logger.info(f"📂 Global model loaded from {filepath}")


class MalwareFederatedLearner:
    """
    Specialized federated learning system for malware AI models
    Includes security features and malware-specific optimizations
    """

    def __init__(self, input_dim: int = 10, output_dim: int = 1,
                 num_clients: int = 20, rounds: int = 50):
        self.input_dim = input_dim
        self.output_dim = output_dim

        # Create global model
        self.global_model = self._create_global_model()

        # Initialize federated server
        self.server = FederatedServer(
            global_model=self.global_model,
            num_clients=num_clients,
            rounds=rounds
        )

        # Security and privacy settings
        self.encryption_enabled = True
        self.anomaly_detection = True

        # Malware-specific features
        self.evasion_patterns = []
        self.detection_countermeasures = []

        logger.info("🛡️ Malware Federated Learning system initialized")

    def _create_global_model(self) -> nn.Module:
        """Create the global model architecture"""
        if self.output_dim == 1:
            # Regression
            model = nn.Sequential(
                nn.Linear(self.input_dim, 64),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(32, 1)
            )
            self.criterion = nn.MSELoss()
        else:
            # Classification
            model = nn.Sequential(
                nn.Linear(self.input_dim, 64),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(32, self.output_dim)
            )
            self.criterion = nn.CrossEntropyLoss()

        return model

    def initialize_federated_network(self, data_distribution: str = 'non_iid'):
        """Initialize the federated learning network"""
        self.server.initialize_clients(
            input_dim=self.input_dim,
            output_dim=self.output_dim,
            data_distribution=data_distribution
        )

        # Generate test data for evaluation
        self.test_data = self._generate_test_data()

        logger.info("🌐 Federated network initialized with distributed data")

    def _generate_test_data(self, n_samples: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
        """Generate test data for global model evaluation"""
        X_test = np.random.randn(n_samples, self.input_dim)
        if self.output_dim == 1:
            y_test = np.sum(X_test, axis=1) + np.random.randn(n_samples) * 0.1
            y_test = y_test.reshape(-1, 1)
        else:
            y_test = np.random.dirichlet(np.ones(self.output_dim), n_samples)

        return X_test, y_test

    def train_federated_model(self) -> List[Dict]:
        """Train the federated model"""
        logger.info("🚀 Starting malware federated learning training")

        training_history = self.server.run_federated_learning(self.test_data)

        # Analyze training results
        self._analyze_training_results(training_history)

        return training_history

    def _analyze_training_results(self, history: List[Dict]):
        """Analyze federated learning training results"""
        if not history:
            return

        final_round = history[-1]
        eval_results = final_round.get('evaluation', {})

        logger.info("📊 Federated Learning Results:")
        logger.info(f"   Total Rounds: {len(history)}")
        logger.info(f"   Final Round Clients: {final_round['clients_participated']}")

        if eval_results:
            if 'mse' in eval_results:
                logger.info(f"   Final MSE: {eval_results['mse']:.4f}")
                logger.info(f"   Final MAE: {eval_results['mae']:.4f}")
            elif 'accuracy' in eval_results:
                logger.info(f"   Final Accuracy: {eval_results['accuracy']:.4f}")
                logger.info(f"   Final Loss: {eval_results['loss']:.4f}")

        # Check for convergence
        losses = [r['avg_client_loss'] for r in history if 'avg_client_loss' in r]
        if len(losses) > 1:
            improvement = losses[0] - losses[-1]
            logger.info(f"   Total Loss Improvement: {improvement:.4f}")

    def deploy_global_model(self, filepath: str):
        """Deploy the trained global model"""
        self.server.save_global_model(filepath)

        # Create deployment package
        deployment_info = {
            'model_path': filepath,
            'input_dim': self.input_dim,
            'output_dim': self.output_dim,
            'federated_rounds': self.server.round_number,
            'num_clients': self.server.num_clients,
            'privacy_enabled': self.encryption_enabled,
            'training_completed': True
        }

        info_path = filepath.replace('.pth', '_info.pkl')
        with open(info_path, 'wb') as f:
            pickle.dump(deployment_info, f)

        logger.info(f"🚀 Global model deployed to {filepath}")
        logger.info(f"📋 Deployment info saved to {info_path}")

    def simulate_adversarial_attack(self, attack_type: str = 'data_poisoning'):
        """Simulate adversarial attacks on federated learning"""
        logger.info(f"⚠️ Simulating {attack_type} attack")

        if attack_type == 'data_poisoning':
            # Poison a client's data
            target_client = random.choice(self.server.clients)
            logger.info(f"🎯 Poisoning client {target_client.client_id}")

            # Add malicious data
            poison_X = np.random.randn(100, self.input_dim) * 10  # Outlier data
            if self.output_dim == 1:
                poison_y = np.ones((100, 1)) * 100  # Incorrect labels
            else:
                poison_y = np.zeros((100, self.output_dim))
                poison_y[:, 0] = 1  # Always predict class 0

            # Combine with existing data
            existing_X = target_client.local_dataset.tensors[0].numpy()
            existing_y = target_client.local_dataset.tensors[1].numpy()

            poisoned_X = np.vstack([existing_X, poison_X])
            poisoned_y = np.vstack([existing_y, poison_y])

            target_client.set_local_data(poisoned_X, poisoned_y)

            logger.info(f"💀 Client {target_client.client_id} data poisoned")

        elif attack_type == 'model_poisoning':
            # Manipulate model updates
            logger.warning("Model poisoning simulation not implemented yet")

    def get_federated_stats(self) -> Dict[str, Any]:
        """Get comprehensive federated learning statistics"""
        return {
            'total_rounds': self.server.round_number,
            'num_clients': len(self.server.clients),
            'active_clients': len(self.server.active_clients),
            'training_history': self.server.global_history,
            'privacy_enabled': self.encryption_enabled,
            'anomaly_detection': self.anomaly_detection,
            'global_model_performance': self.server.evaluate_global_model(self.test_data) if hasattr(self, 'test_data') else {}
        }


def create_malware_federated_system(input_dim: int = 10, output_dim: int = 1,
                                   num_clients: int = 20) -> MalwareFederatedLearner:
    """Create and initialize a malware federated learning system"""
    system = MalwareFederatedLearner(
        input_dim=input_dim,
        output_dim=output_dim,
        num_clients=num_clients
    )

    system.initialize_federated_network(data_distribution='non_iid')

    return system


if __name__ == "__main__":
    # Example usage
    print("🛡️ RaptorCrypt Federated Learning System")
    print("=" * 50)

    # Create federated learning system
    fed_system = create_malware_federated_system(
        input_dim=10,      # Feature dimension
        output_dim=1,      # Regression task
        num_clients=15     # 15 distributed clients
    )

    # Train federated model
    training_history = fed_system.train_federated_model()

    # Deploy trained model
    fed_system.deploy_global_model('models/federated_malware_model.pth')

    # Simulate adversarial attack
    fed_system.simulate_adversarial_attack('data_poisoning')

    # Get system statistics
    stats = fed_system.get_federated_stats()
    print(f"📊 Federated System Stats: {len(stats['training_history'])} rounds completed")

    print("✅ Federated learning system ready for distributed malware AI training!")