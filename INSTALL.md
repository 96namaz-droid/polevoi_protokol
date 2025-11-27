# 📦 Установка и настройка

## Шаг 1: Установка зависимостей

```bash
pip install -r requirements.txt
```

Или создайте виртуальное окружение:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Шаг 2: Установка FFmpeg

**Windows:**

1. Скачайте: https://github.com/BtbN/FFmpeg-Builds/releases
2. Распакуйте в `C:\ffmpeg`
3. Добавьте в PATH:
   - Откройте "Переменные среды"
   - Добавьте `C:\ffmpeg\bin` в PATH
   - Перезапустите терминал

Или через Chocolatey:
```bash
choco install ffmpeg
```

**Проверка:**
```bash
ffmpeg -version
```

## Шаг 3: Создание Telegram бота

1. Откройте Telegram
2. Найдите [@BotFather](https://t.me/BotFather)
3. Отправьте `/newbot`
4. Следуйте инструкциям
5. **Сохраните токен!**

## Шаг 4: Получение API ключей

### Вариант A: DeepSeek (рекомендуется)

1. Зарегистрируйтесь: https://platform.deepseek.com
2. Перейдите в "API Keys"
3. Создайте новый ключ
4. **Сохраните ключ!**

**Стоимость:** ~$0.01 за протокол

### Вариант B: OpenAI

1. Зарегистрируйтесь: https://platform.openai.com
2. Перейдите в "API Keys"
3. Создайте новый ключ
4. **Сохраните ключ!**

**Стоимость:** ~$0.02 за протокол

## Шаг 5: Настройка .env

Создайте файл `.env` в корне проекта:

```env
# Telegram Bot Token (от @BotFather)
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# DeepSeek API Key (рекомендуется)
DEEPSEEK_API_KEY=sk-...

# Или OpenAI API Key
# OPENAI_API_KEY=sk-...

# Какой LLM использовать
LLM_PROVIDER=deepseek

# Разрешенные пользователи (опционально, через запятую)
# Узнать свой ID: @userinfobot в Telegram
# ALLOWED_USER_IDS=123456789,987654321
```

## Шаг 6: Проверка настройки

Запустите скрипт проверки:

```bash
python check_setup.py
```

Или через bat файл с проверкой:

```bash
start_bot.bat --check
```

## Шаг 7: Запуск

```bash
python bot.py
```

Или:

```bash
start_bot.bat
```

## Готово! 🎉

Найдите вашего бота в Telegram и отправьте `/start`

---

**Проблемы?** Смотрите `README.md` или `README_BOT.md`

