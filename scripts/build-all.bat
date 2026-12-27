@echo off
REM Ransomware-Attack Framework Build Script (Windows)
REM Builds all components in the correct order

echo 🦹‍♂️ Building Ransomware-Attack Framework...
echo ===========================================

REM Check prerequisites
echo [INFO] Checking prerequisites...

where cargo >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Rust/Cargo not found. Install from: https://rustup.rs/
    exit /b 1
)

where zig >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Zig not found. Install from: https://ziglang.org/download/
    exit /b 1
)

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python3 not found.
    exit /b 1
)

echo [INFO] Prerequisites OK

REM Build Rust projects
echo [INFO] Building Rust projects...

if exist "core\ransomware" (
    echo [INFO] Building Ransomware (CuCy-Crypt)...
    cd core\ransomware
    cargo build --release
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to build Ransomware
        exit /b 1
    )
    echo [INFO] ✓ Ransomware built successfully
    cd ..\..
)

if exist "core\backdoor" (
    echo [INFO] Building Backdoor...
    cd core\backdoor
    cargo build --release
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to build Backdoor
        exit /b 1
    )
    echo [INFO] ✓ Backdoor built successfully
    cd ..\..
)

if exist "core\botnet\core\c2_server" (
    echo [INFO] Building Botnet C2 Server...
    cd core\botnet\core\c2_server
    cargo build --release
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to build C2 Server
        exit /b 1
    )
    echo [INFO] ✓ C2 Server built successfully
    cd ..\..\..
)

REM Build Zig projects
echo [INFO] Building Zig projects...

if exist "core\botnet\core\bot_client" (
    echo [INFO] Building Bot Client...
    cd core\botnet\core\bot_client
    zig build-exe bot.zig -O ReleaseFast
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to build Bot Client
        exit /b 1
    )
    echo [INFO] ✓ Bot Client built successfully
    cd ..\..\..
)

REM Install Python dependencies
echo [INFO] Installing Python dependencies...

if exist "scripts\python\requirements.txt" (
    echo [INFO] Installing Python packages...
    pip install -r scripts\python\requirements.txt
    if %errorlevel% neq 0 (
        echo [WARN] Some Python packages may have failed to install
    ) else (
        echo [INFO] ✓ Python dependencies installed
    )
)

REM Verify builds
echo [INFO] Verifying builds...

set "executables=core\ransomware\target\release\cucy-crypt.exe core\backdoor\target\release\backdoor.exe core\botnet\core\c2_server\target\release\c2_server.exe core\botnet\core\bot_client\bot.exe"

for %%e in (%executables%) do (
    if exist "%%e" (
        echo [INFO] ✓ %%e exists
    ) else (
        echo [WARN] ✗ %%e not found
    )
)

echo.
echo [INFO] 🎉 Build completed successfully!
echo.
echo Run components with:
echo   .\core\ransomware\target\release\cucy-crypt.exe
echo   .\core\backdoor\target\release\backdoor.exe
echo   .\core\botnet\core\c2_server\target\release\c2_server.exe
echo   .\core\botnet\core\bot_client\bot.exe

pause