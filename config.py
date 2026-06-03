"""Загрузка конфигурации из переменных окружения."""
import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN не задан. Скопируй .env.example в .env и впиши токен от @BotFather."
    )

# Путь к файлу SQLite. По умолчанию рядом с проектом.
DB_PATH = os.getenv("DB_PATH", "stars.db")
