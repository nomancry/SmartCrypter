#!/usr/bin/env python3
"""
Simple Federated Learning Test
"""

import numpy as np
from federated_learning_framework import create_malware_federated_system

def test_federated_learning():
    """Test basic federated learning functionality"""
    print("🧪 Testing Federated Learning System")
    print("=" * 40)

    # Create federated system
    fed_system = create_malware_federated_system(
        input_dim=10,
        output_dim=3,  # Multi-class classification
        num_clients=5
    )

    # Train for fewer rounds
    training_history = fed_system.train_federated_model()

    # Check results
    if training_history and len(training_history) > 0:
        final_round = training_history[-1]
        print(f"✅ Federated training completed: {len(training_history)} rounds")
        print(f"   Final round clients: {final_round.get('clients_participated', 0)}")
    else:
        print("❌ Federated training failed")

    # Get stats
    stats = fed_system.get_federated_stats()
    print(f"📊 System has {stats['num_clients']} clients")
    print(f"   Rounds completed: {stats['total_rounds']}")

if __name__ == "__main__":
    test_federated_learning()