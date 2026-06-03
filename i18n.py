"""Локализация (en, ru).

Строки интерфейса бота. Язык определяется так: явно выбранный язык из БД,
иначе — язык клиента Telegram (language_code), иначе — английский.
"""
import db

DEFAULT = "en"
LANGS = ("en", "ru")

# Подписи кнопок переключения языка (показываем язык, на который переключим).
LANG_NAMES = {
    "en": "🇬🇧 English",
    "ru": "🇷🇺 Русский",
}

TEXTS = {
    "en": {
        "welcome": (
            "👋 <b>Welcome to Stars Once Said</b> ⭐️\n\n"
            "Get your personal link and share it anywhere. Anyone who opens it "
            "can write to you <b>anonymously</b> — you won't see who they are.\n\n"
            "And you can reply just as anonymously. ✨"
        ),
        "btn_get_link": "🔗 Get my link",
        "btn_reply": "✍️ Reply",
        "link_msg": (
            "🔗 <b>Your personal link</b>\n\n"
            "{link}\n\n"
            "Share it in your bio, stories or chats and wait for "
            "anonymous messages. 💌"
        ),
        "own_link": (
            "🙂 This is your own link.\n"
            "Share it with others so they can message you anonymously."
        ),
        "invalid_link": "🤷 This link is invalid or expired.",
        "write_prompt": (
            "✍️ Write a text message — it will reach the recipient "
            "<b>anonymously</b> (they won't see who you are). 🌟"
        ),
        "sent_ok": "✅ Sent anonymously.\nYou can write again. 💬",
        "reply_prompt": (
            "✍️ Write your reply — it will be delivered <b>anonymously</b> "
            "to whoever sent this message. 🌟"
        ),
        "reply_delivered": "✅ Your reply was delivered anonymously. 💫",
        "thread_not_found": "⚠️ Conversation not found.",
        "only_text": "✋ For now the bot accepts <b>text</b> messages only.",
        "fallback": (
            "ℹ️ To get your link — send /start.\n"
            "To message someone anonymously — open their link."
        ),
    },
    "ru": {
        "welcome": (
            "👋 <b>Добро пожаловать в Stars Once Said</b> ⭐️\n\n"
            "Получи свою персональную ссылку и поделись ею где угодно. Любой, "
            "кто перейдёт по ней, сможет написать тебе <b>анонимно</b> — ты не "
            "увидишь, кто это.\n\n"
            "А ты сможешь так же анонимно ответить. ✨"
        ),
        "btn_get_link": "🔗 Получить мою ссылку",
        "btn_reply": "✍️ Ответить",
        "link_msg": (
            "🔗 <b>Твоя персональная ссылка</b>\n\n"
            "{link}\n\n"
            "Добавь её в профиль, истории или чаты и жди "
            "анонимных сообщений. 💌"
        ),
        "own_link": (
            "🙂 Это твоя собственная ссылка.\n"
            "Поделись ею с другими, чтобы получать анонимные сообщения."
        ),
        "invalid_link": "🤷 Ссылка недействительна или устарела.",
        "write_prompt": (
            "✍️ Напиши сообщение текстом — оно придёт получателю "
            "<b>анонимно</b> (он не увидит, кто ты). 🌟"
        ),
        "sent_ok": "✅ Отправлено анонимно.\nМожешь написать ещё. 💬",
        "reply_prompt": (
            "✍️ Напиши ответ — он будет доставлен <b>анонимно</b> тому, "
            "кто прислал это сообщение. 🌟"
        ),
        "reply_delivered": "✅ Ответ доставлен анонимно. 💫",
        "thread_not_found": "⚠️ Диалог не найден.",
        "only_text": "✋ Пока бот принимает только <b>текстовые</b> сообщения.",
        "fallback": (
            "ℹ️ Чтобы получить свою ссылку — отправь /start.\n"
            "Чтобы написать кому-то анонимно — перейди по его ссылке."
        ),
    },
}


def normalize(code: str | None) -> str:
    """Свести код языка Telegram к поддерживаемому ('ru' или 'en')."""
    return "ru" if (code or "").lower().startswith("ru") else "en"


def other(lang: str) -> str:
    """Противоположный язык — для кнопки переключения."""
    return "en" if lang == "ru" else "ru"


def t(lang: str, key: str, **kwargs) -> str:
    """Локализованная строка по ключу с подстановкой параметров."""
    template = TEXTS.get(lang, TEXTS[DEFAULT]).get(key, TEXTS[DEFAULT][key])
    return template.format(**kwargs) if kwargs else template


async def lang_of(user) -> str:
    """Язык для пользователя aiogram: явный выбор из БД, иначе из Telegram."""
    stored = await db.get_user_lang(user.id)
    return stored or normalize(getattr(user, "language_code", None))


async def lang_of_id(user_id: int) -> str:
    """Язык по user_id (для получателя доставки). Явный выбор или дефолт."""
    return await db.get_user_lang(user_id) or DEFAULT
