"""FSM-состояния режима написания."""
from aiogram.fsm.state import State, StatesGroup


class Compose(StatesGroup):
    # Отправитель пришёл по ссылке и пишет владельцу.
    writing_to_owner = State()
    # Кто-то нажал «Ответить» и пишет ответ в рамках конкретного диалога.
    replying = State()
