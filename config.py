import os

from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Telegram
BOT_TOKEN = os.getenv("BOT_TOKEN")

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Таймер верификации (секунды)
VERIFY_TIMEOUT = int(
    os.getenv(
        "VERIFY_TIMEOUT",
        "180"
    )
)

# Логирование
LOG_FILE = os.getenv(
    "LOG_FILE",
    "spam.log"
)

# Название БД
DB_NAME = os.getenv(
    "DB_NAME",
    "bot.db"
)

# Модель OpenAI
OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

# Если True — бот будет писать больше информации в консоль
DEBUG = (
    os.getenv(
        "DEBUG",
        "False"
    ).lower()
    == "true"
)