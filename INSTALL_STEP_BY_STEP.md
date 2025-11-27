# 📦 Пошаговая установка зависимостей

## Шаг 1: Откройте командную строку или PowerShell

**Вариант A: Через Проводник**
1. Откройте папку проекта: `C:\Users\Hammer_1983\PycharmProjects\polevoi_bot`
2. В адресной строке введите `cmd` и нажмите Enter
3. Или нажмите Shift + Правый клик → "Открыть окно PowerShell здесь"

**Вариант B: Через Пуск**
1. Нажмите Win + R
2. Введите `cmd` или `powershell`
3. Нажмите Enter
4. Перейдите в папку проекта:
   ```bash
   cd C:\Users\Hammer_1983\PycharmProjects\polevoi_bot
   ```

## Шаг 2: Проверьте Python

В командной строке выполните:
```bash
python --version
```

Должно показать версию, например: `Python 3.11.x` или `Python 3.12.x`

**Если Python не найден:**
- Установите Python с https://www.python.org/downloads/
- При установке отметьте "Add Python to PATH"

## Шаг 3: Обновите pip (рекомендуется)

```bash
python -m pip install --upgrade pip
```

Подождите, пока обновление завершится.

## Шаг 4: Установите зависимости

Выполните команду:
```bash
pip install -r requirements.txt
```

**Что произойдет:**
- pip скачает и установит все необходимые библиотеки
- Процесс может занять 1-3 минуты
- Вы увидите прогресс установки

**Ожидаемый вывод:**
```
Collecting aiogram>=3.10.0
  Downloading aiogram-3.x.x-py3-none-any.whl
...
Successfully installed aiogram-3.x.x python-dotenv-1.x.x openai-1.x.x pydub-0.x.x
```

## Шаг 5: Проверьте установку

Выполните:
```bash
python -c "import aiogram; print('✅ aiogram установлен')"
python -c "import openai; print('✅ openai установлен')"
python -c "import dotenv; print('✅ python-dotenv установлен')"
python -c "import pydub; print('✅ pydub установлен')"
```

Если все команды выводят ✅ - зависимости установлены правильно!

## Альтернатива: Использование виртуального окружения (рекомендуется)

### Шаг 1: Создайте виртуальное окружение

```bash
python -m venv venv
```

### Шаг 2: Активируйте виртуальное окружение

**В командной строке (cmd):**
```bash
venv\Scripts\activate.bat
```

**В PowerShell:**
```bash
venv\Scripts\Activate.ps1
```

Если в PowerShell ошибка "execution policy", выполните:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

После активации в начале строки появится `(venv)`.

### Шаг 3: Установите зависимости

```bash
pip install -r requirements.txt
```

### Шаг 4: Деактивация (когда закончите работу)

```bash
deactivate
```

## Установка FFmpeg (для обработки голоса)

### Вариант 1: Через Chocolatey (самый простой)

1. Установите Chocolatey (если еще не установлен):
   - Откройте PowerShell от имени администратора
   - Выполните:
   ```powershell
   Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
   ```

2. Установите FFmpeg:
   ```bash
   choco install ffmpeg
   ```

3. Перезапустите терминал

### Вариант 2: Ручная установка

1. Скачайте FFmpeg:
   - Перейдите: https://github.com/BtbN/FFmpeg-Builds/releases
   - Скачайте `ffmpeg-master-latest-win64-gpl.zip`

2. Распакуйте архив в `C:\ffmpeg`

3. Добавьте в PATH:
   - Нажмите Win + Pause/Break (или ПКМ на "Этот компьютер" → Свойства)
   - "Дополнительные параметры системы"
   - "Переменные среды"
   - В "Системные переменные" найдите `Path` → "Изменить"
   - "Создать" → `C:\ffmpeg\bin`
   - "ОК" везде
   - Перезапустите терминал

4. Проверьте:
   ```bash
   ffmpeg -version
   ```

## Проверка всей настройки

После установки всех зависимостей выполните:

```bash
python check_setup.py
```

Скрипт проверит:
- ✅ Наличие генератора документов
- ✅ Установленные зависимости
- ✅ Наличие FFmpeg
- ✅ Настройку .env файла
- ✅ Импорты модулей

## Решение проблем

### Ошибка "pip не найден"
```bash
python -m ensurepip --upgrade
```

### Ошибка "Permission denied"
Запустите командную строку от имени администратора

### Ошибка при установке pydub
Убедитесь, что FFmpeg установлен и добавлен в PATH

### Медленная установка
Используйте зеркало:
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## Готово! 🎉

После успешной установки всех зависимостей можно переходить к настройке `.env` файла и запуску бота.

См. [INSTALL.md](INSTALL.md) для следующих шагов.

