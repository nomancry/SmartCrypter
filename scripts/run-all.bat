@echo off
REM Ransomware-Attack Framework Run Script (Windows)
REM Runs all components with proper configuration

echo 🦹‍♂️ Starting Ransomware-Attack Framework...
echo ============================================

REM Check if executables exist
echo [INFO] Checking executables...

set "executables=core\ransomware\target\release\cucy-crypt.exe core\backdoor\target\release\backdoor.exe core\botnet\core\c2_server\target\release\c2_server.exe core\botnet\core\bot_client\bot.exe"

set "missing=0"
for %%e in (%executables%) do (
    if not exist "%%e" (
        echo [ERROR] Missing: %%e
        set /a "missing+=1"
    )
)

if %missing% gtr 0 (
    echo [ERROR] Run '.\scripts\build-all.bat' first to build all components
    pause
    exit /b 1
)

echo [INFO] All executables found

:main_menu
cls
echo Select component to run:
echo 1) Ransomware Demo
echo 2) Backdoor Demo
echo 3) C2 Server
echo 4) Bot Client Demo
echo 5) Scanner Demo
echo 6) Run All Demos
echo 7) Exit
echo.
set /p choice="Choice (1-7): "
echo.

if "%choice%"=="1" goto run_ransomware
if "%choice%"=="2" goto run_backdoor
if "%choice%"=="3" goto run_c2_server
if "%choice%"=="4" goto run_bot_client
if "%choice%"=="5" goto run_scanner
if "%choice%"=="6" goto run_all_demos
if "%choice%"=="7" goto exit_script

echo [ERROR] Invalid choice
pause
goto main_menu

:run_ransomware
if exist "core\ransomware\target\release\cucy-crypt.exe" (
    echo [INFO] Starting Ransomware Demo...
    echo [CMD] cd core\ransomware ^&^& .\target\release\cucy-crypt.exe --demo
    cd core\ransomware
    timeout /t 10 /nobreak >nul 2>&1
    REM .\target\release\cucy-crypt.exe --demo
    cd ..\..
    echo.
)
goto continue_menu

:run_backdoor
if exist "core\backdoor\target\release\backdoor.exe" (
    echo [INFO] Starting Backdoor Demo...
    echo [CMD] cd core\backdoor ^&^& .\target\release\backdoor.exe --demo
    cd core\backdoor
    timeout /t 10 /nobreak >nul 2>&1
    REM .\target\release\backdoor.exe --demo
    cd ..\..
    echo.
)
goto continue_menu

:run_c2_server
if exist "core\botnet\core\c2_server\target\release\c2_server.exe" (
    echo [INFO] Starting C2 Server...
    echo [CMD] cd core\botnet\core\c2_server ^&^& .\target\release\c2_server.exe --port 8080
    cd core\botnet\core\c2_server
    start /b .\target\release\c2_server.exe --port 8080
    cd ..\..\..
    echo [INFO] C2 Server started in background
    echo.
)
goto continue_menu

:run_bot_client
if exist "core\botnet\core\bot_client\bot.exe" (
    echo [INFO] Starting Bot Client Demo...
    echo [CMD] cd core\botnet\core\bot_client ^&^& .\bot.exe --demo
    cd core\botnet\core\bot_client
    timeout /t 10 /nobreak >nul 2>&1
    REM .\bot.exe --demo
    cd ..\..\..
    echo.
)
goto continue_menu

:run_scanner
if exist "core\botnet\core\scanner\brute.py" (
    echo [INFO] Running Scanner Demo...
    echo [CMD] cd core\botnet\core\scanner ^&^& python brute.py --demo
    cd core\botnet\core\scanner
    timeout /t 10 /nobreak >nul 2>&1
    REM python brute.py --demo
    cd ..\..\..
    echo.
)
goto continue_menu

:run_all_demos
echo [INFO] Running all demos...
call :run_ransomware
call :run_backdoor
call :run_c2_server
call :run_bot_client
call :run_scanner
echo [INFO] All demos completed
goto continue_menu

:continue_menu
echo.
echo Press any key to continue...
pause >nul
goto main_menu

:exit_script
echo [INFO] Exiting...
exit /b 0