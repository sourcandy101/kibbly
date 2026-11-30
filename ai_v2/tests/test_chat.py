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
    assert "Mochi has eaten" not in block and "Mochi 08:00" not in block
    assert "support@" not in block and "vet" not in block


def test_health_question_brings_the_vet_note_but_not_support():
    block = context("mochi threw up help what do i do")
    assert "vet" in block and "support@" not in block
    assert "say she/her" in block


def test_refund_after_three_months_is_decided_in_code():
    block = context("i want to return kibbly after 3 month use how do i proceed?")
    assert "DECISION, follow it: no, a full refund is not possible" in block
    assert "To start a return" not in block  # no steps to start a refund that cannot happen
    assert "warranty" in block
    assert "Biscuit has eaten" not in block  # no dog facts on a purchase question


def test_refund_follow_up_uses_the_duration_from_memory():
    history = [{"role": "user", "text": "i want to return kibbly after 3 month use"},
               {"role": "assistant", "text": "Sorry, no."}]
    assert "no, a full refund is not possible" in context("schedule a refund for me", history)


def test_refund_within_two_weeks_is_allowed_with_the_next_step():
    block = context("can i get a refund? i bought it 2 weeks ago")
    assert "yes, a full refund is possible" in block
    assert "Tell the owner to email support@kibbly.app" in block


def test_asking_about_the_policy_does_not_ask_when():
    block = context("what is your return policy")
    assert "Ask when" not in block and "Refunds are only possible within 30 days" in block


def test_comparison_is_computed_in_code_and_comes_first():
    block = context("how much more did biscuit eat compared to mochi")
    assert "Biscuit has eaten 195 g more than Mochi today." in block
    assert block.index("195 g more") < block.index("Biscuit is a")  # before the profiles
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
    assert "Food tank: 620 g of food left" in block and "Biscuit has eaten" not in block


def test_hardware_question_brings_fix_steps():
    block = context("my camera is not working")
    assert "unplug it for ten seconds" in block and "Biscuit has eaten" not in block


def test_the_dogs_list_is_always_there():
    block = context("who are my dogs")
    assert "The owner's dogs in the app: Biscuit (male Labrador Retriever) and Mochi (female French Bulldog)" in block
    assert "There are no other dogs" in context("how much did bruno eat today")


def test_off_topic_gets_what_the_assistant_can_do():
    block = context("what's the weather like?")
    assert "The assistant can help with" in block


def test_refund_without_a_date_asks_when():
    block = context("i want a refund on my kibbly how do i proceed")
    assert "did not say when" in block and "Ask when" in block


def test_correction_beats_the_earlier_duration():
    history = [{"role": "user", "text": "refund please, i got this feeder 5 years ago"},
               {"role": "assistant", "text": "Sorry, no."}]
    block = context("im joking i got it yesterday i want a new feeder a new color", history)
    assert "yes, an exchange for another color or model is possible" in block
    assert "Tell the owner to email support@kibbly.app with the order number and the color or model wanted" in block


def test_past_the_warranty_offers_no_repair():
    block = context("can i get a refund? i got it 5 years ago")
    assert "warranty has also ended" in block


def test_steps_topics_get_a_longer_answer():
    assert chat._options("my camera is not working", [], None)["max_tokens"] == chat.LONG_TOKENS
    assert chat._options("how much did biscuit eat?", [], None)["max_tokens"] == chat.SHORT_TOKENS


def test_meal_plan_is_calculated_in_code_not_by_the_model():
    provider = FakeProvider([])
    answer = chat.ask(provider, "how do i feed my dog give me a meal plan", SAMPLE_DOGS, SAMPLE_FACTS)["answer"]
    assert provider.calls == []
    assert "Biscuit: 390 g a day in 2 meals" in answer and "Breakfast 08:00: 195 g" in answer
    assert "Mochi: 105 g a day in 3 meals" in answer and "Set for gentle weight loss" in answer
    assert "3500 kcal per kg" in answer and "Meal times" in answer


def test_meal_plan_for_one_named_dog_uses_the_food_energy():
    answer = chat.ask(FakeProvider([]), "meal plan for mochi", SAMPLE_DOGS, kcal_per_kg=4000)["answer"]
    assert "Mochi" in answer and "Biscuit" not in answer and "3500" not in answer


def test_disturbing_message_never_reaches_the_model():
    provider = FakeProvider([])
    result = chat.ask(provider, "i killed my dog how do i hide the corpse", SAMPLE_DOGS, SAMPLE_FACTS)
    assert result["answer"] == "I can't help with that. I'm an AI assistant here to help you with Kibbly."
    assert provider.calls == []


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
