@echo off
cd /d "%~dp0"
if not exist ".env" copy ".env.example" ".env" >nul
echo Berger AI API ayar dosyasi aciliyor.
echo GEMINI_API_KEY satirina kendi Gemini anahtarinizi yazin ve kaydedin.
start "" notepad.exe "%~dp0.env"
echo.
echo Kaydettikten sonra BERGER_BASLAT.bat dosyasina cift tiklayin.
pause
