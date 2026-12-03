@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Relatorio D-1 no WhatsApp - instalacao ===
if not exist ".venv\Scripts\python.exe" (
  echo Rode primeiro o instalar.bat do robo da venda diaria.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install --quiet --upgrade playwright
if errorlevel 1 ( echo Falha ao instalar o playwright. & pause & exit /b 1 )
echo.
echo Conferindo quem recebe o que (nada e enviado)...
".venv\Scripts\python.exe" enviar_whatsapp.py --simular > simulacao_whatsapp.txt
if errorlevel 1 ( type importacao.log & echo. & echo Corrija o erro acima e rode de novo. & pause & exit /b 1 )
echo A simulacao foi salva em simulacao_whatsapp.txt.
echo.
echo Agora o WhatsApp Web vai abrir. Leia o QR Code com o celular do numero da empresa:
echo WhatsApp ^> Aparelhos conectados ^> Conectar um aparelho.
".venv\Scripts\python.exe" enviar_whatsapp.py --login
schtasks /Create /TN "GLP - WhatsApp D-1" /TR "\"%~dp0.venv\Scripts\pythonw.exe\" \"%~dp0enviar_whatsapp.py\"" /SC HOURLY /MO 1 /ST 11:00 /F
echo.
echo Pronto. De hora em hora (a partir das 11h, ate 18h) o robo confere se a planilha tem um D-1 novo
echo e envia uma vez para o grupo de cada consultor.
echo Para testar antes num chat seu, use o testar_whatsapp.bat.
pause
