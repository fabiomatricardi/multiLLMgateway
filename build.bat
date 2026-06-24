@echo off
title freeGateway Builder
echo ========================================
echo   freeGateway - Build Standalone EXE
echo ========================================
echo.

:: Check Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH.
    echo         Download from: https://nodejs.org/
    pause
    exit /b 1
)

:: Check Python + uv
where uv >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] uv is not installed or not in PATH.
    echo         Install from: https://docs.astral.sh/uv/
    pause
    exit /b 1
)

echo [1/4] Installing Python dependencies...
call uv sync
if %errorlevel% neq 0 (
    echo [ERROR] uv sync failed.
    pause
    exit /b %errorlevel%
)
echo [OK] Python dependencies installed
echo.

echo [2/4] Installing frontend dependencies...
call npm install --prefix frontend
if %errorlevel% neq 0 (
    echo [ERROR] npm install failed.
    pause
    exit /b %errorlevel%
)
echo [OK] Frontend dependencies installed
echo.

echo [3/4] Building frontend...
call npm run build --prefix frontend
if %errorlevel% neq 0 (
    echo [ERROR] Frontend build failed.
    pause
    exit /b %errorlevel%
)
echo [OK] Frontend built
echo.

echo [4/4] Building executable with PyInstaller...
call uv run python build.py
if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b %errorlevel%
)
echo [OK] Executable built successfully
echo.

echo ========================================
echo   Build Complete!
echo   Output: dist\freeGateway.exe
echo ========================================
echo.
pause
