"""База данных пользователей и рефералов."""
import aiosqlite
import secrets
from config import DATABASE_PATH

DB_PATH = DATABASE_PATH


def _generate_referral_code() -> str:
    """Генерирует уникальный короткий реферальный код."""
    return secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8].upper()


async def init_db() -> None:
    """Создаёт таблицы при первом запуске."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                phone TEXT NOT NULL,
                username TEXT,
                full_name TEXT,
                referral_code TEXT UNIQUE NOT NULL,
                referred_by INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referred_by) REFERENCES users(user_id)
            )
        """)
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_referral_code ON users(referral_code)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_referred_by ON users(referred_by)"
        )
        await db.commit()


async def get_user(user_id: int) -> dict | None:
    """Возвращает пользователя по user_id или None."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def get_user_by_referral_code(code: str) -> dict | None:
    """Возвращает пользователя по реферальному коду."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE referral_code = ?", (code.upper(),)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def create_user(
    user_id: int,
    phone: str,
    *,
    username: str | None = None,
    full_name: str | None = None,
    referred_by: int | None = None,
) -> str:
    """
    Создаёт пользователя и возвращает его реферальный код.
    Если пользователь уже есть — возвращает существующий код.
    """
    existing = await get_user(user_id)
    if existing:
        return existing["referral_code"]

    code = _generate_referral_code()
    while await get_user_by_referral_code(code):
        code = _generate_referral_code()

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO users (user_id, phone, username, full_name, referral_code, referred_by)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, phone, username, full_name, code, referred_by),
        )
        await db.commit()
    return code


async def count_referrals(user_id: int) -> int:
    """Количество приглашённых пользователей."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT COUNT(*) FROM users WHERE referred_by = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0


async def get_referral_code(user_id: int) -> str | None:
    """Возвращает реферальный код пользователя или None."""
    user = await get_user(user_id)
    return user["referral_code"] if user else None
