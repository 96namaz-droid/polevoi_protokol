"""
Тестовый скрипт для проверки подключения к GigaChat API
"""
import asyncio
import sys
from pathlib import Path

# Добавляем путь к генератору
sys.path.insert(0, str(Path(__file__).parent.parent / "word_generator" / "generator"))

from config_bot import GIGACHAT_CLIENT_SECRET, GIGACHAT_AUTH_URL, GIGACHAT_API_URL
from ai_parser import get_gigachat_access_token, parse_text_with_gigachat


async def test_connection():
    """Тестирует подключение к GigaChat"""
    print("=" * 60)
    print("Тест подключения к GigaChat API")
    print("=" * 60)
    print()
    
    if not GIGACHAT_CLIENT_SECRET:
        print("❌ GIGACHAT_CLIENT_SECRET не установлен в .env")
        return False
    
    print(f"✅ Client Secret найден: {GIGACHAT_CLIENT_SECRET[:20]}...")
    print()
    
    # Тест 1: Получение токена
    print("1. Получение Access token...")
    try:
        token = await get_gigachat_access_token()
        print(f"✅ Токен получен: {token[:30]}...")
        print()
    except Exception as e:
        print(f"❌ Ошибка получения токена: {e}")
        return False
    
    # Тест 2: Простой запрос
    print("2. Тестовый запрос к API...")
    try:
        result = await parse_text_with_gigachat(
            "Лестница высота 4.77 метра, ширина 0.7 метра, 12 ступеней",
            "vertical"
        )
        print("✅ Запрос выполнен успешно!")
        print(f"Результат: {list(result.keys())}")
        return True
    except Exception as e:
        print(f"❌ Ошибка запроса: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_connection())
    if result:
        print()
        print("=" * 60)
        print("✅ Все тесты пройдены! GigaChat API работает.")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("❌ Тесты не пройдены. Проверьте настройки.")
        print("=" * 60)
        sys.exit(1)

