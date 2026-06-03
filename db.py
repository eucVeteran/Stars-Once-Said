"""Слой доступа к данным (SQLite через aiosqlite).

Таблицы:
- owners(user_id, owner_token, created_at) — владельцы ссылок.
- threads(thread_id, owner_id, sender_id, created_at) — связка диалога
  для маршрутизации ответов. sender_id хранится только для доставки и
  никогда не показывается получателю.
"""
import os
import secrets
import time

import aiosqlite

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS owners (
    user_id     INTEGER PRIMARY KEY,
    owner_token TEXT    UNIQUE NOT NULL,
    created_at  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS threads (
    thread_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id   INTEGER NOT NULL,
    sender_id  INTEGER NOT NULL,
    created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_threads_owner_sender
    ON threads(owner_id, sender_id);

CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY,
    lang       TEXT    NOT NULL,
    updated_at INTEGER NOT NULL
);
"""

# Единое соединение на процесс. aiosqlite сериализует обращения,
# для бота на long polling этого достаточно.
_db: aiosqlite.Connection | None = None


async def init_db() -> None:
    """Открыть соединение и создать таблицы, если их нет."""
    global _db
    # Создаём каталог под файл БД, если его ещё нет (например, том /data).
    parent = os.path.dirname(DB_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    _db = await aiosqlite.connect(DB_PATH)
    _db.row_factory = aiosqlite.Row
    await _db.executescript(SCHEMA)
    await _db.commit()


async def close_db() -> None:
    if _db is not None:
        await _db.close()


# ---------------------------------------------------------------- owners

async def get_or_create_owner_token(user_id: int) -> str:
    """Вернуть owner_token владельца, создав запись при первом обращении."""
    cur = await _db.execute(
        "SELECT owner_token FROM owners WHERE user_id = ?", (user_id,)
    )
    row = await cur.fetchone()
    if row is not None:
        return row["owner_token"]

    token = _new_unique_token()
    while await _token_exists(token):
        token = _new_unique_token()

    await _db.execute(
        "INSERT INTO owners (user_id, owner_token, created_at) VALUES (?, ?, ?)",
        (user_id, token, int(time.time())),
    )
    await _db.commit()
    return token


async def get_owner_by_token(token: str) -> int | None:
    """user_id владельца по его токену, либо None если токен неизвестен."""
    cur = await _db.execute(
        "SELECT user_id FROM owners WHERE owner_token = ?", (token,)
    )
    row = await cur.fetchone()
    return row["user_id"] if row else None


def _new_unique_token() -> str:
    # ~8 символов url-safe, достаточно коротко для ссылки.
    return secrets.token_urlsafe(6)


async def _token_exists(token: str) -> bool:
    cur = await _db.execute(
        "SELECT 1 FROM owners WHERE owner_token = ?", (token,)
    )
    return await cur.fetchone() is not None


# --------------------------------------------------------------- threads

async def get_or_create_thread(owner_id: int, sender_id: int) -> int:
    """Вернуть thread_id для пары (владелец, отправитель), создав при нужде.

    Один диалог на пару — повторные сообщения переиспользуют поток,
    поэтому ответы всегда находят адресата.
    """
    cur = await _db.execute(
        "SELECT thread_id FROM threads WHERE owner_id = ? AND sender_id = ?",
        (owner_id, sender_id),
    )
    row = await cur.fetchone()
    if row is not None:
        return row["thread_id"]

    cur = await _db.execute(
        "INSERT INTO threads (owner_id, sender_id, created_at) VALUES (?, ?, ?)",
        (owner_id, sender_id, int(time.time())),
    )
    await _db.commit()
    return cur.lastrowid


async def get_thread(thread_id: int) -> tuple[int, int] | None:
    """Вернуть (owner_id, sender_id) по thread_id, либо None."""
    cur = await _db.execute(
        "SELECT owner_id, sender_id FROM threads WHERE thread_id = ?",
        (thread_id,),
    )
    row = await cur.fetchone()
    return (row["owner_id"], row["sender_id"]) if row else None


# ----------------------------------------------------------------- users

async def get_user_lang(user_id: int) -> str | None:
    """Явно выбранный язык пользователя, либо None."""
    cur = await _db.execute(
        "SELECT lang FROM users WHERE user_id = ?", (user_id,)
    )
    row = await cur.fetchone()
    return row["lang"] if row else None


async def set_user_lang(user_id: int, lang: str) -> None:
    """Сохранить выбранный язык пользователя."""
    await _db.execute(
        "INSERT INTO users (user_id, lang, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET "
        "lang = excluded.lang, updated_at = excluded.updated_at",
        (user_id, lang, int(time.time())),
    )
    await _db.commit()
