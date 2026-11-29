"""Ask Kibbly: small talk, choosing only the relevant context, memory, and fallbacks (no model)."""

from fastapi.testclient import TestClient

from evaluation.chat.cases import SAMPLE_DOGS, SAMPLE_FACTS
from kibbly_ai.api.app import create_app
from kibbly_ai.language import chat
from kibbly_ai.language.providers import FakeProvider, ProviderError


class BrokenProvider(FakeProvider):
    def generate(self, system, user, json_output=True):
        raise ProviderError("Ollama down")


def context(question, history=None):
    return chat.build_context(question, SAMPLE_DOGS, SAMPLE_FACTS, history)


# Small talk: instant, named, no model call.

def test_hello_is_instant_and_uses_the_name():
    provider = FakeProvider([])
    result = chat.ask(provider, "hello", SAMPLE_DOGS, SAMPLE_FACTS, owner_name="Amira")
    assert result["answer"] == "Hello Amira! 👋 How can Kibbly help you today?"
    assert result["model"] == "template" and provider.calls == []


def test_how_are_you_does_not_dump_the_status():
    result = chat.ask(FakeProvider([]), "how are you", SAMPLE_DOGS, SAMPLE_FACTS, owner_name="Amira")
    assert "doing great" in result["answer"] and "tank" not in result["answer"].lower()


# Only the context the question needs.

def test_eating_question_gets_only_that_dog_and_no_notes():
    block = context("how much did biscuit eat today?")
    assert "Biscuit has eaten 280 g" in block
    assert "Mochi" not in block
    assert "support@" not in block and "vet" not in block


def test_health_question_brings_the_vet_note_but_not_support():
    block = context("mochi threw up help what do i do")
    assert "vet" in block and "support@" not in block
    assert "say she/her" in block


def test_refund_after_three_months_is_decided_in_code():
    block = context("i want to return kibbly after 3 month use how do i proceed?")
    assert "a refund is NOT possible" in block
    assert "To start a return" not in block  # no steps to start a refund that cannot happen
    assert "warranty" in block
    assert "Biscuit" not in block  # no dog facts on a purchase question


def test_refund_follow_up_uses_the_duration_from_memory():
    history = [{"role": "user", "text": "i want to return kibbly after 3 month use"},
               {"role": "assistant", "text": "Sorry, no."}]
    assert "a refund is NOT possible" in context("schedule a refund for me", history)


def test_refund_within_two_weeks_is_allowed_with_the_next_step():
    block = context("can i get a refund? i bought it 2 weeks ago")
    assert "a full refund IS possible" in block
    assert "To start it, the owner emails support@kibbly.app" in block


def test_comparison_is_computed_in_code_and_comes_first():
    block = context("how much more did biscuit eat compared to mochi")
    first_fact = block.splitlines()[1]
    assert first_fact.startswith("- Biscuit has eaten 195 g more than Mochi today.")
    assert "Breakfast" not in block  # meal lines left out: nothing to redo the math with


def test_no_emoji_on_serious_topics():
    result = chat.ask(FakeProvider(["Sorry, no refund after 30 days. 😔📧"]), "can i get a refund after 3 months?")
    assert result["answer"] == "Sorry, no refund after 30 days."


def test_one_emoji_on_light_topics_but_never_twice_in_a_row():
    happy = chat.ask(FakeProvider(["Biscuit ate it all 🐶🎉"]), "how much did biscuit eat?", SAMPLE_DOGS)
    assert happy["answer"] == "Biscuit ate it all 🐶"
    history = [{"role": "user", "text": "hi"}, {"role": "assistant", "text": "Hello! 👋"}]
    plain = chat.ask(FakeProvider(["Biscuit ate it all 🐶"]), "how much did biscuit eat?", SAMPLE_DOGS, history=history)
    assert plain["answer"] == "Biscuit ate it all"


def test_unknown_detail_gets_the_profile_only():
    block = context("what color is mochi")
    assert "Mochi is a female French Bulldog" in block
    assert "help notes" not in block


def test_food_level_brings_the_tank_line():
    block = context("how much food is left?")
    assert "Food tank: 620 g of food left" in block and "Biscuit" not in block


def test_hardware_question_brings_fix_steps():
    block = context("my camera is not working")
    assert "unplug it for ten seconds" in block and "Biscuit" not in block


# Answers, memory and fallbacks.

def test_answer_drops_a_copied_label():
    result = chat.ask(FakeProvider(["Kibbly: Biscuit ate 280 g."]), "how much did biscuit eat?", SAMPLE_DOGS)
    assert result["answer"] == "Biscuit ate 280 g."


def test_history_becomes_chat_turns():
    turns = chat.history_messages([{"role": "user", "text": "hi"}, {"role": "assistant", "text": "Hello!"},
                                   {"role": "user", "text": ""}])
    assert turns == [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "Hello!"}]


def test_falls_back_when_the_model_is_down():
    assert chat.ask(BrokenProvider([]), "how much food is left?", SAMPLE_DOGS, SAMPLE_FACTS)["answer"] == chat.FALLBACK


def test_falls_back_on_an_empty_answer():
    assert chat.ask(FakeProvider(["   "]), "how much food is left?")["answer"] == chat.FALLBACK


def test_stream_yields_the_answer_without_the_label():
    pieces = list(chat.stream(FakeProvider(["Kibbly: Mochi ate 85 g today."]), "how much did mochi eat?", SAMPLE_DOGS))
    assert "".join(pieces) == "Mochi ate 85 g today."


def test_stream_small_talk_is_instant():
    assert list(chat.stream(FakeProvider([]), "hi", owner_name="Amira")) == ["Hello Amira! 👋 How can Kibbly help you today?"]


def test_stream_falls_back_when_the_model_is_down():
    assert list(chat.stream(BrokenProvider([]), "how much food is left?")) == [chat.FALLBACK]


# Endpoints.

def test_chat_endpoint_answers_with_the_home():
    provider = FakeProvider(["Biscuit has had 280 g so far."])
    app = create_app(provider_factory=lambda: provider)
    r = TestClient(app).post("/chat", json={"question": "how much did biscuit eat?", "dogs": SAMPLE_DOGS,
                                            "facts": SAMPLE_FACTS, "owner_name": "Amira"})
    assert r.status_code == 200 and r.json()["answer"] == "Biscuit has had 280 g so far."
    assert "Biscuit has eaten 280 g" in provider.calls[0][1]


def test_chat_endpoint_greets_by_name():
    app = create_app(provider_factory=lambda: FakeProvider([]))
    r = TestClient(app).post("/chat", json={"question": "Hello!", "owner_name": "Amira"})
    assert r.json()["answer"].startswith("Hello Amira!")


def test_chat_stream_endpoint_returns_text():
    app = create_app(provider_factory=lambda: FakeProvider(["All good with Mochi."]))
    r = TestClient(app).post("/chat/stream", json={"question": "how is mochi eating?", "dogs": SAMPLE_DOGS})
    assert r.status_code == 200 and r.text == "All good with Mochi."


def test_chat_missing_dog_id_is_404():
    app = create_app(provider_factory=lambda: FakeProvider(["x"]))
    assert TestClient(app).post("/chat", json={"question": "hi there you", "dog_id": "nope"}).status_code == 404
