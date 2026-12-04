@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Leia o QR Code com o celular do numero da empresa (WhatsApp ^> Aparelhos conectados).
".venv\Scripts\python.exe" enviar_whatsapp.py --login
pause
