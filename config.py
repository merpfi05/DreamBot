import os
from dotenv import load_dotenv

load_dotenv()  # читаем .env

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GIGACHAT_AUTHORIZATION_KEY = os.getenv("GIGACHAT_AUTHORIZATION_KEY")