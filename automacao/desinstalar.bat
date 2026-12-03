@echo off
schtasks /Delete /TN "GLP - Venda diaria" /F
echo Tarefa agendada removida.
schtasks /Delete /TN "GLP - WhatsApp D-1" /F
pause
