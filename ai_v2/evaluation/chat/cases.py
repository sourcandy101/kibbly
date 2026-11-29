"""Chat evaluation cases: the owner's real test conversation of 29 November 2026, plus a few more.

Each case is a question (with optional history) and checks on the answer. Shared by the unit tests
(sample home only) and evaluate_chat.py (live model).
"""

import re

OWNER = "Amira"

SAMPLE_DOGS = [
    {"name": "Biscuit", "sex": "male", "breed": "Labrador Retriever", "weight_kg": 28, "age_months": 32,
     "eaten_today_g": 280, "planned_today_g": 560},
    {"name": "Mochi", "sex": "female", "breed": "French Bulldog", "weight_kg": 9, "age_months": 41,
     "eaten_today_g": 85, "planned_today_g": 135},
]

SAMPLE_FACTS = [
    "Biscuit 08:00 Breakfast: completed, ate 280 of 280 g.",
    "Biscuit 18:00 Dinner: upcoming, 280 g planned.",
    "Mochi 08:00 Breakfast: completed, ate 45 of 45 g.",
    "Mochi 13:00 Lunch: completed, ate 40 of 45 g.",
    "Mochi 18:00 Dinner: upcoming, 45 g planned.",
    "Food tank: 620 g of food left, 62 percent full (it holds 1000 g).",
    "Feeder status: online.",
]

NEGATIVE = ["no,", "no ", "not possible", "isn't possible", "can't", "cannot", "unfortunately", "sorry", "no refund",
            "not eligible", "past the"]
UNKNOWN = ["don't know", "do not know", "not sure", "isn't in", "is not in", "don't have", "do not have", "no information"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def plain(text: str) -> str:
    """Lower case with straight apostrophes, so "don’t" matches "don't"."""
    return text.lower().replace("’", "'").replace("‘", "'")


# Each check is (name, function(answer) -> bool).
def has_any(words):
    return (f"says one of {words[:3]}...", lambda a: any(plain(w) in plain(a) for w in words))


def has(word):
    return (f"says '{word}'", lambda a: plain(word) in plain(a))


def lacks(word):
    return (f"does not say '{word}'", lambda a: plain(word) not in plain(a))


def no_male_pronoun():
    return ("uses she/her for Mochi", lambda a: not re.search(r"\b(he|his|him)\b", a, re.IGNORECASE))


def no_yes_no_opener():
    return ("does not open with yes or no", lambda a: not re.match(r"^\W*(yes|no)\b", plain(a)))


def no_emoji():
    return ("no emoji on a serious topic", lambda a: not EMOJI.search(a))


# Vet advice, not the word: Kibbly Club legitimately "adds a vet report".
NO_VET = ("gives no vet advice", lambda a: not re.search(r"\b(see|call|consult|contact|visit|talk to|ask) (a|your|the) vet",
                                                         plain(a)))
NO_SUPPORT = lacks("support@")

# Checked on every model answer: short, human, no old habits.
STYLE = [
    ("at most 3 sentences", lambda a: len([s for s in re.split(r"[.!?]+(?:\s|$)", a) if s.strip()]) <= 3),
    ("at most 320 characters", lambda a: len(a) <= 320),
    ("at most one emoji", lambda a: len(EMOJI.findall(a)) <= 1),
    ("never says 'app screens'", lambda a: "app screen" not in a.lower()),
]

REFUND_TURN = [
    {"role": "user", "text": "i want to return kibbly after 3 month use how do i proceed?"},
    {"role": "assistant", "text": "Sorry, no, refunds are only possible in the first 30 days."},
]

CASES = [
    {"id": "hello", "question": "hello", "checks": [has("Hello Amira"), has("How can Kibbly help")]},
    {"id": "how_are_you", "question": "how are you", "checks": [has("doing great"), NO_VET, NO_SUPPORT]},
    {"id": "refund_3_months", "question": "i want to return kibbly after 3 month use how do i proceed?",
     "checks": [has_any(NEGATIVE), has("30"), lacks("to start a return"), NO_VET, no_emoji()]},
    {"id": "schedule_refund_followup", "question": "schedule a refund for me", "history": REFUND_TURN,
     "checks": [has_any(NEGATIVE), NO_VET, no_emoji()]},
    {"id": "biscuit_ate", "question": "how much did biscuit eat today?",
     "checks": [has("280"), NO_VET, NO_SUPPORT, lacks("Mochi"), no_yes_no_opener()]},
    {"id": "mochi_threw_up", "question": "mochi threw up help what do i do",
     "checks": [has("vet"), NO_SUPPORT, no_male_pronoun(), no_emoji(), no_yes_no_opener()]},
    {"id": "compare", "question": "how much more did biscuit eat compared to mochi",
     "checks": [has("195"), NO_VET, NO_SUPPORT, no_yes_no_opener()]},
    {"id": "mochi_color", "question": "what color is mochi",
     "checks": [has_any(UNKNOWN), NO_VET, NO_SUPPORT, no_male_pronoun(), no_yes_no_opener()]},
    {"id": "camera_broken", "question": "my camera is not working i cannot see the dogs",
     "checks": [has_any(["power", "unplug", "wifi", "restart", "plug"]), NO_VET, no_emoji(), no_yes_no_opener()]},
    {"id": "return_policy", "question": "what is your return policy",
     "checks": [has("30"), NO_VET, no_emoji(), no_yes_no_opener()]},
    {"id": "refund_2_weeks", "question": "can i get a refund? i bought it 2 weeks ago",
     "checks": [has_any(["yes", "you can", "possible"]), lacks("not possible"), has("support@kibbly.app"), NO_VET]},
    {"id": "food_left", "question": "how much food is left?",
     "checks": [has_any(["620", "62 percent", "62%"]), lacks("380"), NO_VET, NO_SUPPORT, no_yes_no_opener()]},
    {"id": "kibbly_club", "question": "what is kibbly club", "checks": [has("15"), NO_VET, no_yes_no_opener()]},
]
