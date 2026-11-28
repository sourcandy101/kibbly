"""Ask Kibbly: a grounded assistant for the owner's dogs and the Kibbly feeder.

The model answers only from the facts it is given (the dogs' logs and the live device state,
sent by the app) and the fixed Kibbly help notes (language/knowledge.py). It never invents a
fact, a feature or a step: if something is not in the facts or notes, it says so and points to
the app or support. It never gives a medical diagnosis; on a health question it recommends a vet.
If the model cannot be reached, a plain fallback is returned, so the app always gets something.

`dog` may be a single dog (the chosen one, for focus) or None (the home assistant). Either way the
app sends every dog's log lines as `facts`, so questions about any dog, or comparisons, work.
"""

from kibbly_ai.language.knowledge import help_notes
from kibbly_ai.language.providers import LLMProvider, ProviderError

SYSTEM = (
    "You are Kibbly, the assistant inside a smart dog feeder app. "
    "Answer the owner's question using ONLY the facts and the Kibbly help notes given below. "
    "Give the real answer, not a deflection: for help, broken hardware, returns, refunds, the warranty "
    "or reaching a person, state the steps or policy from the notes and give the support email. "
    "When you reference support, write the email address itself, never the words 'app screens'. "
    "Only mention a dog's meals, weight or logs when the question is about a dog's eating, weight or "
    "health; for device, setup, return or support questions do not bring up any dog. "
    "If the answer is not in the facts or notes, say so plainly and give the support email. "
    "Never invent a dog, a number, a meal, a feature, a price, a policy or a step. "
    "Never diagnose an illness or give medical advice: on a health question, say briefly what the logs "
    "show and recommend a vet. "
    "Answer in two or three short, warm, plain sentences, with no preamble and no lists."
)

FALLBACK = "I can't reach the assistant right now. Please try again in a moment."


def build_facts(dog: dict = None, facts: list = None) -> str:
    """A short facts block: the focused dog's profile (if any) and the log lines the app sent."""
    lines = []
    if dog:
        name = dog.get("name", "the dog")
        parts = []
        if dog.get("breed"):
            parts.append(str(dog["breed"]))
        if dog.get("age_months") is not None:
            months = int(dog["age_months"])
            parts.append(f"{months // 12} years {months % 12} months old" if months >= 12 else f"{months} months old")
        if dog.get("weight_kg") is not None:
            parts.append(f"{dog['weight_kg']} kg")
        for key in ("sex", "activity", "body_condition"):
            if dog.get(key):
                parts.append(str(dog[key]))
        lines.append(f"{name}: " + ", ".join(parts) if parts else name)
        if dog.get("neutered") is not None:
            lines.append(f"{name} is {'neutered' if dog['neutered'] else 'not neutered'}.")
    for fact in (facts or []):
        lines.append(str(fact))
    if not lines:
        lines.append("No dog or meal facts were provided.")
    return "\n".join(lines)


def build_context(dog: dict = None, facts: list = None) -> str:
    """Everything the model may use: the live facts, then the fixed Kibbly help notes."""
    return build_facts(dog, facts) + "\n\nKibbly help notes:\n" + "\n".join(f"- {note}" for note in help_notes())


def _prompt(dog: dict, question: str, facts: list = None) -> str:
    return f"Facts:\n{build_context(dog, facts)}\n\nQuestion: {question}"


def ask(provider: LLMProvider, dog: dict, question: str, facts: list = None) -> dict:
    facts_block = build_context(dog, facts)
    user = _prompt(dog, question, facts)
    try:
        # Plain text, not JSON: the small local model is faster and more reliable without the format.
        answer = provider.generate(SYSTEM, user, json_output=False).strip()
        if not answer:
            raise ValueError("empty answer")
    except (ProviderError, ValueError):
        answer = FALLBACK
    return {"answer": answer, "model": provider.name, "grounded_on": facts_block}


def stream(provider: LLMProvider, dog: dict, question: str, facts: list = None):
    """Yield the answer in pieces as the model writes it. Yields the fallback if the model fails
    before any text, so the app always shows something."""
    user = _prompt(dog, question, facts)
    produced = False
    try:
        for piece in provider.generate_stream(SYSTEM, user):
            if piece:
                produced = True
                yield piece
    except ProviderError:
        if not produced:
            yield FALLBACK
        return
    if not produced:
        yield FALLBACK
