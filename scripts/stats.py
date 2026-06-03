"""Сводка по базе данных бота (только чтение).

Запуск локально:
    python scripts/stats.py
    DB_PATH=/path/to/stars.db python scripts/stats.py

В контейнере на Railway (вкладка Console у сервиса):
    python scripts/stats.py
    # DB_PATH там уже = /data/stars.db (задан в Dockerfile)

Скрипт не трогает данные и не требует BOT_TOKEN — читает только DB_PATH.
"""
import os
import sqlite3
import sys

DB_PATH = os.getenv("DB_PATH", "stars.db")


def main() -> None:
    if not os.path.exists(DB_PATH):
        print(f"БД не найдена по пути: {DB_PATH}")
        print("Похоже, бот ещё ни разу не запускался (база создаётся при старте).")
        sys.exit(0)

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    def scalar(sql: str):
        return db.execute(sql).fetchone()[0]

    print(f"📂 База: {DB_PATH}\n")

    owners = scalar("SELECT COUNT(*) FROM owners")
    threads = scalar("SELECT COUNT(*) FROM threads")
    senders = scalar("SELECT COUNT(DISTINCT sender_id) FROM threads")
    active_owners = scalar("SELECT COUNT(DISTINCT owner_id) FROM threads")
    users = scalar("SELECT COUNT(*) FROM users")

    print("📊 Сводка")
    print(f"  Владельцев (выдано ссылок):       {owners}")
    print(f"  Диалогов (пар владелец↔отправитель): {threads}")
    print(f"  Уникальных отправителей:           {senders}")
    print(f"  Владельцев, которым уже написали:  {active_owners}")
    print(f"  Сохранённых языковых предпочтений: {users}")

    langs = db.execute(
        "SELECT lang, COUNT(*) AS n FROM users GROUP BY lang ORDER BY n DESC"
    ).fetchall()
    if langs:
        print("\n🌍 Языки")
        for row in langs:
            print(f"  {row['lang']}: {row['n']}")

    top = db.execute(
        "SELECT owner_id, COUNT(*) AS n FROM threads "
        "GROUP BY owner_id ORDER BY n DESC LIMIT 5"
    ).fetchall()
    if top:
        print("\n🔥 Топ владельцев по числу входящих диалогов")
        for row in top:
            print(f"  owner_id={row['owner_id']}: {row['n']} диалог(ов)")

    rng = db.execute(
        "SELECT MIN(created_at) AS a, MAX(created_at) AS b FROM owners"
    ).fetchone()
    if rng and rng["a"]:
        from datetime import datetime, timezone

        fmt = lambda ts: datetime.fromtimestamp(ts, timezone.utc).strftime(
            "%Y-%m-%d %H:%M UTC"
        )
        print("\n🕒 Первая / последняя выданная ссылка")
        print(f"  {fmt(rng['a'])}  →  {fmt(rng['b'])}")

    db.close()


if __name__ == "__main__":
    main()
