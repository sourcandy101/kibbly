"""Purchase policy rules: decided in code so the assistant never has to reason about dates.

The assistant only words the result (language/chat.py). Keep these in line with the help notes in
language/knowledge.py. The window and the warranty are prototype placeholders.
"""

RETURN_WINDOW_DAYS = 30       # refunds and exchanges
WARRANTY_YEARS = 2

KINDS = {
    "refund": "a full refund",
    "exchange": "an exchange for another color or model",
}


def refund_allowed(days_owned: int) -> bool:
    """A refund or an exchange is possible only within the window after delivery."""
    return days_owned <= RETURN_WINDOW_DAYS


def under_warranty(days_owned: int) -> bool:
    return days_owned <= WARRANTY_YEARS * 365


def window_fact(days_owned: int, said_as: str, kind: str = "refund") -> str:
    """A plain sentence the model can repeat, with the decision already made."""
    what = KINDS[kind]
    owned = f"The owner has had Kibbly for {said_as}"
    if refund_allowed(days_owned):
        return f"{owned}, which is within the {RETURN_WINDOW_DAYS} day window: {what} IS possible if it is undamaged."
    fact = f"{owned}, which is past the {RETURN_WINDOW_DAYS} day window: {what} is NOT possible."
    if under_warranty(days_owned):
        return fact + f" Only a hardware fault can be repaired or replaced free under the {WARRANTY_YEARS} year warranty."
    return fact + f" The {WARRANTY_YEARS} year warranty has also ended."


def refund_fact(days_owned: int, said_as: str) -> str:
    return window_fact(days_owned, said_as, "refund")
