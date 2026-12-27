"""
RaptorCrypt Reinforcement Learning Framework
Advanced AI agents for autonomous malware evasion and adaptation
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from collections import deque
import random
from typing import Dict, List, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MalwareEnvironment:
    """
    Reinforcement Learning Environment for Malware Evasion
    Simulates antivirus detection and system responses
    """

    def __init__(self, state_dim: int = 20, action_dim: int = 10):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.max_steps = 1000
        self.current_step = 0

        # Environment parameters
        self.detection_threshold = 0.7
        self.evasion_reward = 10.0
        self.detection_penalty = -5.0
        self.step_penalty = -0.1

        # State tracking
        self.state = np.zeros(state_dim)
        self.done = False

        # Behavioral patterns (simulated AV signatures)
        self.av_signatures = self._generate_av_signatures()

    def _generate_av_signatures(self) -> Dict[str, np.ndarray]:
        """Generate simulated antivirus signatures"""
        signatures = {}
        signature_types = [
            'file_hash', 'behavior_pattern', 'network_signature',
            'memory_pattern', 'registry_modification', 'process_injection',
            'api_calls', 'string_patterns', 'entropy_analysis', 'timing_analysis'
        ]

        for sig_type in signature_types:
            signatures[sig_type] = np.random.rand(10)  # 10-dimensional signature

        return signatures

    def reset(self) -> np.ndarray:
        """Reset environment to initial state"""
        self.current_step = 0
        self.done = False
        self.state = np.random.rand(self.state_dim) * 0.1  # Start with low detection probability
        return self.state.copy()

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict]:
        """Execute action and return next state, reward, done, info"""
        self.current_step += 1

        # Decode action into evasion strategies
        evasion_vector = self._action_to_evasion(action)

        # Calculate detection probability
        detection_prob = self._calculate_detection_probability(evasion_vector)

        # Update state based on action
        self.state = self._update_state(evasion_vector, detection_prob)

        # Calculate reward
        reward = self._calculate_reward(detection_prob)

        # Check if episode is done
        if self.current_step >= self.max_steps or detection_prob > 0.9:
            self.done = True

        info = {
            'detection_probability': detection_prob,
            'evasion_success': detection_prob < self.detection_threshold,
            'step': self.current_step
        }

        return self.state.copy(), reward, self.done, info

    def _action_to_evasion(self, action: int) -> np.ndarray:
        """Convert discrete action to continuous evasion strategy vector"""
        # Map action to different evasion techniques
        evasion_techniques = {
            0: 'code_obfuscation',
            1: 'timing_variation',
            2: 'memory_hiding',
            3: 'anti_debugging',
            4: 'signature_morphing',
            5: 'behavior_mimicry',
            6: 'network_obfuscation',
            7: 'persistence_techniques',
            8: 'anti_forensic',
            9: 'adaptive_execution'
        }

        technique = evasion_techniques.get(action, 'code_obfuscation')
        evasion_vector = np.zeros(10)

        # Set evasion strength based on technique
        technique_index = list(evasion_techniques.keys())[list(evasion_techniques.values()).index(technique)]
        evasion_vector[technique_index] = np.random.uniform(0.5, 1.0)

        return evasion_vector

    def _calculate_detection_probability(self, evasion_vector: np.ndarray) -> float:
        """Calculate probability of detection based on evasion strategies"""
        base_detection = 0.8  # High base detection without evasion

        # Calculate evasion effectiveness
        evasion_effectiveness = np.dot(evasion_vector, np.random.rand(10))

        # Apply diminishing returns
        evasion_effectiveness = 1 - np.exp(-evasion_effectiveness)

        detection_prob = base_detection * (1 - evasion_effectiveness)

        # Add some randomness
        detection_prob += np.random.normal(0, 0.05)
        detection_prob = np.clip(detection_prob, 0.0, 1.0)

        return detection_prob

    def _update_state(self, evasion_vector: np.ndarray, detection_prob: float) -> np.ndarray:
        """Update environment state based on actions and detection"""
        # State includes: detection_history, evasion_history, system_state, etc.
        new_state = self.state.copy()

        # Update detection history (first 5 elements)
        new_state[0:4] = new_state[1:5]
        new_state[4] = detection_prob

        # Update evasion history (next 5 elements)
        new_state[5:9] = new_state[6:10]
        new_state[9] = np.mean(evasion_vector)

        # Update system state (remaining elements)
        for i in range(10, self.state_dim):
            # Simulate changing system conditions
            new_state[i] += np.random.normal(0, 0.01)
            new_state[i] = np.clip(new_state[i], 0.0, 1.0)

        return new_state

    def _calculate_reward(self, detection_prob: float) -> float:
        """Calculate reward based on detection probability and survival"""
        reward = 0.0

        if detection_prob < self.detection_threshold:
            reward += self.evasion_reward
        else:
            reward += self.detection_penalty

        # Small penalty for each step to encourage efficiency
        reward += self.step_penalty

        # Bonus for long survival
        if self.current_step > 100:
            reward += 0.5

        return reward


class DQNAgent(nn.Module):
    """
    Deep Q-Network Agent for Malware Evasion
    """

    def __init__(self, state_dim: int, action_dim: int, hidden_dim: int = 128):
        super(DQNAgent, self).__init__()

        self.network = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim)
        )

        self.target_network = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim)
        )

        # Copy weights to target network
        self.update_target_network()

    def forward(self, state: torch.Tensor) -> torch.Tensor:
        return self.network(state)

    def update_target_network(self):
        """Update target network weights"""
        self.target_network.load_state_dict(self.network.state_dict())


class ReplayBuffer:
    """
    Experience Replay Buffer for DQN training
    """

    def __init__(self, capacity: int = 10000):
        self.buffer = deque(maxlen=capacity)

    def push(self, state: np.ndarray, action: int, reward: float,
             next_state: np.ndarray, done: bool):
        """Add experience to buffer"""
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size: int) -> Tuple:
        """Sample batch of experiences"""
        batch = random.sample(self.buffer, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        return (np.array(states), np.array(actions), np.array(rewards),
                np.array(next_states), np.array(dones))

    def __len__(self) -> int:
        return len(self.buffer)


class ReinforcementLearningTrainer:
    """
    Trainer for Reinforcement Learning based malware evasion
    """

    def __init__(self, state_dim: int = 20, action_dim: int = 10,
                 hidden_dim: int = 128, lr: float = 1e-3, gamma: float = 0.99,
                 epsilon_start: float = 1.0, epsilon_end: float = 0.01,
                 epsilon_decay: float = 0.995, buffer_capacity: int = 10000,
                 batch_size: int = 64, target_update_freq: int = 100):

        self.state_dim = state_dim
        self.action_dim = action_dim

        # Neural networks
        self.policy_net = DQNAgent(state_dim, action_dim, hidden_dim)
        self.target_net = DQNAgent(state_dim, action_dim, hidden_dim)
        self.target_net.update_target_network()

        # Optimizer
        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=lr)

        # Hyperparameters
        self.gamma = gamma
        self.epsilon = epsilon_start
        self.epsilon_end = epsilon_end
        self.epsilon_decay = epsilon_decay
        self.batch_size = batch_size
        self.target_update_freq = target_update_freq

        # Replay buffer
        self.replay_buffer = ReplayBuffer(buffer_capacity)

        # Environment
        self.env = MalwareEnvironment(state_dim, action_dim)

        # Training stats
        self.episode_rewards = []
        self.detection_rates = []

        logger.info("🧠 RL Trainer initialized with DQN agent")

    def select_action(self, state: np.ndarray) -> int:
        """Select action using epsilon-greedy policy"""
        if random.random() < self.epsilon:
            return random.randint(0, self.action_dim - 1)
        else:
            with torch.no_grad():
                state_tensor = torch.FloatTensor(state).unsqueeze(0)
                q_values = self.policy_net(state_tensor)
                return q_values.argmax().item()

    def train_step(self) -> Optional[float]:
        """Perform one training step"""
        if len(self.replay_buffer) < self.batch_size:
            return None

        # Sample batch
        states, actions, rewards, next_states, dones = self.replay_buffer.sample(self.batch_size)

        # Convert to tensors
        states = torch.FloatTensor(states)
        actions = torch.LongTensor(actions)
        rewards = torch.FloatTensor(rewards)
        next_states = torch.FloatTensor(next_states)
        dones = torch.FloatTensor(dones)

        # Current Q values
        current_q = self.policy_net(states).gather(1, actions.unsqueeze(1)).squeeze()

        # Target Q values
        with torch.no_grad():
            next_q = self.target_net(next_states).max(1)[0]
            target_q = rewards + self.gamma * next_q * (1 - dones)

        # Compute loss
        loss = nn.MSELoss()(current_q, target_q)

        # Optimize
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        return loss.item()

    def train_episode(self) -> Tuple[float, float]:
        """Train for one episode"""
        state = self.env.reset()
        total_reward = 0.0
        detection_probs = []

        done = False
        while not done:
            # Select and execute action
            action = self.select_action(state)
            next_state, reward, done, info = self.env.step(action)

            # Store experience
            self.replay_buffer.push(state, action, reward, next_state, done)

            # Train
            loss = self.train_step()

            # Update state
            state = next_state
            total_reward += reward
            detection_probs.append(info['detection_probability'])

        # Update target network
        if len(self.episode_rewards) % self.target_update_freq == 0:
            self.target_net.update_target_network()

        # Decay epsilon
        self.epsilon = max(self.epsilon_end, self.epsilon * self.epsilon_decay)

        avg_detection = np.mean(detection_probs)
        return total_reward, avg_detection

    def train(self, num_episodes: int = 1000, log_freq: int = 100):
        """Train the RL agent"""
        logger.info(f"🚀 Starting RL training for {num_episodes} episodes")

        for episode in range(num_episodes):
            reward, detection_rate = self.train_episode()

            self.episode_rewards.append(reward)
            self.detection_rates.append(detection_rate)

            if (episode + 1) % log_freq == 0:
                avg_reward = np.mean(self.episode_rewards[-log_freq:])
                avg_detection = np.mean(self.detection_rates[-log_freq:])
                logger.info(f"Episode {episode+1:4d} | Avg Reward: {avg_reward:.2f} | "
                          f"Avg Detection: {avg_detection:.3f} | Epsilon: {self.epsilon:.3f}")

        logger.info("✅ RL training completed!")

    def save_model(self, filepath: str):
        """Save trained model"""
        torch.save({
            'policy_net': self.policy_net.state_dict(),
            'target_net': self.target_net.state_dict(),
            'epsilon': self.epsilon,
            'episode_rewards': self.episode_rewards,
            'detection_rates': self.detection_rates
        }, filepath)
        logger.info(f"💾 RL model saved to {filepath}")

    def load_model(self, filepath: str):
        """Load trained model"""
        checkpoint = torch.load(filepath)
        self.policy_net.load_state_dict(checkpoint['policy_net'])
        self.target_net.load_state_dict(checkpoint['target_net'])
        self.epsilon = checkpoint['epsilon']
        self.episode_rewards = checkpoint['episode_rewards']
        self.detection_rates = checkpoint['detection_rates']
        logger.info(f"📂 RL model loaded from {filepath}")

    def get_evasion_strategy(self, state: np.ndarray) -> Dict:
        """Get optimal evasion strategy for given state"""
        with torch.no_grad():
            state_tensor = torch.FloatTensor(state).unsqueeze(0)
            q_values = self.policy_net(state_tensor)
            action = q_values.argmax().item()

        evasion_techniques = [
            'code_obfuscation', 'timing_variation', 'memory_hiding',
            'anti_debugging', 'signature_morphing', 'behavior_mimicry',
            'network_obfuscation', 'persistence_techniques', 'anti_forensic',
            'adaptive_execution'
        ]

        return {
            'action': action,
            'technique': evasion_techniques[action],
            'confidence': q_values[0][action].item()
        }


def create_rl_evasion_system():
    """Create and train RL-based evasion system"""
    trainer = ReinforcementLearningTrainer()

    # Train the agent
    trainer.train(num_episodes=500, log_freq=50)

    # Save the trained model
    trainer.save_model('models/rl_evasion_agent.pth')

    return trainer


if __name__ == "__main__":
    # Create and train RL evasion system
    rl_trainer = create_rl_evasion_system()

    # Demonstrate evasion strategy
    test_state = np.random.rand(20)
    strategy = rl_trainer.get_evasion_strategy(test_state)

    print("🛡️ RL-Based Malware Evasion System")
    print("=" * 40)
    print(f"Optimal Evasion Technique: {strategy['technique']}")
    print(f"Confidence Score: {strategy['confidence']:.3f}")
    print("✅ RL Evasion system ready for integration!")