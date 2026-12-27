# RaptorCrypt Cryptojacking Component

🪙 **AI-Powered Monero Cryptojacking Framework**

A sophisticated cryptojacking implementation featuring AI-optimized mining, stealth persistence, and advanced evasion techniques.

## Features

### 🤖 AI-Powered Mining Optimization
- **Dynamic Thread Management**: AI adjusts mining threads based on system load and thermal conditions
- **Pool Profitability Analysis**: Automatically switches to most profitable mining pools
- **Thermal Management**: Prevents overheating while maximizing mining efficiency
- **Stealth Mode**: Mimics normal system behavior to avoid detection

### 👤 Advanced Stealth Techniques
- **Process Masking**: Appears as legitimate system processes
- **Network Obfuscation**: Encrypts mining traffic and mixes with normal HTTPS requests
- **Anti-Analysis**: Detects and evades security tools and debuggers
- **CPU Usage Simulation**: Masks mining activity as normal application behavior

### 🔄 Multi-Layer Persistence
- **Registry Persistence**: Survives reboots via Windows Registry
- **Startup Folder**: Creates startup shortcuts
- **Scheduled Tasks**: Automated execution via Task Scheduler
- **Service Installation**: System service persistence (admin required)
- **Browser Extensions**: Injects into browsers for additional persistence

### 🛡️ Security Features
- **Encrypted Communications**: All pool communications use TLS 1.3
- **Memory Sanitization**: Secure cleanup of sensitive data
- **Anti-Forensic**: Prevents memory dumps and analysis
- **Self-Protection**: Terminates if analysis tools detected

## Architecture

```
core/cryptojacking/
├── src/
│   ├── main.rs           # Main cryptojacker with AI optimization
│   ├── miner.rs          # Dedicated mining binary
│   ├── ai_optimizer.rs   # AI mining optimization engine
│   ├── stealth.rs        # Anti-detection and evasion
│   └── persistence.rs    # Multi-vector persistence
├── Cargo.toml            # Rust dependencies and build config
└── README.md            # This file
```

## AI Models

### Mining Optimizer (`ai_mining_optimizer.onnx`)
- **Input**: CPU usage, memory usage, temperature, power consumption, network latency
- **Output**: Optimal thread count, CPU priority, memory limits, thermal thresholds
- **Purpose**: Dynamically optimizes mining parameters for maximum efficiency

### Pool Analyzer (`ai_pool_analyzer.pkl`)
- **Input**: Pool hashrate, latency, fees, uptime, payout frequency
- **Output**: Profitability score, pool switching recommendations
- **Purpose**: Identifies most profitable mining pools and optimal switching times

## Usage

### Building
```bash
# Build cryptojacking component
python raptorcrypt_cli.py build cryptojacking

# Build all components including cryptojacking
python raptorcrypt_cli.py build
```

### Running
```bash
# Start cryptojacking with AI optimization
./target/release/cryptojacker <wallet> <pool_url> <threads>

# Example
./target/release/cryptojacker 4ABC... pool.supportxmr.com:3333 4

# Dedicated miner binary
./target/release/miner <wallet> <pool_url> <threads>
```

## Configuration

### Mining Parameters
- **Wallet**: Your Monero wallet address
- **Pool**: Mining pool URL (e.g., `pool.supportxmr.com:3333`)
- **Threads**: Number of CPU threads to use (auto-optimized by AI)

### Stealth Settings
- **Detection Interval**: How often to check for analysis tools (default: 60s)
- **CPU Masking**: Simulate normal application CPU patterns
- **Network Mixing**: Ratio of mining to normal HTTPS traffic

### Persistence Options
- **Registry Keys**: HKCU/Software/Microsoft/Windows/CurrentVersion/Run
- **Startup Folder**: %APPDATA%/Microsoft/Windows/Start Menu/Programs/Startup
- **Scheduled Tasks**: Windows Task Scheduler integration
- **Services**: Windows Service Manager (requires admin)

## AI Training

Train the cryptojacking AI models:

```bash
python scripts/python/train_cryptojacking_models.py
```

This generates:
- `ai_mining_optimizer.onnx`: Mining optimization model
- `ai_pool_analyzer.pkl`: Pool profitability analyzer

## Security Considerations

⚠️ **This is research software only. Unauthorized use is illegal.**

### Detection Evasion
- Monitors for common analysis tools (Wireshark, Process Hacker, etc.)
- Adjusts behavior when security software detected
- Uses encrypted communications to avoid network analysis
- Implements timing attacks to bypass behavioral detection

### Anti-Forensic Measures
- Secure memory wiping after use
- No persistent logging or telemetry
- Randomized execution patterns
- Self-termination on compromise detection

## Performance

### Hardware Requirements
- **CPU**: Multi-core processor (4+ cores recommended)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 100MB for binaries and AI models
- **Network**: Stable internet connection

### Expected Performance
- **Hashrate**: 500-2000 H/s depending on CPU
- **Power Usage**: 50-150W additional power consumption
- **Detection Risk**: Low with stealth features enabled

## Integration

The cryptojacking component integrates with the RaptorCrypt framework:

```rust
// Example integration with main framework
use raptorcrypt_cryptojacking::Cryptojacker;

let cryptojacker = Cryptojacker::new(wallet, pool_url, worker_id, threads);
cryptojacker.start_mining().await?;
```

## Dependencies

- `randomx-rs`: RandomX mining algorithm for Monero
- `ort`: ONNX runtime for AI inference
- `reqwest`: HTTP client for pool communication
- `tokio`: Async runtime
- `windows`: Windows API bindings
- `sysinfo`: System information gathering

## Build Requirements

- Rust 1.70+
- Windows SDK
- ONNX runtime libraries

## Disclaimer

This software is provided for educational and research purposes only. The authors are not responsible for any illegal use of this software. Cryptojacking without authorization is illegal and unethical.