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
    """The decision, already made, written as an instruction. A small model follows an explicit
    "DECISION ... follow it" line even when the earlier conversation said the opposite (measured:
    a plain fact lost to an earlier "Sorry" in the chat history)."""
    what = KINDS[kind]
    owned = f"the owner got Kibbly {said_as} ago"
    if refund_allowed(days_owned):
        return (f"DECISION, follow it: yes, {what} is possible, because {owned}, within the "
                f"{RETURN_WINDOW_DAYS} day window (it must be undamaged).")
    fact = f"DECISION, follow it: no, {what} is not possible, because {owned}, past the {RETURN_WINDOW_DAYS} day window."
    if under_warranty(days_owned):
        return fact + f" Offer the {WARRANTY_YEARS} year warranty instead: a hardware fault is repaired or replaced free."
    return fact + f" The {WARRANTY_YEARS} year warranty has also ended."


def refund_fact(days_owned: int, said_as: str) -> str:
    return window_fact(days_owned, said_as, "refund")
