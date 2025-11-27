@echo off
chcp 65001 >nul
echo ============================================================
echo Запуск Telegram бота - ИИ Помощник для Испытаний Лестниц
echo ============================================================
echo.

cd /d "%~dp0"

REM Проверка виртуального окружения (опционально)
if exist "venv\Scripts\activate.bat" (
    echo Активирую виртуальное окружение...
    call "venv\Scripts\activate.bat"
) else if exist "..\venv\Scripts\activate.bat" (
    echo Активирую виртуальное окружение из родительской папки...
    call "..\venv\Scripts\activate.bat"
) else (
    echo ВНИМАНИЕ: Виртуальное окружение не найдено!
    echo Рекомендуется создать venv и установить зависимости
    echo python -m venv venv
    echo venv\Scripts\activate
    echo pip install -r requirements.txt
    echo.
)

REM Проверка .env файла
if not exist ".env" (
    echo.
    echo ВНИМАНИЕ: Файл .env не найден!
    echo Создайте файл .env и укажите:
    echo   TELEGRAM_BOT_TOKEN=ваш_токен
    echo   DEEPSEEK_API_KEY=ваш_ключ
    echo   LLM_PROVIDER=deepseek
    echo.
    pause
    exit /b 1
)

echo Запуск бота...
echo.

REM Опциональная проверка перед запуском
if "%1"=="--check" (
    echo Выполняю проверку настройки...
    python check_setup.py
    if errorlevel 1 (
        echo.
        echo Проверка не пройдена. Исправьте ошибки и попробуйте снова.
        pause
        exit /b 1
    )
    echo.
    echo Проверка пройдена. Запускаю бота...
    echo.
)

python bot.py

if errorlevel 1 (
    echo.
    echo ОШИБКА при запуске бота!
    echo Проверьте:
    echo 1. Установлены ли зависимости (pip install -r requirements_bot.txt)
    echo 2. Настроен ли .env файл
    echo 3. Установлен ли FFmpeg
    echo.
    pause
)

