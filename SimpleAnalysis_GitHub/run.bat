@echo off
chcp 65001 > nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Создание виртуального окружения...
    py -m venv .venv
)

echo Установка и проверка библиотек...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt

echo Запуск SimpleAnalysis...
.venv\Scripts\python.exe app.py

if errorlevel 1 (
    echo.
    echo При запуске произошла ошибка.
    pause
)
