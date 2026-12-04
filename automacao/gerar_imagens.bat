@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Gera as imagens do D-1 direto da planilha (nao usa Supabase nem envia WhatsApp)
".venv\Scripts\python.exe" relatorio_diario.py --imagens
start "" "%~dp0relatorios"
pause
