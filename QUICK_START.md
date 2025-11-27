# 🚀 Быстрый старт Telegram бота

## Шаг 1: Установка зависимостей

```bash
pip install -r telegram_bot/requirements_bot.txt
```

## Шаг 2: Установка FFmpeg

**Windows:**
1. Скачайте: https://github.com/BtbN/FFmpeg-Builds/releases
2. Распакуйте в `C:\ffmpeg`
3. Добавьте в PATH: `C:\ffmpeg\bin`

Или через Chocolatey:
```bash
choco install ffmpeg
```

## Шаг 3: Создание бота

1. Откройте Telegram, найдите [@BotFather](https://t.me/BotFather)
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. **Сохраните токен!**

## Шаг 4: Получение API ключей

### Вариант A: DeepSeek (рекомендуется, дешевле)
1. Зарегистрируйтесь: https://platform.deepseek.com
2. Перейдите в API Keys
3. Создайте ключ
4. **Сохраните ключ!**

### Вариант B: OpenAI
1. Зарегистрируйтесь: https://platform.openai.com
2. Перейдите в API Keys
3. Создайте ключ
4. **Сохраните ключ!**

## Шаг 5: Настройка

Создайте файл `telegram_bot/.env`:

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
DEEPSEEK_API_KEY=sk-...
LLM_PROVIDER=deepseek
```

Или для OpenAI:
```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
OPENAI_API_KEY=sk-...
LLM_PROVIDER=openai
```

## Шаг 6: Запуск

### Вариант 1: Через bat файл
```bash
telegram_bot\start_bot.bat
```

### Вариант 2: Через Python
```bash
cd telegram_bot
python bot.py
```

## Готово! 🎉

Найдите вашего бота в Telegram и отправьте `/start`

---

**Проблемы?** Смотрите `telegram_bot/README_BOT.md`

