@echo off
cd /d "%~dp0"
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo .env dosyasi olusturuldu. Once BERGER_KURULUM.bat dosyasini calistirin.
  start "" notepad.exe "%~dp0.env"
  pause
  exit /b 1
)
findstr /B /C:"GEMINI_API_KEY=BURAYA_API_ANAHTARINI_YAPISTIR" ".env" >nul
if not errorlevel 1 (
  echo Once .env dosyasina kendi Gemini API anahtarinizi yazin.
  start "" notepad.exe "%~dp0.env"
  pause
  exit /b 1
)
start "" "%~dp0BergerAI.exe"
