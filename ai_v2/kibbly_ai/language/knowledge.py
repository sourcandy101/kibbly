"""Kibbly help notes: the only product facts the assistant may use.

Owned by the server, not the model, so the assistant cannot invent a feature, a price, a policy
or a step. Keep every line true to the real product. Dog logs and the tank level come live from
the app; this is the fixed part. Support contact and the return policy live here so the assistant
can actually answer them instead of deflecting.
"""

SUPPORT_EMAIL = "support@kibbly.app"

HELP = [
    # What it is
    "Kibbly recognizes each dog by its face with the camera and serves each dog its own portion.",
    "It stops a dog from eating another dog's meal, and calls each dog by name at mealtime in your recorded voice.",
    "The app shows each dog's meals, the food tank level and whether the feeder is online, plus daily reports and this chat.",
    # How to set up (name the exact place, not just 'the app')
    "To add a dog, open the Dogs tab and tap Add a dog. To set meals and grams, open that dog and tap Meal times. To set who is called first, open the Calling order tab.",
    "Kibbly suggests a feeding plan from the dog's weight, age and activity; you confirm or edit it.",
    # Troubleshooting, with real steps
    "If the camera is not working and you cannot see the dogs: 1) check the feeder has power and its light is on; 2) check it is on a 2.4 GHz WiFi and shows Online on the Today screen; 3) unplug it for ten seconds and plug it back in; 4) if it still fails, email " + SUPPORT_EMAIL + " for a repair or replacement under warranty.",
    "If food does not come out: check the tank has food, check the outlet is not blocked, and restart the feeder. If it keeps jamming, email " + SUPPORT_EMAIL + ".",
    "If the feeder shows Offline: check its power and your WiFi router. It reconnects on its own once WiFi is back.",
    # Support, returns, warranty (so the bot answers, not deflects)
    "Kibbly support: email " + SUPPORT_EMAIL + ". Support can troubleshoot, start a return, or arrange a repair.",
    "Return policy: you can return Kibbly within 30 days of delivery for a full refund if it is undamaged. To start a return or refund, email " + SUPPORT_EMAIL + " with your order number.",
    "Warranty: Kibbly has a 2 year warranty. A unit with a hardware fault, including a broken camera, is repaired or replaced free within the warranty.",
    # Plans and limits
    "Kibbly Club is an optional plan, about 15 DT a month, that adds saved video history and a vet report. The core features are free. Add on accessories cost about 39 to 99 DT.",
    "Kibbly does not give medical advice. For any health concern, see a vet.",
]


def help_notes() -> list:
    return list(HELP)
