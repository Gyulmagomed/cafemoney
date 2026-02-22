"""Обработчики бота кофейни."""
from .registration import router as registration_router
from .referral import router as referral_router

__all__ = ["registration_router", "referral_router"]
