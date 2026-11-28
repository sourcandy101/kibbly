"""Kibbly help notes: the only product facts the assistant may use.

Owned by the server, not the model, so the assistant cannot invent a feature, a price or a
step. Keep every line true to the real product. For anything not here, the assistant says it
does not know and points to the app or support. Dog logs and the tank level come live from the
app; this is the fixed part.
"""

HELP = [
    "Kibbly recognizes each dog by its face with the camera and serves each dog its own portion.",
    "It stops a dog from eating another dog's meal, and calls each dog by name at mealtime in your recorded voice.",
    "Add a dog in the Dogs tab with Add a dog. Set its meals and grams in Meal times. Set who is called first in the Calling order tab.",
    "The Today screen shows each dog's meals, the food tank level and whether the feeder is online.",
    "Kibbly suggests a feeding plan from the dog's weight, age and activity; you confirm or edit it.",
    "Daily meal reports and this Ask Kibbly chat are in the app.",
    "Kibbly Club is an optional plan, about 15 DT a month, that adds saved video history and a vet report. The core features are free.",
    "Add on accessories cost about 39 to 99 DT.",
    "If the feeder is offline, check its WiFi and power. If food does not come out, check the tank level and clear the outlet.",
    "Kibbly does not give medical advice. For any health concern, see a vet.",
    "For anything not covered here, check the app screens or contact Kibbly support.",
]


def help_notes() -> list:
    return list(HELP)
