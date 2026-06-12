import requests
import time
import urllib3
from config import GIGACHAT_AUTHORIZATION_KEY

# Отключаем предупреждения о самоподписанном сертификате Сбера
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

_token = None
_token_expires_at = 0

def get_token():
    """
    Получает временный Access token, используя Authorization key.
    Токен кэшируется на 29 минут.
    """
    global _token, _token_expires_at
    # Если токен ещё действителен (запас 60 сек), возвращаем его
    if _token and time.time() < _token_expires_at - 60:
        return _token

    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': '6f1b2c3d-4a5e-6789-0abc-def123456789',  # статический UUID
        'Authorization': f'Basic {GIGACHAT_AUTHORIZATION_KEY}'
    }
    payload = {
        'grant_type': 'client_credentials',
        'scope': 'GIGACHAT_API_PERS'
    }
    resp = requests.post(AUTH_URL, data=payload, headers=headers, verify=False)

    if resp.status_code == 200:
        data = resp.json()
        # Проверяем наличие access_token
        if 'access_token' not in data:
            raise Exception(f"В ответе нет access_token. Получено: {data}")
        _token = data['access_token']

        # Пытаемся получить время жизни токена
        if 'expires_in' in data:
            # expires_in в секундах
            _token_expires_at = time.time() + data['expires_in']
        elif 'expires_at' in data:
            # expires_at – абсолютное время в UNIX (секундах)
            _token_expires_at = data['expires_at']
        else:
            # Если нет информации, ставим стандартные 30 минут (1800 сек)
            print("⚠ В ответе нет поля expires_in или expires_at, ставлю срок по умолчанию 30 минут.")
            _token_expires_at = time.time() + 1800

        return _token
    else:
        raise Exception(f"Ошибка получения токена GigaChat: {resp.status_code} {resp.text}")

def send_prompt(prompt: str) -> str:
    """Отправляет запрос нейросети и возвращает ответ."""
    token = get_token()
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    json_data = {
        "model": "GigaChat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
    resp = requests.post(API_URL, headers=headers, json=json_data, verify=False)
    if resp.status_code == 200:
        data = resp.json()
        return data['choices'][0]['message']['content'].strip()
    else:
        raise Exception(f"Ошибка GigaChat API: {resp.status_code} {resp.text}")