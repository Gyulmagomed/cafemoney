"""Регистрация по номеру телефона."""
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, Contact

from config import REFERRAL_START_PREFIX
from database import get_user, create_user, get_user_by_referral_code
from keyboards import get_phone_keyboard, get_main_keyboard

router = Router(name="registration")


class RegistrationStates(StatesGroup):
    waiting_phone = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Обработка /start: проверка реферала, переход к регистрации или в меню."""
    await state.clear()
    user_id = message.from_user.id
    text = (message.text or "").strip()
    referred_by_id: int | None = None

    # Парсим реферальный код из /start ref_КОД
    if text.startswith("/start") and len(text) > 7:
        rest = text.split(maxsplit=1)[-1]
        if rest.startswith(REFERRAL_START_PREFIX):
            code = rest[len(REFERRAL_START_PREFIX) :].strip()
            if code:
                referrer = await get_user_by_referral_code(code)
                if referrer and referrer["user_id"] != user_id:
                    referred_by_id = referrer["user_id"]

    user = await get_user(user_id)
    if user:
        # Уже зарегистрирован
        await message.answer(
            f"Снова здравствуйте! Ваш реферальный код: <code>{user['referral_code']}</code>\n"
            "Покажите QR-код на кассе или приглашайте друзей по ссылке.",
            reply_markup=get_main_keyboard(),
        )
        return

    # Нужна регистрация
    if referred_by_id is not None:
        await state.update_data(referred_by=referred_by_id)
        await message.answer(
            "Вы перешли по реферальной ссылке. Для регистрации поделитесь номером телефона."
        )
    else:
        await message.answer(
            "Добро пожаловать в бот кофейни! Для регистрации поделитесь номером телефона — "
            "так мы сможем начислять бонусы и идентифицировать вас на кассе."
        )

    await state.set_state(RegistrationStates.waiting_phone)
    await message.answer(
        "Нажмите кнопку ниже, чтобы отправить номер телефона:",
        reply_markup=get_phone_keyboard(),
    )


@router.message(RegistrationStates.waiting_phone, F.contact)
async def process_contact(message: Message, state: FSMContext, contact: Contact) -> None:
    """Принимаем контакт (номер телефона) и завершаем регистрацию."""
    if contact.user_id != message.from_user.id:
        await message.answer("Пожалуйста, отправьте именно свой номер телефона.")
        return

    phone = contact.phone_number or ""
    if not phone:
        await message.answer("Не удалось получить номер. Попробуйте ещё раз.")
        return

    data = await state.get_data()
    referred_by = data.get("referred_by")

    code = await create_user(
        user_id=message.from_user.id,
        phone=phone,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        referred_by=referred_by,
    )
    await state.clear()

    ref_text = ""
    if referred_by:
        ref_text = "\nВам начислены бонусы за переход по реферальной ссылке."

    await message.answer(
        f"Регистрация прошла успешно.{ref_text}\n\n"
        f"Ваш реферальный код: <code>{code}</code>\n"
        "Используйте кнопку «Мой QR-код», чтобы показать его на кассе.",
        reply_markup=get_main_keyboard(),
    )


@router.message(RegistrationStates.waiting_phone)
async def wrong_input_phone(message: Message) -> None:
    """Если в состоянии ожидания телефона прислали не контакт."""
    await message.answer(
        "Пожалуйста, нажмите кнопку «Отправить номер телефона» — "
        "иначе мы не сможем зарегистрировать вас."
    )
