"""Purchase policy rules: decided in code so the assistant never has to reason about dates.

The assistant only words the result (language/chat.py). Keep these in line with the help
notes in language/knowledge.py.
"""

RETURN_WINDOW_DAYS = 30
WARRANTY_YEARS = 2


def refund_allowed(days_owned: int) -> bool:
    """A full refund is possible only within the return window after delivery."""
    return days_owned <= RETURN_WINDOW_DAYS


def refund_fact(days_owned: int, said_as: str) -> str:
    """A plain sentence the model can repeat, with the decision already made."""
    if refund_allowed(days_owned):
        return (f"The owner has had Kibbly for {said_as}, which is within the {RETURN_WINDOW_DAYS} day "
                "return window: a full refund IS possible if it is undamaged.")
    return (f"The owner has had Kibbly for {said_as}, which is past the {RETURN_WINDOW_DAYS} day return "
            f"window: a refund is NOT possible. Only a hardware fault can be repaired or replaced free "
            f"under the {WARRANTY_YEARS} year warranty.")
