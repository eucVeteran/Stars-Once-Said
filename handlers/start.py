"""Роутер старта: приветствие с картинкой, язык, выдача ссылки, вход по ссылке."""
import os

from aiogram import Bot, F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

import db
import i18n
from callbacks import LangCallback
from keyboards import GET_LINK, main_keyboard
from states import Compose

router = Router(name="start")

# Картинка приветствия (баннер). Если файла нет — шлём текст без фото.
WELCOME_IMAGE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "assets", "welcome.png"
)

# Username бота кэшируется после первого запроса.
_bot_username: str | None = None


async def _get_bot_username(bot: Bot) -> str:
    global _bot_username
    if _bot_username is None:
        _bot_username = (await bot.get_me()).username
    return _bot_username


async def _send_welcome(message: Message, lang: str) -> None:
    caption = i18n.t(lang, "welcome")
    keyboard = main_keyboard(lang)
    if os.path.exists(WELCOME_IMAGE):
        await message.answer_photo(
            FSInputFile(WELCOME_IMAGE), caption=caption, reply_markup=keyboard
        )
    else:
        await message.answer(caption, reply_markup=keyboard)


@router.message(CommandStart(deep_link=True))
async def start_with_token(
    message: Message, command: CommandObject, state: FSMContext
) -> None:
    """/start <owner_token> — человек пришёл по чужой ссылке."""
    lang = await i18n.lang_of(message.from_user)
    token = (command.args or "").strip()
    owner_id = await db.get_owner_by_token(token)

    if owner_id is None:
        await message.answer(i18n.t(lang, "invalid_link"))
        return

    if owner_id == message.from_user.id:
        await message.answer(i18n.t(lang, "own_link"))
        return

    await state.set_state(Compose.writing_to_owner)
    await state.update_data(owner_id=owner_id)
    await message.answer(i18n.t(lang, "write_prompt"))


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    """/start без параметров — приветственный баннер с кнопками."""
    await state.clear()
    lang = await i18n.lang_of(message.from_user)
    await message.bot.send_chat_action(message.chat.id, "typing")
    await _send_welcome(message, lang)


@router.callback_query(LangCallback.filter())
async def switch_lang(
    callback: CallbackQuery, callback_data: LangCallback
) -> None:
    """Переключить язык и перерисовать приветствие на месте."""
    lang = callback_data.code
    await db.set_user_lang(callback.from_user.id, lang)

    caption = i18n.t(lang, "welcome")
    keyboard = main_keyboard(lang)
    message = callback.message
    try:
        if getattr(message, "photo", None):
            await message.edit_caption(caption=caption, reply_markup=keyboard)
        else:
            await message.edit_text(caption, reply_markup=keyboard)
    except Exception:
        # Сообщение могло устареть/не измениться — просто игнорируем.
        pass
    await callback.answer()


@router.callback_query(F.data == GET_LINK)
async def send_link(callback: CallbackQuery, bot: Bot) -> None:
    """Выдать владельцу его персональную ссылку."""
    lang = await i18n.lang_of(callback.from_user)
    await bot.send_chat_action(callback.message.chat.id, "typing")

    token = await db.get_or_create_owner_token(callback.from_user.id)
    username = await _get_bot_username(bot)
    link = f"https://t.me/{username}?start={token}"

    await callback.message.answer(i18n.t(lang, "link_msg", link=link))
    await callback.answer()
