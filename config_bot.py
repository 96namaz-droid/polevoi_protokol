"""
Конфигурация для Telegram бота
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
# Сначала из папки telegram_bot, потом из корня проекта
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv()  # Пробуем загрузить из корня проекта

# Токен Telegram бота (получить у @BotFather)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# OpenAI API ключ (для Whisper и GPT)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Альтернатива: DeepSeek API (дешевле, работает отлично)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"

# GigaChat API (от Сбера, бесплатный)
GIGACHAT_CLIENT_ID = os.getenv("GIGACHAT_CLIENT_ID", "")
GIGACHAT_CLIENT_SECRET = os.getenv("GIGACHAT_CLIENT_SECRET", "")
GIGACHAT_AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1"

# Какой LLM использовать: "openai", "deepseek" или "gigachat"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gigachat")

# Базовая директория проекта (текущая папка)
BASE_DIR = Path(__file__).parent

# Путь к генератору документов (основной проект)
GENERATOR_DIR = Path(r"C:\Users\Hammer_1983\PycharmProjects\word_generator\generator")

# Временная папка для аудио файлов
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Максимальный размер голосового сообщения (в секундах)
MAX_VOICE_DURATION = 300  # 5 минут

# Разрешенные пользователи (если пусто - доступ для всех)
ALLOWED_USER_IDS = os.getenv("ALLOWED_USER_IDS", "").split(",") if os.getenv("ALLOWED_USER_IDS") else []

