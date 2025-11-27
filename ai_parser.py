"""
Парсинг текста через LLM - извлечение структурированных данных из свободного текста
"""
import json
import base64
from typing import Dict, Any, Optional
import httpx
import openai
from openai import AsyncOpenAI

# Кэш для GigaChat токена (действует 30 минут)
_gigachat_token_cache = None
_gigachat_token_expires_at = None

try:
    from .config_bot import (
        OPENAI_API_KEY, 
        DEEPSEEK_API_KEY, 
        DEEPSEEK_BASE_URL,
        GIGACHAT_CLIENT_ID,
        GIGACHAT_CLIENT_SECRET,
        GIGACHAT_AUTH_URL,
        GIGACHAT_API_URL,
        LLM_PROVIDER
    )
except ImportError:
    from config_bot import (
        OPENAI_API_KEY, 
        DEEPSEEK_API_KEY, 
        DEEPSEEK_BASE_URL,
        GIGACHAT_CLIENT_ID,
        GIGACHAT_CLIENT_SECRET,
        GIGACHAT_AUTH_URL,
        GIGACHAT_API_URL,
        LLM_PROVIDER
    )


# Упрощенный промпт для быстрой обработки
VERTICAL_LADDER_PROMPT = """Извлеки данные о лестнице из текста. Верни ТОЛЬКО JSON:

{{
    "protocol_type": "vertical",
    "date": "DD.MM.YYYY",
    "customer": "",
    "object_full_address": "",
    "test_time": "дневное время",
    "temperature": "",
    "wind_speed": "",
    "ladders": [{{
        "number": 1,
        "name": "",
        "height": "",
        "width": "",
        "steps_count": "",
        "mount_points": "",
        "step_distance": "",
        "platform_length": "",
        "platform_width": "",
        "fence_height": "",
        "wall_distance": "",
        "ground_distance": ""
    }}],
    "damage_found": false,
    "mount_violation_found": false,
    "weld_violation_found": false,
    "paint_compliant": true,
    "project_compliant": false,
    "project_number": ""
}}

Текст: {user_text}

JSON:"""


# Упрощенный промпт для маршевой лестницы
STAIR_LADDER_PROMPT = """Извлеки данные о маршевой лестнице. Верни ТОЛЬКО JSON:

{{
    "protocol_type": "stair",
    "date": "DD.MM.YYYY",
    "customer": "",
    "object_full_address": "",
    "test_time": "дневное время",
    "temperature": "",
    "wind_speed": "",
    "ladder_name": "",
    "mount_points": "",
    "marches": [{{
        "number": 1,
        "has_march": true,
        "has_platform": true,
        "march_width": "",
        "march_length": "",
        "step_width": "",
        "step_distance": "",
        "steps_count": "",
        "march_fence_height": "",
        "platform_length": "",
        "platform_width": "",
        "platform_fence_height": "",
        "platform_ground_distance": ""
    }}],
    "damage_found": false,
    "mount_violation_found": false,
    "weld_violation_found": false,
    "paint_compliant": true,
    "project_compliant": false,
    "project_number": ""
}}

Текст: {user_text}

JSON:"""


async def parse_text_with_ai(text: str, protocol_type: str = "vertical") -> Dict[str, Any]:
    """
    Парсит свободный текст через LLM и извлекает структурированные данные
    
    Args:
        text: Текст пользователя
        protocol_type: Тип протокола ("vertical", "stair", "roof")
    
    Returns:
        Словарь с данными для генерации протокола
    """
    # Выбираем промпт в зависимости от типа
    if protocol_type == "stair":
        prompt_template = STAIR_LADDER_PROMPT
    else:
        prompt_template = VERTICAL_LADDER_PROMPT
    
    prompt = prompt_template.format(user_text=text)
    
    # Выбираем провайдера
    if LLM_PROVIDER == "gigachat":
        return await parse_text_with_gigachat(text, protocol_type)
    
    use_json_format = True
    if LLM_PROVIDER == "deepseek" and DEEPSEEK_API_KEY:
        client = AsyncOpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL
        )
        model = "deepseek-chat"
        use_json_format = False  # DeepSeek может не поддерживать response_format
    elif LLM_PROVIDER == "openai" and OPENAI_API_KEY:
        client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        model = "gpt-4o-mini"  # Дешевая модель, но умная
    else:
        raise ValueError(f"Не установлен API ключ для LLM провайдера '{LLM_PROVIDER}'. Проверьте настройки в .env")
    
    # Формируем параметры запроса
    request_params = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Ты помощник для извлечения структурированных данных из текста. Всегда возвращай только валидный JSON без markdown форматирования, без объяснений."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,  # Низкая температура для более точных результатов
    }
    
    # Добавляем response_format только для OpenAI
    if use_json_format:
        request_params["response_format"] = {"type": "json_object"}
    
    # Отправляем запрос
    response = await client.chat.completions.create(**request_params)
    
    # Извлекаем JSON из ответа
    content = response.choices[0].message.content
    
    # Парсим JSON
    try:
        data = json.loads(content)
        return data
    except json.JSONDecodeError as e:
        # Если JSON невалидный, пытаемся извлечь его из текста
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            return data
        raise ValueError(f"Не удалось распарсить JSON из ответа LLM: {e}")


async def get_gigachat_access_token() -> str:
    """
    Получает Access token для GigaChat API через OAuth 2.0
    По документации: POST /api/v2/oauth с Basic авторизацией
    Токен кэшируется на 25 минут (действует 30 минут)
    
    Returns:
        Access token
    """
    global _gigachat_token_cache, _gigachat_token_expires_at
    
    # Проверяем кэш
    if _gigachat_token_cache and _gigachat_token_expires_at:
        from datetime import datetime
        if datetime.now() < _gigachat_token_expires_at:
            return _gigachat_token_cache
    
    if not GIGACHAT_CLIENT_SECRET:
        raise ValueError("GIGACHAT_CLIENT_SECRET должен быть установлен")
    
    # Authorization key - это Client Secret (уже в base64 формате)
    # Согласно документации, передаем его напрямую в заголовке Authorization: Basic <key>
    auth_key = GIGACHAT_CLIENT_SECRET
    
    # Генерируем уникальный RqUID (требуется по документации)
    import uuid
    rquid = str(uuid.uuid4())
    
    # Получаем токен через OAuth согласно документации
    async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
        response = await client.post(
            GIGACHAT_AUTH_URL,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "RqUID": rquid,
                "Authorization": f"Basic {auth_key}"
            },
            data={"scope": "GIGACHAT_API_PERS"}
        )
        
        if response.status_code != 200:
            error_text = response.text[:500] if response.text else "Нет текста ошибки"
            raise ValueError(f"Ошибка получения токена GigaChat (HTTP {response.status_code}): {error_text}")
        
        try:
            data = response.json()
        except:
            raise ValueError(f"Не удалось распарсить JSON ответа: {response.text[:200]}")
        
        access_token = data.get("access_token")
        
        if not access_token:
            raise ValueError(f"Токен не получен в ответе. Ответ: {data}")
        
        # Кэшируем токен на 25 минут (токен действует 30 минут по документации)
        from datetime import datetime, timedelta
        _gigachat_token_cache = access_token
        _gigachat_token_expires_at = datetime.now() + timedelta(minutes=25)
        
        return access_token


async def parse_text_with_gigachat(text: str, protocol_type: str = "vertical") -> Dict[str, Any]:
    """
    Парсит текст через GigaChat API используя прямое обращение к API
    Оптимизировано с кэшированием токена
    """
    # Выбираем промпт
    if protocol_type == "stair":
        prompt_template = STAIR_LADDER_PROMPT
    else:
        prompt_template = VERTICAL_LADDER_PROMPT
    
    prompt = prompt_template.format(user_text=text)
    
    # Получаем токен доступа (с кэшированием)
    access_token = await get_gigachat_access_token()
    
    # Отправляем запрос к GigaChat API
    async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
        response = await client.post(
            f"{GIGACHAT_API_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            },
            json={
                "model": "GigaChat",
                "messages": [
                    {"role": "system", "content": "Верни только валидный JSON, без markdown, без объяснений."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 2000
            }
        )
        
        if response.status_code != 200:
            error_text = response.text[:500]
            raise ValueError(f"Ошибка GigaChat API: {response.status_code} - {error_text}")
        
        try:
            data = response.json()
        except:
            raise ValueError(f"Не удалось распарсить JSON ответа: {response.text[:200]}")
        
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        if not content:
            raise ValueError(f"Пустой ответ от GigaChat. Ответ: {data}")
    
    # Парсим JSON из ответа
    try:
        # Убираем markdown форматирование если есть
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        result = json.loads(content)
        return result
    except json.JSONDecodeError:
        # Пытаемся извлечь JSON из текста
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            return result
        raise ValueError(f"Не удалось распарсить JSON из ответа GigaChat: {content[:200]}")


async def detect_protocol_type(text: str) -> str:
    """
    Определяет тип протокола из текста
    
    Returns:
        "vertical", "stair" или "roof"
    """
    text_lower = text.lower()
    
    if any(word in text_lower for word in ["маршев", "марш", "площадк"]):
        return "stair"
    elif any(word in text_lower for word in ["ограждени", "кровл", "парапет"]):
        return "roof"
    else:
        return "vertical"  # По умолчанию

