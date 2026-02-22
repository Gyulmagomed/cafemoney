"""Реферальная система и QR-код для кассы."""
import io
import qrcode
from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile

from config import BOT_USERNAME, REFERRAL_START_PREFIX
from database import get_user, get_referral_code, count_referrals

router = Router(name="referral")


def get_referral_link(code: str) -> str:
    """Формирует реферальную ссылку для бота."""
    payload = f"{REFERRAL_START_PREFIX}{code}"
    return f"https://t.me/{BOT_USERNAME}?start={payload}"


def generate_qr_image(referral_link: str, size: int = 320) -> bytes:
    """Генерирует PNG с QR-кодом по ссылке."""
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(referral_link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    if hasattr(img, "convert") and img.mode != "RGB":
        img = img.convert("RGB")
    img = img.resize((size, size))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


@router.message(F.text == "🎫 Мой QR-код")
async def my_qr(message: Message) -> None:
    """Отправляет пользователю его QR-код для показа на кассе."""
    user_id = message.from_user.id
    code = await get_referral_code(user_id)
    if not code:
        await message.answer(
            "Сначала нужно зарегистрироваться. Отправьте /start и поделитесь номером телефона."
        )
        return

    link = get_referral_link(code)
    qr_bytes = generate_qr_image(link)

    await message.answer_photo(
        BufferedInputFile(qr_bytes, filename="my_qr.png"),
        caption=(
            "Покажите этот QR-код на кассе — по нему вас идентифицируют и начислят бонусы.\n\n"
            f"Ваш код: <code>{code}</code>"
        ),
    )


@router.message(F.text == "👥 Мои рефералы")
async def my_referrals(message: Message) -> None:
    """Показывает количество приглашённых и реферальную ссылку."""
    user_id = message.from_user.id
    user = await get_user(user_id)
    if not user:
        await message.answer(
            "Сначала нужно зарегистрироваться. Отправьте /start и поделитесь номером телефона."
        )
        return

    code = user["referral_code"]
    count = await count_referrals(user_id)
    link = get_referral_link(code)

    await message.answer(
        f"Приглашённых по вашей ссылке: <b>{count}</b>\n\n"
        f"Ваша реферальная ссылка:\n{link}\n\n"
        f"Код для кассы: <code>{code}</code>",
    )
