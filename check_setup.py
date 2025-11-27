"""
Скрипт для проверки настройки проекта
"""
import sys
from pathlib import Path

def check_generator_dir():
    """Проверяет наличие генератора документов"""
    from config_bot import GENERATOR_DIR
    
    if not GENERATOR_DIR.exists():
        print(f"❌ Генератор документов не найден: {GENERATOR_DIR}")
        print("   Убедитесь, что основной проект установлен по этому пути")
        return False
    
    # Проверяем наличие ключевых файлов
    required_files = [
        "document_generator.py",
        "validator.py",
        "logger.py",
        "config.py"
    ]
    
    missing = []
    for file in required_files:
        if not (GENERATOR_DIR / file).exists():
            missing.append(file)
    
    if missing:
        print(f"❌ В генераторе отсутствуют файлы: {', '.join(missing)}")
        return False
    
    print(f"✅ Генератор документов найден: {GENERATOR_DIR}")
    return True


def check_dependencies():
    """Проверяет установленные зависимости"""
    required = {
        "aiogram": "aiogram",
        "openai": "openai",
        "dotenv": "python-dotenv",
        "pydub": "pydub",
        "gigachat": "gigachat"
    }
    
    missing = []
    for module, package in required.items():
        try:
            # Для pydub нужно импортировать по-другому
            if module == "pydub":
                from pydub import AudioSegment
            else:
                __import__(module)
            print(f"✅ {package} установлен")
        except ImportError:
            print(f"❌ {package} не установлен")
            missing.append(package)
    
    return len(missing) == 0


def check_ffmpeg():
    """Проверяет наличие FFmpeg"""
    import shutil
    
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        print(f"✅ FFmpeg найден в PATH: {ffmpeg_path}")
        return True
    
    # Проверяем imageio-ffmpeg
    try:
        import imageio_ffmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        if ffmpeg_path and Path(ffmpeg_path).exists():
            print(f"✅ FFmpeg найден (imageio-ffmpeg): {ffmpeg_path}")
            return True
    except ImportError:
        pass
    except Exception:
        pass
    
    print("❌ FFmpeg не найден")
    print("   Установите: pip install imageio-ffmpeg")
    print("   Или: https://ffmpeg.org/download.html")
    return False


def check_env():
    """Проверяет наличие .env файла"""
    env_path = Path(__file__).parent / ".env"
    
    if not env_path.exists():
        print("❌ Файл .env не найден")
        print("   Создайте файл .env с настройками:")
        print("   TELEGRAM_BOT_TOKEN=ваш_токен")
        print("   LLM_PROVIDER=gigachat")
        print("   GIGACHAT_CLIENT_ID=ваш_client_id")
        print("   GIGACHAT_CLIENT_SECRET=ваш_client_secret")
        return False
    
    print("✅ Файл .env найден")
    
    # Проверяем содержимое
    from config_bot import (
        TELEGRAM_BOT_TOKEN, 
        DEEPSEEK_API_KEY, 
        OPENAI_API_KEY,
        GIGACHAT_CLIENT_ID,
        GIGACHAT_CLIENT_SECRET,
        LLM_PROVIDER
    )
    
    issues = []
    if not TELEGRAM_BOT_TOKEN:
        issues.append("TELEGRAM_BOT_TOKEN не установлен")
    
    if LLM_PROVIDER == "gigachat":
        if not GIGACHAT_CLIENT_ID:
            issues.append("GIGACHAT_CLIENT_ID не установлен")
        if not GIGACHAT_CLIENT_SECRET:
            issues.append("GIGACHAT_CLIENT_SECRET не установлен")
    elif LLM_PROVIDER == "deepseek" and not DEEPSEEK_API_KEY:
        issues.append("DEEPSEEK_API_KEY не установлен")
    elif LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
        issues.append("OPENAI_API_KEY не установлен")
    
    if issues:
        print("⚠️  Проблемы в .env:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    
    print("✅ Все необходимые ключи установлены в .env")
    return True


def check_imports():
    """Проверяет возможность импорта модулей генератора"""
    from config_bot import GENERATOR_DIR
    
    sys.path.insert(0, str(GENERATOR_DIR))
    
    try:
        import document_generator
        import validator
        import logger
        import config
        print("✅ Модули генератора импортируются успешно")
        return True
    except ImportError as e:
        print(f"❌ Ошибка импорта модулей генератора: {e}")
        return False


def main():
    """Основная функция проверки"""
    print("=" * 60)
    print("Проверка настройки проекта")
    print("=" * 60)
    print()
    
    checks = [
        ("Генератор документов", check_generator_dir),
        ("Зависимости Python", check_dependencies),
        ("FFmpeg", check_ffmpeg),
        ("Файл .env", check_env),
        ("Импорты модулей", check_imports),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        result = check_func()
        results.append((name, result))
    
    print("\n" + "=" * 60)
    print("Итоги проверки:")
    print("=" * 60)
    
    all_ok = True
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
        if not result:
            all_ok = False
    
    print()
    if all_ok:
        print("🎉 Все проверки пройдены! Проект готов к запуску.")
        print("\nЗапустите бота:")
        print("  python bot.py")
        print("  или")
        print("  start_bot.bat")
    else:
        print("⚠️  Некоторые проверки не пройдены.")
        print("   Исправьте ошибки и запустите проверку снова.")
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())

