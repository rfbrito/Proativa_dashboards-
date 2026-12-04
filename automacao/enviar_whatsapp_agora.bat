@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Envia agora o D-1 para os grupos que ainda nao receberam.
".venv\Scripts\python.exe" enviar_whatsapp.py --agora
pause
