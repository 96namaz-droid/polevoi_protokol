"""
Telegram бот для генерации протоколов испытаний лестниц
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, FSInputFile
from aiogram.filters import Command

# Импортируем конфигурацию
from config_bot import (
    TELEGRAM_BOT_TOKEN,
    ALLOWED_USER_IDS,
    GENERATOR_DIR,
    TEMP_DIR,
    LLM_PROVIDER
)

# Добавляем путь к генератору документов в sys.path
sys.path.insert(0, str(GENERATOR_DIR))

from voice_handler import process_voice_message
from ai_parser import parse_text_with_ai, detect_protocol_type

# Импорты из основного проекта (генератора документов)
from document_generator import DocumentGenerator
from validator import DataValidator
from logger import app_logger
import config

# Инициализация бота
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

# Инициализация генератора
document_generator = DocumentGenerator()
validator = DataValidator()


def check_access(user_id: int) -> bool:
    """Проверяет, есть ли у пользователя доступ к боту"""
    if not ALLOWED_USER_IDS:
        return True  # Если список пуст - доступ для всех
    return str(user_id) in ALLOWED_USER_IDS


@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    if not check_access(message.from_user.id):
        await message.answer("❌ У вас нет доступа к этому боту.")
        return
    
    welcome_text = """👋 Привет! Я бот-помощник для генерации протоколов испытаний лестниц.

📝 **Как использовать:**
1. Отправь голосовое сообщение с данными о лестнице
2. Или отправь текстовое сообщение

🎤 **Пример голосового сообщения:**
"Лестница высота 4.77 метра, ширина 0.7 метра, 12 ступеней, расстояние между ступенями 0.30 метра, 8 точек крепления, площадка 0.6 на 0.8 метра, высота ограждения площадки 1.0 метр"

💬 **Пример текстового сообщения:**
Лестница: высота 4.77м, ширина 0.7м, 12 ступеней, между ступенями 0.30м, 8 точек крепления, площадка 0.6×0.8м, ограждение площадки 1.0м

📋 **Доступные команды:**
/start - показать это сообщение
/help - справка
/status - статус бота

Бот автоматически определит тип лестницы и сгенерирует протокол!"""
    
    await message.answer(welcome_text, parse_mode="Markdown")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    if not check_access(message.from_user.id):
        return
    
    help_text = """📖 **Справка по использованию бота**

**Поддерживаемые типы протоколов:**
• Вертикальная пожарная лестница
• Маршевая лестница
• Ограждение кровли

**Что можно указать в сообщении:**
• Размеры (высота, ширина, длина)
• Количество (ступеней, точек крепления)
• Расстояния (между ступенями, от стены, от земли)
• Параметры площадки (размеры, высота ограждения)
• Условия испытаний (температура, скорость ветра)
• Заказчик и адрес объекта

**Примеры:**
• "Лестница высота 4.77м, ширина 0.7м, 12 ступеней"
• "Маршевая лестница, ширина марша 0.7м, длина 4.77м, 12 ступеней, площадка 0.6×0.8м"
• "Ограждение кровли, длина 50м, высота 1.2м, 20 точек крепления"

Бот умный - он поймет даже если данные указаны в произвольном порядке!"""
    
    await message.answer(help_text, parse_mode="Markdown")


@dp.message(Command("status"))
async def cmd_status(message: Message):
    """Проверка статуса бота"""
    if not check_access(message.from_user.id):
        return
    
    status = "✅ Бот работает нормально\n"
    status += f"📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
    
    # Проверяем наличие API ключей
    from config_bot import OPENAI_API_KEY, DEEPSEEK_API_KEY, GIGACHAT_CLIENT_ID, LLM_PROVIDER
    if LLM_PROVIDER == "gigachat":
        status += f"🤖 LLM: GigaChat ({'✅ настроен' if GIGACHAT_CLIENT_ID else '❌ не настроен'})\n"
    elif LLM_PROVIDER == "deepseek":
        status += f"🤖 LLM: DeepSeek ({'✅ настроен' if DEEPSEEK_API_KEY else '❌ не настроен'})\n"
    else:
        status += f"🤖 LLM: OpenAI ({'✅ настроен' if OPENAI_API_KEY else '❌ не настроен'})\n"
    
    await message.answer(status)


@dp.message(F.voice)
async def handle_voice(message: Message):
    """Обработчик голосовых сообщений"""
    if not check_access(message.from_user.id):
        await message.answer("❌ У вас нет доступа к этому боту.")
        return
    
    # Показываем, что бот обрабатывает
    status_msg = await message.answer("🎤 Скачиваю голосовое сообщение...")
    
    try:
        # Получаем файл
        file = await bot.get_file(message.voice.file_id)
        
        await status_msg.edit_text("🎤 Распознаю речь...")
        
        # Обрабатываем голос
        text = await process_voice_message(bot, file.file_path)
        
        await status_msg.edit_text(f"📝 Распознано: {text[:100]}...\n\n🤖 Извлекаю данные через ИИ...")
        
        # Определяем тип протокола
        protocol_type = await detect_protocol_type(text)
        
        # Парсим текст через AI
        data = await parse_text_with_ai(text, protocol_type)
        
        # Устанавливаем дату, если не указана
        if not data.get("date"):
            data["date"] = datetime.now().strftime("%d.%m.%Y")
        
        await status_msg.edit_text("✅ Данные извлечены!\n\n📄 Проверяю данные...")
        
        # Валидация
        is_valid, errors = validator.validate_all_data(data)
        if not is_valid:
            error_text = "❌ Ошибки валидации:\n" + "\n".join(errors[:5])
            await status_msg.edit_text(error_text)
            return
        
        await status_msg.edit_text("✅ Данные проверены!\n\n📄 Генерирую Word документ...")
        
        # Генерация документа
        doc_path = document_generator.create_document(data)
        
        # Отправляем файл
        doc_file = FSInputFile(doc_path)
        await message.answer_document(
            doc_file,
            caption=f"✅ Протокол готов!\n📅 Дата: {data.get('date', 'не указана')}\n🏢 Объект: {data.get('object_full_address', 'не указан')[:50]}"
        )
        
        await status_msg.delete()
        
    except asyncio.TimeoutError:
        app_logger.error("Таймаут при обработке голосового сообщения")
        await status_msg.edit_text("⏱️ Превышено время ожидания.\n\nПопробуйте:\n1. Отправить более короткое сообщение\n2. Использовать текстовое сообщение\n3. Попробовать позже")
    except Exception as e:
        error_msg = str(e)
        app_logger.error(f"Ошибка обработки голосового сообщения: {e}", exc_info=True)
        
        # Упрощаем сообщение об ошибке для пользователя
        if "connection" in error_msg.lower() or "failed" in error_msg.lower():
            user_error = "❌ Ошибка подключения к API.\n\nПроверьте:\n1. Интернет соединение\n2. Настройки GigaChat API\n3. Попробуйте позже"
        elif "timeout" in error_msg.lower() or "превышено" in error_msg.lower():
            user_error = "⏱️ Превышено время ожидания.\n\nПопробуйте более короткое сообщение или текстовый ввод."
        else:
            user_error = f"❌ Ошибка: {error_msg[:100]}\n\nПопробуйте еще раз или отправьте текстовое сообщение."
        
        await status_msg.edit_text(user_error)


@dp.message(F.text)
async def handle_text(message: Message):
    """Обработчик текстовых сообщений"""
    if not check_access(message.from_user.id):
        await message.answer("❌ У вас нет доступа к этому боту.")
        return
    
    text = message.text.strip()
    
    if not text or len(text) < 10:
        await message.answer("❌ Сообщение слишком короткое. Опишите параметры лестницы подробнее.")
        return
    
    # Показываем, что бот обрабатывает
    status_msg = await message.answer("🤖 Определяю тип лестницы...")
    
    try:
        # Определяем тип протокола
        protocol_type = await detect_protocol_type(text)
        
        await status_msg.edit_text(f"🤖 Тип: {protocol_type}\n\n📊 Извлекаю данные через ИИ...")
        
        # Парсим текст через AI
        data = await parse_text_with_ai(text, protocol_type)
        
        # Устанавливаем дату, если не указана
        if not data.get("date"):
            data["date"] = datetime.now().strftime("%d.%m.%Y")
        
        await status_msg.edit_text("✅ Данные извлечены!\n\n📄 Проверяю данные...")
        
        # Валидация
        is_valid, errors = validator.validate_all_data(data)
        if not is_valid:
            error_text = "❌ Ошибки валидации:\n" + "\n".join(errors[:5])
            await status_msg.edit_text(error_text)
            return
        
        await status_msg.edit_text("✅ Данные проверены!\n\n📄 Генерирую Word документ...")
        
        # Генерация документа
        doc_path = document_generator.create_document(data)
        
        # Отправляем файл
        doc_file = FSInputFile(doc_path)
        await message.answer_document(
            doc_file,
            caption=f"✅ Протокол готов!\n📅 Дата: {data.get('date', 'не указана')}\n🏢 Объект: {data.get('object_full_address', 'не указан')[:50]}"
        )
        
        await status_msg.delete()
        
    except asyncio.TimeoutError:
        app_logger.error("Таймаут при обработке текстового сообщения")
        await status_msg.edit_text("⏱️ Превышено время ожидания.\n\nПопробуйте:\n1. Более короткое сообщение\n2. Попробовать позже")
    except Exception as e:
        error_msg = str(e)
        app_logger.error(f"Ошибка обработки текстового сообщения: {e}", exc_info=True)
        
        # Упрощаем сообщение об ошибке для пользователя
        if "connection" in error_msg.lower() or "failed" in error_msg.lower():
            user_error = "❌ Ошибка подключения к API.\n\nПроверьте:\n1. Интернет соединение\n2. Настройки GigaChat API\n3. Попробуйте позже"
        elif "timeout" in error_msg.lower() or "превышено" in error_msg.lower():
            user_error = "⏱️ Превышено время ожидания.\n\nПопробуйте более короткое сообщение."
        else:
            user_error = f"❌ Ошибка: {error_msg[:100]}\n\nПопробуйте переформулировать запрос."
        
        await status_msg.edit_text(user_error)


async def main():
    """Запуск бота"""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ ОШИБКА: TELEGRAM_BOT_TOKEN не установлен!")
        print("Создайте файл .env и добавьте TELEGRAM_BOT_TOKEN=ваш_токен")
        return
    
    # Проверяем наличие генератора
    if not GENERATOR_DIR.exists():
        print(f"❌ ОШИБКА: Генератор документов не найден!")
        print(f"Путь: {GENERATOR_DIR}")
        print("Убедитесь, что основной проект установлен по этому пути")
        return
    
    # Инициализируем директории
    try:
        config.ensure_directories()
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"⚠️  Предупреждение при инициализации директорий: {e}")
    
    print("🤖 Запуск Telegram бота...")
    print(f"📁 Генератор документов: {GENERATOR_DIR}")
    print(f"📁 Временная директория: {TEMP_DIR}")
    print(f"🤖 LLM провайдер: {LLM_PROVIDER}")
    print()
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")

