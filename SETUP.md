# 🚀 Настройка проекта

## Расположение

Проект находится в: `C:\Users\Hammer_1983\PycharmProjects\polevoi_bot`

## Зависимости

Бот использует генератор документов из:
`C:\Users\Hammer_1983\PycharmProjects\word_generator\generator`

Убедитесь, что основной проект установлен и доступен.

## Быстрая настройка

1. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Установите FFmpeg:**
   - Скачайте: https://ffmpeg.org/download.html
   - Или: `choco install ffmpeg`

3. **Создайте `.env` файл:**
   ```env
   TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
   DEEPSEEK_API_KEY=ваш_ключ_DeepSeek
   LLM_PROVIDER=deepseek
   ```

4. **Запустите:**
   ```bash
   python bot.py
   ```

## Структура проекта

```
polevoi_bot/
├── bot.py              # Основной файл бота
├── config_bot.py       # Конфигурация
├── voice_handler.py    # Обработка голоса
├── ai_parser.py        # Парсинг через ИИ
├── requirements.txt    # Зависимости
├── start_bot.bat      # Скрипт запуска
├── .env               # Конфигурация (создать вручную)
└── temp/              # Временные файлы (создается автоматически)
```

## Важно

- Путь к генератору документов жестко прописан в `config_bot.py`
- Если основной проект перемещен, обновите `GENERATOR_DIR` в `config_bot.py`

