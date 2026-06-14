import asyncio
import logging

from aiogram import Bot
from aiogram import Dispatcher

from config import (
    BOT_TOKEN,
    LOG_FILE
)

from storage import (
    init_db
)

from verification import (
    router as verification_router
)

from moderation import (
    router as moderation_router
)

from admin import (
    router as admin_router
)


# -------------------------
# LOGGING
# -------------------------

logging.basicConfig(

    level=logging.INFO,

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),

    handlers=[
        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)


# -------------------------
# BOT
# -------------------------

bot = Bot(
    token=BOT_TOKEN
)

dp = Dispatcher()


# -------------------------
# ROUTERS
# -------------------------

dp.include_router(
    verification_router
)

dp.include_router(
    admin_router
)

dp.include_router(
    moderation_router
)


# -------------------------
# STARTUP
# -------------------------

async def on_startup():

    logging.info(
        "Инициализация БД..."
    )

    await init_db()

    logging.info(
        "База данных готова."
    )


# -------------------------
# MAIN
# -------------------------

async def main():

    await on_startup()

    logging.info(
        "Бот запущен."
    )

    await dp.start_polling(
        bot,
        allowed_updates=dp.resolve_used_update_types()
    )


if __name__ == "__main__":

    try:

        asyncio.run(
            main()
        )

    except KeyboardInterrupt:

        logging.info(
            "Бот остановлен."
        )