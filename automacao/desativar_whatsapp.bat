@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist WHATSAPP_ATIVO.txt del WHATSAPP_ATIVO.txt
echo Envio automatico DESLIGADO. Nada vai para os grupos ate rodar o ativar_whatsapp.bat.
pause
