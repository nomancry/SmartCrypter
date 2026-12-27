#!/bin/bash

# Ransomware-Attack Framework Build Script
# Builds all components in the correct order

echo "🦹‍♂️ Building Ransomware-Attack Framework..."
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."

    # Check Rust
    if ! command -v cargo &> /dev/null; then
        print_error "Rust/Cargo not found. Install from: https://rustup.rs/"
        exit 1
    fi

    # Check Zig
    if ! command -v zig &> /dev/null; then
        print_error "Zig not found. Install from: https://ziglang.org/download/"
        exit 1
    fi

    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python3 not found."
        exit 1
    fi

    print_status "Prerequisites OK"
}

# Build Rust projects
build_rust_projects() {
    print_status "Building Rust projects..."

    # Ransomware
    if [ -d "core/ransomware" ]; then
        print_status "Building Ransomware (CuCy-Crypt)..."
        cd core/ransomware
        if cargo build --release; then
            print_status "✓ Ransomware built successfully"
        else
            print_error "Failed to build Ransomware"
            exit 1
        fi
        cd ../..
    fi

    # Backdoor
    if [ -d "core/backdoor" ]; then
        print_status "Building Backdoor..."
        cd core/backdoor
        if cargo build --release; then
            print_status "✓ Backdoor built successfully"
        else
            print_error "Failed to build Backdoor"
            exit 1
        fi
        cd ../..
    fi

    # Botnet C2 Server
    if [ -d "core/botnet/core/c2_server" ]; then
        print_status "Building Botnet C2 Server..."
        cd core/botnet/core/c2_server
        if cargo build --release; then
            print_status "✓ C2 Server built successfully"
        else
            print_error "Failed to build C2 Server"
            exit 1
        fi
        cd ../../..
    fi
}

# Build Zig projects
build_zig_projects() {
    print_status "Building Zig projects..."

    # Bot Client
    if [ -d "core/botnet/core/bot_client" ]; then
        print_status "Building Bot Client..."
        cd core/botnet/core/bot_client
        if zig build-exe bot.zig -O ReleaseFast; then
            print_status "✓ Bot Client built successfully"
        else
            print_error "Failed to build Bot Client"
            exit 1
        fi
        cd ../../..
    fi
}

# Install Python dependencies
install_python_deps() {
    print_status "Installing Python dependencies..."

    if [ -f "scripts/python/requirements.txt" ]; then
        print_status "Installing Python packages..."
        if pip3 install -r scripts/python/requirements.txt; then
            print_status "✓ Python dependencies installed"
        else
            print_warning "Some Python packages may have failed to install"
        fi
    fi
}

# Verify builds
verify_builds() {
    print_status "Verifying builds..."

    # Check executables
    executables=(
        "core/ransomware/target/release/cucy-crypt"
        "core/backdoor/target/release/backdoor"
        "core/botnet/core/c2_server/target/release/c2_server"
        "core/botnet/core/bot_client/bot"
    )

    for exe in "${executables[@]}"; do
        if [ -f "$exe" ]; then
            print_status "✓ $exe exists"
        else
            print_warning "✗ $exe not found"
        fi
    done
}

# Main build process
main() {
    echo "Starting build process..."
    check_prerequisites
    build_rust_projects
    build_zig_projects
    install_python_deps
    verify_builds

    echo ""
    print_status "🎉 Build completed successfully!"
    echo ""
    echo "Run components with:"
    echo "  ./core/ransomware/target/release/cucy-crypt"
    echo "  ./core/backdoor/target/release/backdoor"
    echo "  ./core/botnet/core/c2_server/target/release/c2_server"
    echo "  ./core/botnet/core/bot_client/bot"
}

# Run main function
main "$@"