"""Роутеры бота."""
from .start import router as start_router
from .messaging import router as messaging_router

__all__ = ["start_router", "messaging_router"]
