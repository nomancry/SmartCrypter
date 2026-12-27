#!/usr/bin/env python3
"""
RaptorCrypt Self-Learning AI Training Master Script
Trains all malware AI models with autonomous learning capabilities

This script coordinates the training of all AI models across different malware components:
- Cryptojacking models (mining optimization, pool analysis)
- Keylogger models (keystroke analysis, pattern recognition)
- Ransomware models (encryption optimization, target selection)
- Spyware models (behavior analysis, sensitive data detection)
- Trojan models (evasion optimization, behavior analysis)
- Virus models (file targeting, infection strategy, payload timing)
- Worm models (target selection, propagation optimization, behavior analysis)

All models include self-learning capabilities for continuous adaptation.
"""

import sys
import os
from pathlib import Path
import time
import argparse
from self_learning_framework import (
    start_self_learning,
    stop_self_learning,
    save_all_self_learning_models,
    get_self_learning_stats
)

def run_training_script(script_name, description):
    """Run a training script and handle errors"""
    print(f"\n{'='*60}")
    print(f"🚀 Training {description}")
    print('='*60)

    script_path = Path(__file__).parent / script_name

    if not script_path.exists():
        print(f"❌ Training script {script_name} not found")
        return False

    try:
        # Import and run the training script
        if script_name == "train_cryptojacking_models.py":
            from train_cryptojacking_models import SelfLearningCryptojackingAIModelTrainer
            trainer = SelfLearningCryptojackingAIModelTrainer()
            trainer.train_all_models()
            trainer.demonstrate_self_learning()
        elif script_name == "train_keylogger_models.py":
            from train_keylogger_models import save_models, demonstrate_self_learning
            save_models()
            demonstrate_self_learning()
        elif script_name == "train_ransomware_models.py":
            from train_ransomware_models import SelfLearningRansomwareTrainer
            trainer = SelfLearningRansomwareTrainer()
            trainer.train_all_models()
        elif script_name == "train_spyware_models.py":
            from train_spyware_models import SelfLearningSpywareTrainer
            trainer = SelfLearningSpywareTrainer()
            trainer.train_all_models()
        elif script_name == "train_trojan_models.py":
            from train_trojan_models import SelfLearningTrojanTrainer
            trainer = SelfLearningTrojanTrainer()
            trainer.train_all_models()
        elif script_name == "train_virus_models.py":
            from train_virus_models import SelfLearningVirusTrainer
            trainer = SelfLearningVirusTrainer()
            trainer.train_all_models()
        elif script_name == "train_worm_models.py":
            from train_worm_models import SelfLearningWormTrainer
            trainer = SelfLearningWormTrainer()
            trainer.train_all_models()

        print(f"✅ {description} training completed successfully")
        return True

    except Exception as e:
        print(f"❌ Error training {description}: {e}")
        return False

def train_all_models():
    """Train all AI models with self-learning capabilities"""
    print("🧠 RaptorCrypt Self-Learning AI Training System")
    print("=" * 60)
    print("Training all malware AI models with autonomous learning capabilities")
    print("=" * 60)

    # Define training scripts and their descriptions
    training_scripts = [
        ("train_cryptojacking_models.py", "Cryptojacking AI Models"),
        ("train_keylogger_models.py", "Keylogger AI Models"),
        ("train_ransomware_models.py", "Ransomware AI Models"),
        ("train_spyware_models.py", "Spyware AI Models"),
        ("train_trojan_models.py", "Trojan AI Models"),
        ("train_virus_models.py", "Virus AI Models"),
        ("train_worm_models.py", "Worm AI Models"),
    ]

    successful_trainings = 0
    total_trainings = len(training_scripts)

    # Start self-learning system
    print("🔄 Starting self-learning framework...")
    start_self_learning()

    # Train each model
    for script_name, description in training_scripts:
        success = run_training_script(script_name, description)
        if success:
            successful_trainings += 1

        # Small delay between trainings
        time.sleep(2)

    # Final summary
    print(f"\n{'='*60}")
    print("🎯 TRAINING SUMMARY")
    print('='*60)
    print(f"Total models trained: {successful_trainings}/{total_trainings}")

    if successful_trainings == total_trainings:
        print("✅ All AI models trained successfully with self-learning capabilities!")
    else:
        print(f"⚠️  {total_trainings - successful_trainings} model(s) failed to train")

    # Show self-learning statistics
    print("
📊 Self-Learning System Status:"    stats = get_self_learning_stats()
    print(f"   Active models: {stats['total_models']}")
    print(f"   Continuous learning: {'Active' if stats['learning_active'] else 'Inactive'}")

    if stats['models']:
        print("   Model details:")
        for name, model_stats in stats['models'].items():
            print(f"     - {name}: v{model_stats['version']}, {model_stats['training_samples']} samples")

    # Save all self-learning models
    print("
💾 Saving all self-learning models..."    save_all_self_learning_models()
    print("✅ All self-learning models saved")

    print("
🎉 RaptorCrypt AI Training Complete!"    print("All models now have autonomous learning capabilities for continuous adaptation")
    print("Run individual training scripts with 'demo' argument to see self-learning in action")

def show_system_status():
    """Show the current status of the self-learning system"""
    print("📊 RaptorCrypt Self-Learning AI System Status")
    print("=" * 50)

    try:
        stats = get_self_learning_stats()
        print(f"Active models: {stats['total_models']}")
        print(f"Continuous learning: {'🟢 Active' if stats['learning_active'] else '🔴 Inactive'}")

        if stats['models']:
            print("\nModel Status:")
            for name, model_stats in stats['models'].items():
                status = "🟢" if model_stats['learning_active'] else "🟡"
                print(f"  {status} {name}")
                print(f"     Version: {model_stats['version']}")
                print(f"     Training samples: {model_stats['training_samples']}")
                print(".4f"                print(f"     Online model: {'Yes' if model_stats['online_model_trained'] else 'No'}")
                print(f"     Batch model: {'Yes' if model_stats['batch_model_trained'] else 'No'}")
        else:
            print("No active models found")

    except Exception as e:
        print(f"Error getting system status: {e}")

def demonstrate_self_learning():
    """Demonstrate self-learning capabilities across all models"""
    print("🎯 Demonstrating Self-Learning Capabilities")
    print("=" * 50)

    # This would run demonstration functions from each training script
    print("Run individual training scripts with 'demo' argument for specific demonstrations")
    print("Example: python train_cryptojacking_models.py demo")

def main():
    parser = argparse.ArgumentParser(description="RaptorCrypt Self-Learning AI Training System")
    parser.add_argument("action", choices=["train", "status", "demo", "start", "stop"],
                       help="Action to perform")
    parser.add_argument("--model", help="Specific model to train (when using train action)")

    args = parser.parse_args()

    if args.action == "train":
        if args.model:
            # Train specific model
            model_scripts = {
                "cryptojacking": ("train_cryptojacking_models.py", "Cryptojacking AI Models"),
                "keylogger": ("train_keylogger_models.py", "Keylogger AI Models"),
                "ransomware": ("train_ransomware_models.py", "Ransomware AI Models"),
                "spyware": ("train_spyware_models.py", "Spyware AI Models"),
                "trojan": ("train_trojan_models.py", "Trojan AI Models"),
                "virus": ("train_virus_models.py", "Virus AI Models"),
                "worm": ("train_worm_models.py", "Worm AI Models"),
            }

            if args.model in model_scripts:
                script_name, description = model_scripts[args.model]
                run_training_script(script_name, description)
            else:
                print(f"Unknown model: {args.model}")
                print(f"Available models: {', '.join(model_scripts.keys())}")
        else:
            # Train all models
            train_all_models()

    elif args.action == "status":
        show_system_status()

    elif args.action == "demo":
        demonstrate_self_learning()

    elif args.action == "start":
        print("🔄 Starting continuous learning...")
        start_self_learning()
        print("✅ Continuous learning started")

    elif args.action == "stop":
        print("🛑 Stopping continuous learning...")
        stop_self_learning()
        save_all_self_learning_models()
        print("✅ Continuous learning stopped and models saved")

if __name__ == "__main__":
    main()