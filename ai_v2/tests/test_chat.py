"""Ask Kibbly chat: grounding and the fallback, with a fake provider (no model)."""

from fastapi.testclient import TestClient

from kibbly_ai.api.app import create_app
from kibbly_ai.language import chat
from kibbly_ai.language.providers import FakeProvider, ProviderError


class BrokenProvider(FakeProvider):
    def generate(self, system, user, json_output=True):
        raise ProviderError("Ollama down")


BISCUIT = {"name": "Biscuit", "breed": "Labrador", "weight_kg": 28, "age_months": 32, "neutered": True}


def test_facts_block_lists_the_dog_and_logs():
    block = chat.build_facts(BISCUIT, ["Ate 280 g at breakfast."])
    assert "Biscuit" in block and "Labrador" in block
    assert "Ate 280 g at breakfast." in block


def test_context_includes_help_notes_support_and_policy():
    context = chat.build_context(BISCUIT, ["Ate 280 g at breakfast."])
    assert "Kibbly help notes" in context
    assert "support@kibbly.app" in context     # a real contact to give, not "app screens"
    assert "Return policy" in context          # can answer returns instead of deflecting


def test_ask_passes_safety_and_facts_to_the_model():
    provider = FakeProvider(["Biscuit ate well today."])
    result = chat.ask(provider, BISCUIT, "How did Biscuit eat?", ["Ate 280 g at breakfast."])
    assert result["answer"] == "Biscuit ate well today."
    system, user = provider.calls[0]
    assert "vet" in system.lower() and "only" in system.lower()
    assert "Ate 280 g at breakfast." in user and "How did Biscuit eat?" in user


def test_ask_falls_back_when_the_model_is_down():
    result = chat.ask(BrokenProvider([]), BISCUIT, "anything")
    assert result["answer"] == chat.FALLBACK


def test_ask_falls_back_on_an_empty_answer():
    result = chat.ask(FakeProvider(["   "]), BISCUIT, "anything")
    assert result["answer"] == chat.FALLBACK


def test_chat_endpoint_with_an_inline_dog():
    provider = FakeProvider(["Biscuit is doing fine."])
    app = create_app(provider_factory=lambda: provider)
    r = TestClient(app).post("/chat", json={"question": "How is Biscuit?", "dog": BISCUIT,
                                            "facts": ["Ate 280 g at breakfast."]})
    assert r.status_code == 200
    body = r.json()
    assert body["dog"] == "Biscuit"
    assert body["answer"] == "Biscuit is doing fine."


def test_chat_answers_a_general_question_without_a_dog():
    provider = FakeProvider(["Kibbly Club adds video history and a vet report."])
    app = create_app(provider_factory=lambda: provider)
    r = TestClient(app).post("/chat", json={"question": "What is Kibbly Club?"})
    assert r.status_code == 200
    assert r.json()["dog"] == "Kibbly"
    # The help notes are in the prompt the model saw, so it can answer about the product.
    assert "Kibbly help notes" in provider.calls[0][1]


def test_chat_missing_dog_id_is_404():
    app = create_app(provider_factory=lambda: FakeProvider(["x"]))
    assert TestClient(app).post("/chat", json={"question": "hi", "dog_id": "nope"}).status_code == 404


def test_stream_yields_the_answer():
    pieces = list(chat.stream(FakeProvider(["Biscuit is doing fine."]), BISCUIT, "How is Biscuit?"))
    assert "".join(pieces) == "Biscuit is doing fine."


def test_stream_falls_back_when_the_model_is_down():
    assert list(chat.stream(BrokenProvider([]), BISCUIT, "anything")) == [chat.FALLBACK]


def test_chat_stream_endpoint_returns_text():
    app = create_app(provider_factory=lambda: FakeProvider(["Biscuit is doing fine."]))
    r = TestClient(app).post("/chat/stream", json={"question": "How is Biscuit?", "dog": BISCUIT})
    assert r.status_code == 200
    assert r.text == "Biscuit is doing fine."
