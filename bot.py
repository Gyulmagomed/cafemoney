"""
Бот кофейни: регистрация по номеру телефона, реферальная система, QR для кассы.
Запуск: установите BOT_TOKEN и BOT_USERNAME, затем python bot.py
"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, BOT_USERNAME, PROXY
from database import init_db
from handlers import registration_router, referral_router

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    if not BOT_TOKEN:
        logger.error("Укажите BOT_TOKEN в переменных окружения или в config.py")
        sys.exit(1)
    if BOT_USERNAME == "your_coffee_bot":
        logger.warning(
            "Укажите BOT_USERNAME в config.py или BOT_USERNAME в окружении "
            "для корректных реферальных ссылок (без @)"
        )

    await init_db()

    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(registration_router)
    dp.include_router(referral_router)

    session = None
    if PROXY:
        session = AiohttpSession(proxy=PROXY)
        logger.info("Используется прокси: %s", PROXY.split("@")[-1] if "@" in PROXY else PROXY)

    bot = Bot(
        token=BOT_TOKEN,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    try:
        logger.info("Бот запущен")
        await dp.start_polling(bot)
    except Exception as e:
        if "getaddrinfo failed" in str(e) or "Cannot connect to host" in str(e):
            logger.error(
                "Не удаётся подключиться к api.telegram.org (DNS или сеть). "
                "Проверьте интернет, VPN или задайте прокси: переменная PROXY в config.py или окружении."
            )
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
