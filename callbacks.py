"""Описание callback-данных для inline-кнопок."""
from aiogram.filters.callback_data import CallbackData


class ReplyCallback(CallbackData, prefix="reply"):
    """Кнопка «Ответить». Несёт id диалога для маршрутизации ответа."""
    thread_id: int


class LangCallback(CallbackData, prefix="lang"):
    """Кнопка переключения языка. Несёт код целевого языка ('en'/'ru')."""
    code: str
