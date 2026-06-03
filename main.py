"""Stars Once Said — бот анонимных сообщений.

Точка входа: настраивает бота и диспетчер, подключает роутеры
и запускает long polling. FSM-хранилище — в памяти (MemoryStorage),
поэтому активные режимы написания сбрасываются при перезапуске;
сохранённые данные (owners, threads) живут в SQLite.
"""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import db
from config import BOT_TOKEN
from handlers import messaging_router, start_router


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    await db.init_db()

    # parse_mode=HTML — для оформления собственных сообщений бота.
    # Пользовательский контент доставляется с parse_mode=None (см. handlers).
    bot = Bot(
        BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Порядок важен: start_router перехватывает /start в любом состоянии,
    # messaging_router обрабатывает контент и ответы (catch-all — последним).
    dp.include_router(start_router)
    dp.include_router(messaging_router)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await db.close_db()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
