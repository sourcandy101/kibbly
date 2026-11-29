"""Kibbly help notes: the only product facts the assistant may use, grouped by topic.

Owned by the server, not the model, so the assistant cannot invent a feature, a price, a policy
or a step. Only the notes for the topics of a question are sent (language/routing.py): fewer
notes means a faster answer and no reciting of unrelated lines. Keep every line true to the
product. The support email and the return policy are placeholders for the prototype.
"""

from kibbly_ai.engines.policy import RETURN_WINDOW_DAYS, WARRANTY_YEARS

SUPPORT_EMAIL = "support@kibbly.app"
RETURN_STEPS = "To start a return"      # start of the notes left out when code decides no refund
EXCHANGE_STEPS = "To start an exchange"  # or no exchange

NOTES = {
    "about": [
        "Kibbly recognizes each dog by its face with the camera and serves each dog its own portion.",
        "It stops a dog from eating another dog's meal, and calls each dog by name at mealtime in the owner's recorded voice.",
        "The app shows each dog's meals, the food tank level and whether the feeder is online, plus daily reports and this chat.",
    ],
    "setup": [
        "To add a dog: Dogs tab, then Add a dog. To set meals and grams: open the dog, then Meal times. "
        "To choose who is called first: Calling order tab.",
        "Kibbly suggests a feeding plan from the dog's weight, age and activity; the owner confirms or edits it.",
    ],
    "hardware": [
        "Camera not working: check the feeder has power and its light is on; check it is on a 2.4 GHz WiFi and shows "
        "Online on the Today screen; unplug it for ten seconds and plug it back in.",
        "Food not coming out: check the tank has food, check the outlet is not blocked, then restart the feeder.",
        "Feeder Offline: check its power and the WiFi router. It reconnects on its own once WiFi is back.",
        f"If a fix does not work, it is covered by the warranty: email {SUPPORT_EMAIL}.",
    ],
    "returns": [
        f"Refunds are only possible within {RETURN_WINDOW_DAYS} days of delivery, if the feeder is undamaged. "
        f"After {RETURN_WINDOW_DAYS} days there is no refund.",
        f"To start a return within the window, email {SUPPORT_EMAIL} with the order number. "
        "The assistant cannot process refunds itself.",
    ],
    "exchange": [
        f"Exchanges for another color or model are possible within {RETURN_WINDOW_DAYS} days of delivery, if the "
        f"feeder is undamaged. After {RETURN_WINDOW_DAYS} days there is no exchange.",
        f"To start an exchange within the window, email {SUPPORT_EMAIL} with the order number and the color or "
        "model wanted. The assistant cannot process exchanges itself.",
    ],
    "scope": [
        "The assistant can help with: the dogs' meals, weight and eating, the food level, adding dogs and setting "
        "meal times, meal plans, fixing feeder problems, returns, exchanges, the warranty and Kibbly Club.",
    ],
    "warranty": [
        f"Kibbly has a {WARRANTY_YEARS} year warranty: a hardware fault, including a broken camera, is repaired or "
        "replaced free.",
    ],
    "support": [
        f"Kibbly support: {SUPPORT_EMAIL}. Support can troubleshoot, start a return, or arrange a repair.",
    ],
    "plans": [
        "Kibbly Club is optional, about 15 DT a month, and adds saved video history and a vet report. "
        "The core features are free. Accessories cost about 39 to 99 DT.",
    ],
    "health": [
        "Kibbly cannot give medical advice. For a health problem, the owner should call a vet.",
    ],
}

# Which note groups each question topic brings in.
TOPIC_NOTES = {
    "about": ["about"],
    "setup": ["setup"],
    "hardware": ["hardware", "warranty"],
    "returns": ["returns", "warranty"],
    "exchange": ["exchange", "warranty"],
    "scope": ["scope"],
    "warranty": ["warranty", "support"],
    "support": ["support"],
    "plans": ["plans"],
    "health": ["health"],
}


def notes_for(topics: set) -> list:
    """The help notes for the given topics, each once, in a stable order."""
    groups = []
    for topic in sorted(topics):
        for group in TOPIC_NOTES.get(topic, []):
            if group not in groups:
                groups.append(group)
    return [note for group in groups for note in NOTES[group]]


def help_notes() -> list:
    """Every note, for tests and documentation."""
    return [note for group in NOTES.values() for note in group]
