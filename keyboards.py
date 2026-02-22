"""Клавиатуры бота."""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_phone_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой «Поделиться номером телефона»."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="📱 Отправить номер телефона", request_contact=True)
    )
    builder.adjust(1)
    return builder.as_markup(
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Нажмите кнопку ниже",
    )


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Основное меню после регистрации."""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🎫 Мой QR-код"))
    builder.add(KeyboardButton(text="👥 Мои рефералы"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)
