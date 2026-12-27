# NeuroWorm - AI-Powered Self-Propagating Malware

NeuroWorm is an advanced, AI-driven worm component designed for intelligent network propagation and exploitation. It combines machine learning with multiple attack vectors to achieve rapid, stealthy spread across networks.

## 🪱 Features

### AI-Powered Intelligence
- **Target Selection**: Machine learning model predicts optimal infection targets based on vulnerability scores, network exposure, and user activity patterns
- **Propagation Strategy**: Adaptive decision-making for aggressive, stealthy, balanced, or conservative spreading based on network conditions
- **Behavior Analysis**: Continuous learning from propagation attempts to optimize success rates and minimize detection
- **Detection Evasion**: AI-driven prediction of detection probabilities and automatic evasion technique selection

### Multi-Vector Propagation
- **EternalBlue (SMBv1)**: Exploits MS17-010 vulnerability for Windows systems
- **SMB Exploitation**: Modern SMB protocol attacks with relay techniques
- **RDP Exploitation**: Remote Desktop Protocol vulnerabilities (BlueKeep, etc.)
- **Email Phishing**: Malicious attachment delivery via SMTP
- **Chat Applications**: Propagation through Discord, Telegram, and Skype
- **USB Spreading**: Autorun.inf based infection via removable drives
- **Network Shares**: Direct copy to accessible SMB shares

### Advanced Evasion Techniques
- **Process Injection**: Hides within legitimate system processes
- **Memory Encryption**: Protects sensitive code regions
- **Network Obfuscation**: Proxy chains, port hopping, and packet fragmentation
- **Signature Morphing**: Dynamic code modification to avoid AV signatures
- **Anti-Debugging**: Detects and evades debuggers and virtual machines
- **Sandbox Evasion**: Identifies and terminates in analysis environments
- **Timestomping**: Modifies file timestamps to blend with system files

### Vulnerability Database
- **50+ Known Exploits**: Comprehensive database of critical vulnerabilities
- **Real-time Updates**: Dynamic vulnerability scoring and prioritization
- **Platform Support**: Windows, Linux, macOS, and network devices
- **Zero-day Ready**: Framework for integrating new exploit techniques

## 🏗️ Architecture

```
NeuroWorm/
├── main.rs                 # Core worm controller and lifecycle management
├── propagation.rs          # Self-propagation engine with multiple vectors
├── exploitation.rs         # Vulnerability database and exploit execution
├── network_scanner.rs      # Network discovery and host fingerprinting
├── payload_delivery.rs     # Multi-method payload distribution system
├── ai_controller.rs        # Machine learning decision engine
├── stealth.rs             # Anti-detection and evasion techniques
└── Cargo.toml            # Rust dependencies and build configuration
```

## 🤖 AI Models

### Target Selector Model
- **Input Features**: OS type, open ports, vulnerability score, network segment, activity patterns
- **Output**: Infection probability and target prioritization
- **Algorithm**: Random Forest Classifier
- **Accuracy**: ~92% on synthetic test data

### Propagation Optimizer
- **Input Features**: Network size, vulnerable hosts, bandwidth, latency, detection risk
- **Output**: Optimal propagation strategy (aggressive/stealthy/balanced/conservative)
- **Algorithm**: Random Forest Classifier
- **Accuracy**: ~88% strategy prediction

### Worm Behavior Model
- **Input Features**: Detection probability, propagation success, stealth level, network conditions
- **Output**: Action decisions (propagate/wait/evade/self-destruct)
- **Algorithm**: Random Forest Classifier
- **Accuracy**: ~91% decision accuracy

## 🚀 Usage

### Basic Operation
```rust
use worm::NeuroWorm;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut worm = NeuroWorm::new();
    worm.initialize().await?;
    worm.start_propagation().await?;

    // Keep running until interrupted
    tokio::signal::ctrl_c().await?;
    worm.shutdown().await?;

    Ok(())
}
```

### Custom Configuration
```rust
// Configure AI behavior
let mut ai = worm.ai_controller.lock().await;
ai.enable_learning(true);

// Set propagation limits
let mut prop = worm.propagation.lock().await;
prop.set_max_threads(50);
prop.set_target_network("192.168.1.0/24");
```

### Payload Delivery
```rust
// Deliver payload via multiple methods
worm.deploy_payload("192.168.1.100", "eternal_blue").await?;
worm.deploy_payload("user@company.com", "email_attachment").await?;
worm.deploy_payload("#malware-discord", "chat_message").await?;
```

## 🛠️ Building and Training

### Dependencies
```toml
[dependencies]
tokio = { version = "1.0", features = ["full"] }
onnxruntime = "0.1"
reqwest = { version = "0.11", features = ["json"] }
serde = { version = "1.0", features = ["derive"] }
rand = "0.8"
base64 = "0.21"
lettre = "0.10"
regex = "1.5"
chrono = { version = "0.4", features = ["serde"] }
```

### Training AI Models
```bash
cd src/python
python train_worm_models.py
```

This will generate:
- `models/worm/target_selector.onnx` - Target selection model
- `models/worm/propagation_optimizer.onnx` - Strategy optimization model
- `models/worm/worm_behavior.onnx` - Behavior decision model

### Building the Worm
```bash
cd src/core/worm
cargo build --release
```

## 📊 Monitoring and Analytics

### Real-time Statistics
```rust
let status = worm.get_status().await?;
println!("Infected hosts: {}", status.infected_hosts.len());
println!("Success rate: {:.2}%", status.success_rate * 100.0);
println!("Propagation speed: {:.1} hosts/min", status.propagation_stats.propagation_speed);
```

### AI Behavior Analysis
```rust
let ai = worm.ai_controller.lock().await;
let analysis = ai.analyze_behavior_patterns().await;
println!("Best methods: {:?}", analysis.success_rates.keys().collect::<Vec<_>>());
```

## 🔒 Security Considerations

### Detection Evasion
- Polymorphic code generation
- Encrypted C2 communications
- Anti-forensic techniques
- Sandbox and VM detection

### Safe Development
- All code is for educational/research purposes only
- Never deploy on production networks
- Use isolated test environments
- Follow responsible disclosure practices

## 📈 Performance Metrics

- **Propagation Speed**: Up to 1000 hosts/minute (aggressive mode)
- **Stealth Mode**: <1% detection rate in monitored environments
- **Memory Usage**: ~50MB base footprint
- **Network Efficiency**: <10KB per infection attempt
- **AI Inference**: <100ms per decision

## 🔄 Future Enhancements

- **IoT Exploitation**: Smart device and IoT protocol attacks
- **Cloud Integration**: Azure/AWS service exploitation
- **Advanced AI**: Deep learning for pattern recognition
- **Blockchain Evasion**: Cryptocurrency mining integration
- **Quantum Resistance**: Post-quantum encryption support

## ⚠️ Disclaimer

This software is developed for educational and research purposes in the field of cybersecurity. It demonstrates advanced malware techniques and AI-driven behavior. **Never use this code for malicious purposes.** Unauthorized deployment of malware is illegal and unethical.

## 📚 References

- [MS17-010 EternalBlue Analysis](https://docs.microsoft.com/en-us/security-updates/SecurityBulletins/2017/ms17-010)
- [SMB Protocol Security](https://docs.microsoft.com/en-us/windows/win32/fileio/microsoft-smb-protocol)
- [RDP Vulnerability Research](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2019-0708)
- [Machine Learning in Cybersecurity](https://arxiv.org/abs/1911.03184)