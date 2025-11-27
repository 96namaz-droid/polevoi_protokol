"""
Обработка голосовых сообщений - конвертация и распознавание речи
"""
import os
import asyncio
from pathlib import Path
from typing import Optional
import openai
import tempfile

# Настраиваем путь к FFmpeg из imageio-ffmpeg (если ffmpeg не в PATH)
try:
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    os.environ["PATH"] = os.path.dirname(ffmpeg_path) + os.pathsep + os.environ.get("PATH", "")
except ImportError:
    pass

from pydub import AudioSegment

try:
    from .config_bot import OPENAI_API_KEY, TEMP_DIR, MAX_VOICE_DURATION
except ImportError:
    from config_bot import OPENAI_API_KEY, TEMP_DIR, MAX_VOICE_DURATION


async def download_voice_file(bot, file_path: str, output_path: Path) -> Path:
    """Скачивает голосовое сообщение из Telegram"""
    await bot.download_file(file_path, destination=str(output_path))
    return output_path


def convert_ogg_to_wav(ogg_path: Path) -> Path:
    """Конвертирует OGG в WAV для лучшего распознавания"""
    wav_path = TEMP_DIR / f"{ogg_path.stem}.wav"
    
    # Загружаем OGG файл
    audio = AudioSegment.from_ogg(str(ogg_path))
    
    # Проверяем длительность
    duration_seconds = len(audio) / 1000.0
    if duration_seconds > MAX_VOICE_DURATION:
        raise ValueError(f"Голосовое сообщение слишком длинное ({duration_seconds:.1f}с). Максимум: {MAX_VOICE_DURATION}с")
    
    # Экспортируем в WAV (моно, 16kHz - оптимально для Whisper)
    audio = audio.set_channels(1).set_frame_rate(16000)
    audio.export(str(wav_path), format="wav")
    
    return wav_path


async def speech_to_text(audio_path: Path, language: str = "ru") -> str:
    """
    Распознает речь из аудио файла используя OpenAI Whisper API
    
    Args:
        audio_path: Путь к аудио файлу
        language: Язык распознавания (ru, en)
    
    Returns:
        Распознанный текст
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY не установлен в переменных окружения")
    
    client = openai.AsyncOpenAI(api_key=OPENAI_API_KEY)
    
    with open(audio_path, "rb") as audio_file:
        transcript = await client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language=language,
            response_format="text"
        )
    
    return transcript if isinstance(transcript, str) else transcript.text


async def process_voice_message(bot, file_path: str) -> str:
    """
    Полный цикл обработки голосового сообщения:
    1. Скачивание
    2. Конвертация
    3. Распознавание
    
    Returns:
        Распознанный текст
    """
    # Создаем уникальное имя файла
    temp_ogg = TEMP_DIR / f"voice_{os.urandom(8).hex()}.ogg"
    
    try:
        # 1. Скачиваем файл
        await download_voice_file(bot, file_path, temp_ogg)
        
        # 2. Конвертируем в WAV
        wav_path = convert_ogg_to_wav(temp_ogg)
        
        # 3. Распознаем речь
        text = await speech_to_text(wav_path)
        
        return text.strip()
    
    finally:
        # Удаляем временные файлы
        for path in [temp_ogg, TEMP_DIR / f"{temp_ogg.stem}.wav"]:
            if path.exists():
                try:
                    path.unlink()
                except:
                    pass

