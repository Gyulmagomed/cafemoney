"""Конфигурация бота кофейни."""
import os
from pathlib import Path

# Токен бота от @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "8541132484:AAEdd9tEIcB40bPEC78KbBtX630s10cRBDE")

# Путь к базе данных
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "coffee_bot.db"

# Имя бота для формирования реферальных ссылок (без @)
# Укажите после создания бота в @BotFather
BOT_USERNAME = os.getenv("BOT_USERNAME", "magashka_store_bot")

# Префикс реферальной ссылки в /start
REFERRAL_START_PREFIX = "ref_"

# Прокси (если api.telegram.org недоступен: блокировка, корпоративная сеть).
# Примеры: "http://127.0.0.1:7890", "socks5://user:pass@host:1080"
# Для socks4/socks5: pip install aiohttp-socks
PROXY = os.getenv("PROXY", "").strip() or None
