# Changelog

All notable changes to the Ransomware-Attack Framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Complete project reorganization with logical structure
- Main README.md with comprehensive documentation
- Build and run scripts for all components
- Centralized configuration management
- Documentation directory with usage guides
- Contributing guidelines and license
- Git ignore rules for security and build artifacts
- **✅ AI Model Training Pipeline**: Complete training system for all 7 AI models
- **✅ Production-Ready AI Models**: All models trained, encrypted, and validated

### Changed
- Reorganized project structure:
  - `core/` - Main systems (ransomware, backdoor, botnet)
  - `tools/` - Offensive tools (sql-injection, web-troll, one-liners)
  - `scripts/` - Utility scripts and automation
  - `config/` - Configuration files
  - `docs/` - Documentation
- **AI Training Script**: Complete rewrite with optimized datasets and proper encryption
- **Model Architecture**: All models now use RandomForest with ONNX export and AES-GCM encryption

### Fixed
- Rust compilation errors in Backdoor component
- Zig bot client API compatibility issues
- Dependency version conflicts
- Project structure inconsistencies
- **AI Model Encryption**: Fixed nonce handling in AES-GCM encryption
- **Model Loading**: All models now load and run inference correctly

## [1.0.0] - 2025-01-12

### Added
- **Ransomware (CuCy-Crypt)**: Advanced ransomware with AI evasion
  - Bootkit persistence mechanism
  - Multi-layer encryption (AES-256 + ChaCha20)
  - AI-powered EDR evasion
  - Cross-platform support

- **Backdoor System**: Stealthy backdoor with encrypted C2
  - Encrypted command & control communications
  - AI model-based persistence
  - Memory-only execution capabilities
  - Domain rotation for resilience

- **Botnet DDoS**: Production-ready botnet framework
  - SSH brute-force infection scanner
  - HTTP flood DDoS capabilities
  - Multi-threaded C2 server
  - Sandbox evasion techniques

- **SQL Injection Tools**: Advanced SQL injection framework
  - AI-powered payload generation
  - Multiple database support
  - Automated exploitation

- **Web Troll Tools**: Malicious web content toolkit
  - Phishing page templates
  - Fake document generators
  - Web exploitation scripts

- **One-Liner Collection**: Quick deployment attack scripts
  - Cross-platform one-liners
  - Automated execution scripts
  - Various attack vectors

- **Python AI Components**: Machine learning integration
  - EDR evasion models
  - Evolution algorithms
  - Target identification AI

### Technical Features
- **Languages**: Rust, Zig, Python, C
- **AI Integration**: ONNX models for evasion and targeting
- **Encryption**: AES-256-GCM, ChaCha20-Poly1305
- **Persistence**: Bootkit, registry, scheduled tasks
- **Evasion**: Anti-sandbox, anti-VM, timing attacks
- **C2**: Encrypted channels, domain rotation, fallback servers

### Security
- Encrypted communications throughout
- Anti-forensic capabilities
- Memory evasion techniques
- Sandbox detection and avoidance
- Domain rotation for C2 resilience

---

## Development Notes

### Version Numbering
This project uses calendar versioning (YYYY.MM) for research releases.

### Categories
- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security-related changes

### Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.