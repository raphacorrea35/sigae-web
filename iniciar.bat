@echo off
REM Abre o SIGAE WEB em http://localhost:8000
cd /d "%~dp0"
where python >/dev/null 2>nul
if errorlevel 1 (
  echo Python nao encontrado. Instale em https://www.python.org/downloads/
  echo e marque a opcao "Add python.exe to PATH" durante a instalacao.
  pause
  exit /b
)
start "" cmd /c "timeout /t 2 >/dev/null & start http://localhost:8000"
echo SIGAE WEB em http://localhost:8000 - feche esta janela para encerrar.
python -m http.server 8000
