from pydantic_ai import ModelMessage

from models.thread import Thread
from cachetools import TTLCache

_THREAD_MANAGER = None

class thread_manager():
    def __init__(self):
        self.threads: dict[str, Thread] = {}

    def add_update_message_in_thread(self, thread_id: str, model_message: list[ModelMessage]) -> None:
        thread = self.threads.get(thread_id)
        if thread is not None:
           thread.thread_messages = model_message
           self.threads.update({thread_id: thread})
        else:
            thread = Thread(
                thread_id=thread_id,
                thread_messages=model_message
            )

            self.threads[thread_id] = thread

    def get_message_in_thread(self, thread_id:str, user_id: str | None = None) -> Thread | None:
        thread = self.threads.get(thread_id)
        if thread is None:
            return None
        else:
            return thread


def get_thread_manager():
    global _THREAD_MANAGER

    if _THREAD_MANAGER is None:
        _THREAD_MANAGER = thread_manager()

    return _THREAD_MANAGER
    