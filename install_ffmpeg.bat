@echo off
chcp 65001 >nul
echo ============================================================
echo Установка FFmpeg через Chocolatey
echo ============================================================
echo.

REM Проверка наличия Chocolatey
where choco >nul 2>&1
if %errorlevel% neq 0 (
    echo Chocolatey не установлен!
    echo.
    echo Установка Chocolatey...
    echo.
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))"
    
    if %errorlevel% neq 0 (
        echo.
        echo ОШИБКА: Не удалось установить Chocolatey
        echo Попробуйте запустить от имени администратора
        pause
        exit /b 1
    )
    
    echo.
    echo Chocolatey установлен! Перезапустите терминал и запустите этот скрипт снова.
    pause
    exit /b 0
)

echo Установка FFmpeg...
echo.
choco install ffmpeg -y

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo FFmpeg успешно установлен!
    echo ============================================================
    echo.
    echo ВАЖНО: Перезапустите терминал, чтобы изменения вступили в силу.
    echo.
) else (
    echo.
    echo ОШИБКА при установке FFmpeg
    echo Попробуйте запустить от имени администратора
    echo.
)

pause

