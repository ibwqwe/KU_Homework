@echo off
setlocal
set PYTHONPATH=%~dp0src
python -m confxml %*
exit /b %errorlevel%