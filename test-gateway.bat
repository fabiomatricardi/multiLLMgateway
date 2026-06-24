@echo off
title freeGateway - Test Model
echo ============================================
echo   freeGateway - Test Model Response
echo ============================================
echo.

if "%1"=="" (
    echo Usage: test-gateway.bat ^<base_url^> ^<model^> ^<prompt^>
    echo.
    echo Examples:
    echo   test-gateway.bat http://localhost:11434 gpt-4 "Hello, who are you?"
    echo   test-gateway.bat http://localhost:11434 gemini-2.0-flash "Tell me a joke"
    echo.
    goto :eof
)

set BASE_URL=%~1
set MODEL=%~2
set PROMPT=%~3

if "%MODEL%"=="" (
    echo [ERROR] Missing model argument.
    exit /b 1
)
if "%PROMPT%"=="" (
    echo [ERROR] Missing prompt argument.
    exit /b 1
)

echo  Base URL: %BASE_URL%
echo  Model:    %MODEL%
echo  Prompt:   %PROMPT%
echo.

set FULL_URL=%BASE_URL%/v1/chat/completions

echo Sending request to %FULL_URL% ...
echo.

curl -s -w "\n\n[HTTP Status: %%{http_code}]\n" ^
  "%FULL_URL%" ^
  -H "Content-Type: application/json" ^
  -d "{\"model\": \"%MODEL%\", \"messages\": [{\"role\": \"user\", \"content\": \"%PROMPT%\"}], \"stream\": false}"

echo.
if %errorlevel% neq 0 (
    echo [ERROR] curl command failed (exit code %errorlevel%).
    echo         Make sure curl is installed and the gateway is running.
    exit /b %errorlevel%
)

echo.
echo ============================================
echo   Done
echo ============================================
pause
