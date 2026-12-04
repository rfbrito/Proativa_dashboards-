@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Manda TODAS as mensagens do D-1 para um chat de teste, e nao para os grupos.
set /p CHAT=Nome exato do chat de teste (ex.: o seu contato ou um grupo so seu): 
".venv\Scripts\python.exe" enviar_whatsapp.py --teste "%CHAT%"

echo Veja o resultado no WhatsApp e no importacao.log.
pause
