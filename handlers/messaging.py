"""Роутер сообщений: доставка анонимного текста и ответы по диалогу."""
from aiogram import Bot, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db
import i18n
from callbacks import ReplyCallback
from keyboards import reply_keyboard
from states import Compose

router = Router(name="messaging")


async def deliver(bot: Bot, message: Message, recipient_id: int, thread_id: int) -> bool:
    """Доставить текст новым сообщением (анонимно) с кнопкой «Ответить».

    Текст создаётся заново через send_message, а не пересылается, поэтому
    получатель не видит ни имени, ни username, ни id отправителя.
    Кнопка несёт thread_id — у каждого входящего сообщения своя кнопка,
    которая ведёт ровно к тому, кто его прислал. Подпись кнопки — в языке
    получателя. parse_mode=None — текст не интерпретируется как HTML.

    Возвращает False, если сообщение не текстовое.
    """
    if message.text is None:
        return False

    recipient_lang = await i18n.lang_of_id(recipient_id)
    await bot.send_chat_action(recipient_id, "typing")
    await bot.send_message(
        recipient_id,
        message.text,
        reply_markup=reply_keyboard(thread_id, recipient_lang),
        parse_mode=None,
    )
    return True


@router.callback_query(ReplyCallback.filter())
async def on_reply_pressed(
    callback: CallbackQuery,
    callback_data: ReplyCallback,
    state: FSMContext,
) -> None:
    """Кнопка «Ответить» — перевести пользователя в режим ответа по диалогу."""
    lang = await i18n.lang_of(callback.from_user)
    thread = await db.get_thread(callback_data.thread_id)
    if thread is None:
        await callback.answer(i18n.t(lang, "thread_not_found"), show_alert=True)
        return

    await state.set_state(Compose.replying)
    await state.update_data(thread_id=callback_data.thread_id)

    prompt = i18n.t(lang, "reply_prompt")
    if callback.message is not None:
        # Отвечаем реплаем на конкретное анонимное сообщение, чтобы при
        # нескольких входящих было видно, на какое именно идёт ответ.
        await callback.message.reply(prompt)
    await callback.answer()


@router.message(Compose.writing_to_owner)
async def handle_to_owner(message: Message, state: FSMContext, bot: Bot) -> None:
    """Сообщение от отправителя, пришедшего по ссылке владельца."""
    lang = await i18n.lang_of(message.from_user)
    data = await state.get_data()
    owner_id = data["owner_id"]

    thread_id = await db.get_or_create_thread(owner_id, message.from_user.id)
    if await deliver(bot, message, owner_id, thread_id):
        await message.answer(i18n.t(lang, "sent_ok"))
    else:
        await message.answer(i18n.t(lang, "only_text"))


@router.message(Compose.replying)
async def handle_reply(message: Message, state: FSMContext, bot: Bot) -> None:
    """Ответ в рамках диалога. Работает в обе стороны (владелец ↔ отправитель)."""
    lang = await i18n.lang_of(message.from_user)
    data = await state.get_data()
    thread = await db.get_thread(data["thread_id"])
    if thread is None:
        await message.answer(i18n.t(lang, "thread_not_found"))
        await state.clear()
        return

    owner_id, sender_id = thread
    # Отвечающий — одна из двух сторон; адресат — противоположная.
    recipient_id = sender_id if message.from_user.id == owner_id else owner_id

    if await deliver(bot, message, recipient_id, data["thread_id"]):
        await message.answer(i18n.t(lang, "reply_delivered"))
        await state.clear()
    else:
        await message.answer(i18n.t(lang, "only_text"))


@router.message()
async def fallback(message: Message) -> None:
    """Сообщение без активного режима — подсказываем, что делать."""
    lang = await i18n.lang_of(message.from_user)
    await message.answer(i18n.t(lang, "fallback"))
