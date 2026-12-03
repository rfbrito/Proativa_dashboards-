@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Envio automatico do D-1 no WhatsApp LIGADO em %date% %time% > WHATSAPP_ATIVO.txt
echo Envio automatico LIGADO. Todo dia as 11h o D-1 vai para os grupos COMERCIAL.
pause
