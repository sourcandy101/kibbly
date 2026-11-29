"""Server kept conversations: exact turns for fast follow ups, limits and expiry (no model)."""

from fastapi.testclient import TestClient

from evaluation.chat.cases import SAMPLE_DOGS, SAMPLE_FACTS
from kibbly_ai.api.app import create_app
from kibbly_ai.language import chat
from kibbly_ai.language.conversations import MAX_MESSAGES, TTL_SECONDS, ConversationStore
from kibbly_ai.language.providers import LLMProvider


class CaptureProvider(LLMProvider):
    """Records the earlier turns it was sent and answers in order."""

    name = "capture"

    def __init__(self, answers):
        self.answers, self.histories = list(answers), []

    def generate_stream(self, system, user, history=None, temperature=None, max_tokens=None):
        self.histories.append(list(history or []))
        yield self.answers.pop(0)


def test_follow_up_sends_the_exact_earlier_turn_with_the_raw_answer():
    provider, conversation = CaptureProvider(["Kibbly: Biscuit ate 280 g 🐶🎉", "Mochi ate 85 g."]), []
    first = chat.ask(provider, "how much did biscuit eat?", SAMPLE_DOGS, SAMPLE_FACTS, conversation=conversation)
    assert first["answer"] == "Biscuit ate 280 g 🐶"             # cleaned for the owner
    assert conversation[1]["content"] == "Kibbly: Biscuit ate 280 g 🐶🎉"  # raw for the model's cache
    chat.ask(provider, "and mochi?", SAMPLE_DOGS, SAMPLE_FACTS, conversation=conversation)
    assert provider.histories[1] == conversation[:2]
    assert len(conversation) == 4


def test_small_talk_is_not_added_to_the_conversation():
    conversation = []
    chat.ask(CaptureProvider([]), "hello", conversation=conversation, owner_name="Amira")
    assert conversation == []


def test_stream_appends_the_turn_when_done():
    conversation = []
    pieces = list(chat.stream(CaptureProvider(["Mochi ate 85 g."]), "how much did mochi eat?", SAMPLE_DOGS,
                              conversation=conversation))
    assert "".join(pieces) == "Mochi ate 85 g." and len(conversation) == 2


def test_store_returns_the_same_conversation_and_starts_over_when_full():
    store = ConversationStore()
    messages = store.get("a")
    messages.extend([{"role": "user", "content": "x"}] * MAX_MESSAGES)
    assert store.get("a") == []          # full: starts over
    assert store.get("a") is store.get("a")


def test_store_forgets_old_conversations():
    now = [0.0]
    store = ConversationStore(clock=lambda: now[0])
    store.get("a").append({"role": "user", "content": "x"})
    now[0] = TTL_SECONDS + 1
    assert store.get("a") == []


def test_endpoint_keeps_the_conversation_between_calls():
    provider = CaptureProvider(["Biscuit ate 280 g.", "Mochi ate 85 g."])
    client = TestClient(create_app(provider_factory=lambda: provider))
    payload = {"dogs": SAMPLE_DOGS, "facts": SAMPLE_FACTS, "conversation_id": "chat-1"}
    client.post("/chat", json={**payload, "question": "how much did biscuit eat?"})
    client.post("/chat", json={**payload, "question": "and mochi?"})
    assert len(provider.histories[1]) == 2 and provider.histories[1][1]["content"] == "Biscuit ate 280 g."
