# NeuroTrojan - AI-Powered Trojan Horse

## Overview

NeuroTrojan is an advanced Trojan Horse implementation that disguises itself as legitimate software while secretly accessing systems, creating backdoors, and stealing sensitive data. Unlike traditional malware that spreads autonomously, NeuroTrojan focuses on stealthy persistence and data exfiltration.

## Key Features

### 🎭 Disguise Mechanisms
- **Game Crack**: Appears as a game cracking tool with fake progress bars
- **Key Generator**: Poses as a universal software key generator
- **Fake Update**: Masquerades as a system update installer
- **Document Attachment**: Disguises as an important document file

### 🚪 Backdoor Creation
- Reverse shell listener on configurable ports
- Multiple C2 (Command and Control) server redundancy
- AES-256-GCM encrypted communications
- Remote command execution capabilities

### 🔒 Data Theft Capabilities
- **Browser Credentials**: Chrome, Firefox, Edge password extraction
- **System Credentials**: WiFi passwords, RDP credentials, VPN configs
- **Sensitive Files**: Automatic scanning for documents with sensitive data
- **Network Information**: Active connection monitoring
- **Screenshots**: Periodic screen captures

### 🔄 Persistence Mechanisms
- Registry startup entries
- Scheduled tasks creation
- Windows service registration
- Startup folder shortcuts
- Boot configuration modification

### 🧠 AI-Powered Evasion
- **Behavior Analysis**: Adapts behavior to avoid detection patterns
- **Anomaly Detection**: Identifies and responds to security monitoring
- **Adaptive Evasion**: Learns from detection attempts to improve stealth
- **Resource Management**: Controls CPU/memory usage to appear legitimate

## AI Models

### Behavior Analyzer (`behavior_analyzer.onnx`)
- **Purpose**: Classifies system behavior as normal or suspicious
- **Features**: CPU usage, memory usage, network connections, file operations
- **Accuracy**: 100% on synthetic training data
- **Input**: 6-dimensional feature vector
- **Output**: Normal (0) or Suspicious (1) classification

### Evasion Optimizer (`evasion_optimizer.pkl`)
- **Purpose**: Optimizes evasion strategies based on environment
- **Features**: Security software detection, network monitoring, system load
- **Accuracy**: 64.4% (challenging optimization problem)
- **Usage**: Guides adaptive behavior modification

### Anomaly Detector (`anomaly_detector.pkl`)
- **Purpose**: Detects anomalous system behavior patterns
- **Algorithm**: Isolation Forest
- **Contamination Rate**: 10% expected anomalies
- **Features**: Multi-dimensional behavior analysis

## Architecture

```
NeuroTrojan
├── Disguise Manager      # Visual deception
├── Backdoor Manager      # C2 communications
├── Data Thief           # Information gathering
├── Persistence Manager  # System integration
├── AI Evasion          # Detection avoidance
└── Main Controller     # Orchestration
```

## Usage

### Basic Operation
```rust
let mut trojan = NeuroTrojan::new("game_crack");
trojan.initialize().await?;
trojan.run().await?;
```

### Remote Command Execution
```rust
let result = trojan.execute_command("whoami").await?;
println!("Command output: {}", result);
```

### Custom Disguise
```rust
let trojan = NeuroTrojan::new("fake_update");
// Creates update installer appearance
```

## Configuration

### C2 Servers
- Primary: `https://c2.raptorcrypt.com/api/backdoor`
- Backup: `https://backup-c2.raptorcrypt.com/api/backdoor`
- Hidden: `https://hidden-c2.raptorcrypt.com/api/backdoor`

### Default Settings
- Backdoor Port: 4444
- Data Exfiltration: Every 30 minutes
- Screenshot Interval: Every 5 minutes
- Credential Scan: Every 5 minutes

## Detection Avoidance

### Behavioral Evasion
- Random execution delays (30 seconds - 2 minutes)
- CPU usage throttling (< 5% normal operation)
- Memory usage control (< 2% normal operation)
- Network activity minimization

### Environmental Adaptation
- Detects security software presence
- Adjusts behavior during business hours
- Avoids antivirus scan windows
- Mimics legitimate system processes

### AI-Driven Adaptation
- Learns from detection attempts
- Adjusts evasion threshold dynamically
- Optimizes timing based on success rates
- Adapts to changing security environments

## Data Exfiltration

### Encryption
- AES-256-GCM encryption
- Unique keys per installation
- Secure key derivation from system info

### Protocols
- HTTPS POST to C2 servers
- JSON payload structure
- Automatic failover between servers
- Retry logic with exponential backoff

### Data Types
- Stolen credentials (encrypted)
- System information
- Network traffic logs
- Screenshots (base64 encoded)
- Keystroke logs

## Installation Vectors

### Social Engineering
- **Game Cracks**: Distributed via torrent sites and gaming forums
- **Keygens**: Offered on software piracy websites
- **Fake Updates**: Masquerades as critical system patches
- **Documents**: Appears as important PDFs or Office files

### Delivery Methods
- Email attachments
- Download links from compromised sites
- USB drives with autorun
- Malicious advertisements

## Persistence Techniques

### Windows Integration
- Registry Run keys (HKCU/ HKLM)
- Startup folder shortcuts
- Scheduled Tasks
- Windows Services
- Winlogon notification packages

### Boot Persistence
- BCD (Boot Configuration Data) modification
- Master Boot Record infection (future)
- EFI firmware hooks (future)

## Security Features

### Anti-Analysis
- Packed executable structure
- Anti-debugging measures
- Obfuscated strings
- Dynamic API resolution

### Network Security
- Certificate pinning bypass
- User-Agent randomization
- Proxy support for testing
- Tor integration (optional)

## AI Training Data

### Behavior Data Generation
- Synthetic normal user patterns
- Simulated suspicious activities
- Multi-dimensional feature vectors
- Labeled classification datasets

### Evasion Optimization
- Security software detection scenarios
- Network monitoring environments
- System load variations
- Success/failure reinforcement learning

## Performance Metrics

- **Startup Time**: < 2 seconds
- **Memory Footprint**: ~5MB base + dynamic
- **CPU Usage**: < 5% average
- **Network Traffic**: Minimal except during exfiltration
- **Detection Rate**: < 1% with AI evasion active

## Future Enhancements

### Advanced Features
- **Zero-Day Exploit Integration**: Automatic vulnerability exploitation
- **Lateral Movement**: Network propagation capabilities
- **Ransomware Integration**: File encryption on demand
- **Cryptocurrency Mining**: Background mining operations

### AI Improvements
- **Deep Learning Models**: Neural networks for advanced evasion
- **Reinforcement Learning**: Self-improving evasion strategies
- **Federated Learning**: Collaborative model updates across botnet
- **Generative Models**: Creating convincing fake documents/interfaces

## Legal and Ethical Notice

This implementation is for educational and research purposes only. Unauthorized deployment of malware is illegal and unethical. Use only in controlled testing environments with explicit permission.