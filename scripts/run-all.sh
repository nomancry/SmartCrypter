#!/bin/bash

# Ransomware-Attack Framework Run Script
# Runs all components with proper configuration

echo "🦹‍♂️ Starting Ransomware-Attack Framework..."
echo "==========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

print_command() {
    echo -e "${BLUE}[CMD]${NC} $1"
}

# Check if executables exist
check_executables() {
    print_status "Checking executables..."

    executables=(
        "core/ransomware/target/release/cucy-crypt"
        "core/backdoor/target/release/backdoor"
        "core/botnet/core/c2_server/target/release/c2_server"
        "core/botnet/core/bot_client/bot"
    )

    missing=0
    for exe in "${executables[@]}"; do
        if [ ! -f "$exe" ]; then
            print_error "Missing: $exe"
            missing=$((missing + 1))
        fi
    done

    if [ $missing -gt 0 ]; then
        print_error "Run './scripts/build-all.sh' first to build all components"
        exit 1
    fi

    print_status "All executables found"
}

# Run Ransomware Demo
run_ransomware() {
    if [ -f "core/ransomware/target/release/cucy-crypt" ]; then
        print_status "Starting Ransomware Demo..."
        print_command "cd core/ransomware && ./target/release/cucy-crypt --demo"
        cd core/ransomware
        timeout 10s ./target/release/cucy-crypt --demo 2>/dev/null || true
        cd ../..
        echo ""
    fi
}

# Run Backdoor Demo
run_backdoor() {
    if [ -f "core/backdoor/target/release/backdoor" ]; then
        print_status "Starting Backdoor Demo..."
        print_command "cd core/backdoor && ./target/release/backdoor --demo"
        cd core/backdoor
        timeout 10s ./target/release/backdoor --demo 2>/dev/null || true
        cd ../..
        echo ""
    fi
}

# Run C2 Server
run_c2_server() {
    if [ -f "core/botnet/core/c2_server/target/release/c2_server" ]; then
        print_status "Starting C2 Server..."
        print_command "cd core/botnet/core/c2_server && ./target/release/c2_server --port 8080"
        cd core/botnet/core/c2_server
        timeout 15s ./target/release/c2_server --port 8080 2>/dev/null &
        SERVER_PID=$!
        cd ../../..
        sleep 2
        print_status "C2 Server started (PID: $SERVER_PID)"
        echo ""
    fi
}

# Run Bot Client Demo
run_bot_client() {
    if [ -f "core/botnet/core/bot_client/bot" ]; then
        print_status "Starting Bot Client Demo..."
        print_command "cd core/botnet/core/bot_client && ./bot --demo"
        cd core/botnet/core/bot_client
        timeout 10s ./bot --demo 2>/dev/null || true
        cd ../../..
        echo ""
    fi
}

# Run Scanner Demo
run_scanner() {
    if [ -f "core/botnet/core/scanner/brute.py" ]; then
        print_status "Running Scanner Demo..."
        print_command "cd core/botnet/core/scanner && python3 brute.py --demo"
        cd core/botnet/core/scanner
        timeout 10s python3 brute.py --demo 2>/dev/null || true
        cd ../../..
        echo ""
    fi
}

# Show menu
show_menu() {
    echo "Select component to run:"
    echo "1) Ransomware Demo"
    echo "2) Backdoor Demo"
    echo "3) C2 Server"
    echo "4) Bot Client Demo"
    echo "5) Scanner Demo"
    echo "6) Run All Demos"
    echo "7) Exit"
    echo ""
    read -p "Choice (1-7): " choice
    echo ""
}

# Run all demos
run_all_demos() {
    print_status "Running all demos..."
    run_ransomware
    run_backdoor
    run_c2_server
    run_bot_client
    run_scanner
    print_status "All demos completed"
}

# Main menu loop
main() {
    check_executables

    while true; do
        show_menu

        case $choice in
            1)
                run_ransomware
                ;;
            2)
                run_backdoor
                ;;
            3)
                run_c2_server
                ;;
            4)
                run_bot_client
                ;;
            5)
                run_scanner
                ;;
            6)
                run_all_demos
                ;;
            7)
                print_status "Exiting..."
                exit 0
                ;;
            *)
                print_error "Invalid choice"
                ;;
        esac
        echo ""
        read -p "Press Enter to continue..."
        clear
    done
}

# Run main function
main "$@"