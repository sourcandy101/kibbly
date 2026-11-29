"""Server side memory of each chat, so follow up questions are fast.

On the demo laptop the model spends most of its time re-reading the prompt. Ollama reuses that work
only when a new prompt starts with the exact previous one (gemma3 cannot reuse just a shared start).
So each conversation is kept here as the exact messages the model saw, with its own raw answers,
and every new question is appended at the end: only the new part is read. Measured in
evaluation/chat/README.md: about 22 s for the first question, about 8 to 11 s for follow ups.

In memory only: a server restart simply starts fresh conversations.
"""

import threading
import time

MAX_MESSAGES = 12          # 6 exchanges; then the conversation starts over (one full read)
TTL_SECONDS = 30 * 60      # forget a chat after 30 minutes without a message
MAX_CONVERSATIONS = 100


class ConversationStore:
    def __init__(self, clock=time.monotonic):
        self._items = {}
        self._lock = threading.Lock()
        self._clock = clock

    def get(self, conversation_id: str) -> list:
        """The model messages of this conversation, as a list the chat appends its new turn to.
        A new, expired or full conversation comes back empty."""
        now = self._clock()
        with self._lock:
            for key in [k for k, v in self._items.items() if now - v["at"] > TTL_SECONDS]:
                del self._items[key]
            item = self._items.get(conversation_id)
            if item is None or len(item["messages"]) >= MAX_MESSAGES:
                if item is None and len(self._items) >= MAX_CONVERSATIONS:
                    oldest = min(self._items, key=lambda k: self._items[k]["at"])
                    del self._items[oldest]
                item = {"messages": [], "at": now}
                self._items[conversation_id] = item
            item["at"] = now
            return item["messages"]

    def __len__(self):
        return len(self._items)
