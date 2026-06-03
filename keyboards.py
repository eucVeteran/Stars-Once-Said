"""Inline-клавиатуры (локализованные)."""
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

import i18n
from callbacks import LangCallback, ReplyCallback

GET_LINK = "get_link"


def main_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Клавиатура приветствия: получить ссылку + переключить язык."""
    builder = InlineKeyboardBuilder()
    builder.button(text=i18n.t(lang, "btn_get_link"), callback_data=GET_LINK)
    target = i18n.other(lang)
    builder.button(
        text=i18n.LANG_NAMES[target],
        callback_data=LangCallback(code=target),
    )
    builder.adjust(1)  # по одной кнопке в ряд
    return builder.as_markup()


def reply_keyboard(thread_id: int, lang: str) -> InlineKeyboardMarkup:
    """Кнопка «Ответить» под анонимным сообщением (в языке получателя)."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text=i18n.t(lang, "btn_reply"),
        callback_data=ReplyCallback(thread_id=thread_id),
    )
    return builder.as_markup()
