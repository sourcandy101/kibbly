"""Ask Kibbly: one friendly assistant for the owner's dogs and the Kibbly feeder.

How an answer is made, cheapest and safest first:
1. A disturbing message gets a fixed reply (language/routing.py). Never sent to the model.
2. Small talk (hello, how are you, thanks, bye) gets an instant template with the owner's name.
3. A meal plan request is calculated by engines/nutrition.py and written from a template
   (language/plan_reply.py). The model never touches the numbers.
4. Anything else: code picks only what the question is about (the dogs' list always, the dogs it
   names or all dogs for a comparison, the feeder state if asked, the help notes of its topics), makes
   refund and exchange decisions (engines/policy.py) and comparisons, then the model writes a warm
   answer: short for simple facts, clear steps for how-to, fixes, refunds and exchanges.

The model never invents: if the facts and notes do not answer, it says so or asks back. It never gives
medical advice. If it cannot be reached, a plain fallback is returned.
"""

import re

from kibbly_ai.engines.policy import RETURN_WINDOW_DAYS, refund_allowed, window_fact
from kibbly_ai.language.knowledge import EXCHANGE_STEPS, RETURN_STEPS, SUPPORT_EMAIL, notes_for
from kibbly_ai.language.plan_reply import plan_reply
from kibbly_ai.language.providers import LLMProvider, ProviderError
from kibbly_ai.language.routing import (days_owned, is_comparison, is_meal_plan, mentioned_dogs, safety_reply,
                                        small_talk, topics_of)

# Kept short on purpose: on the demo laptop the model re-reads the whole prompt for every question
# (about 30 tokens a second), so every line here costs time. Measured in evaluation/chat/README.md.
SYSTEM = (
    "You are Kibbly, the friendly assistant of the Kibbly dog feeder. Reply like a warm friend texting. "
    "Usually one or two short sentences; for how-to, fixing a problem, refunds or exchanges, give the steps "
    "clearly, up to four or five short sentences or a short numbered list.\n"
    "Use only the facts and notes given; never invent anything and use numbers exactly as given. If they "
    "don't answer it, say you don't know. If the question is unclear, ask one short question back. Never say "
    "you will check or do something: you only answer. Start with yes or no only for a yes or no question. "
    f"Mention a vet only for a health problem, and {SUPPORT_EMAIL} only for returns, exchanges, repairs or "
    "reaching a person. Never add facts nobody asked about. Use each dog's pronouns. "
    "If it's off topic, say what you can help with.\n"
    "Style examples (made up dogs, never use their facts):\n"
    "Owner: How much did Rex eat today?\nKibbly: Rex has had 150 g of his 300 g so far, dinner is still to come.\n"
    "Owner: Can I get a refund after 2 months?\nKibbly: Sorry, no, refunds are only possible in the first 30 days. "
    "A broken part is repaired free under the warranty.\n"
    "Owner: What color is Luna?\nKibbly: I don't know Luna's color, it isn't in her profile.\n"
    "Owner: Luna threw up.\nKibbly: Oh no, poor Luna. I can't give medical advice, so please call your vet."
)

FALLBACK = "I can't reach the assistant right now. Please try again in a moment."
HISTORY_TURNS = 4          # last messages sent as memory (each one is re-read on every question)
HISTORY_CHARS = 200        # each one cut to this length
CHAT_TEMPERATURE = 0.5     # warmer than reports, still grounded
SHORT_TOKENS = 110         # simple facts: one or two sentences, also keeps it fast
LONG_TOKENS = 220          # how-to, fixes, refunds, exchanges: room for the steps
LONG_TOPICS = {"setup", "hardware", "returns", "exchange", "warranty"}
DEVICE_PREFIXES = ("Food tank", "Feeder status")
PRONOUNS = {"female": "she/her", "male": "he/him"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿️]")
SERIOUS = {"returns", "exchange", "hardware", "health", "warranty", "support"}   # no emoji on these
# A question about the policy itself, not a request to use it.
POLICY_QUESTION = r"\bpolic(y|ies)\b|\b(what|how) (is|are|does|do) (your|the|kibbly'?s?) (return|refund|exchange)"


def emoji_allowed(topics: set, history: list) -> bool:
    """Emoji only on light topics, and never two answers in a row, so they stay occasional."""
    if topics & SERIOUS:
        return False
    last = next((h for h in reversed(history or []) if h.get("role") == "assistant"), None)
    return not (last and EMOJI.search(str(last.get("text", ""))))


class EmojiGate:
    """Keeps at most one emoji when allowed, removes all of them otherwise. Works piece by piece."""

    def __init__(self, allowed: bool):
        self.allowed, self.used = allowed, False

    def __call__(self, text: str) -> str:
        def keep(match):
            if self.allowed and not self.used:
                self.used = True
                return match.group(0)
            return ""
        return EMOJI.sub(keep, text)


def clean_spacing(text: str) -> str:
    return re.sub(r"\s+([.!?,])", r"\1", re.sub(r"[ \t]{2,}", " ", text)).strip()


def profile_line(dog: dict) -> str:
    name = dog.get("name", "The dog")
    kind = " ".join(str(part) for part in (dog.get("sex"), dog.get("breed")) if part)
    parts = [f"{name} is a {kind}" if kind else name]
    if dog.get("age_months") is not None:
        months = int(dog["age_months"])
        parts.append(f"{months // 12} years {months % 12} months old" if months >= 12 else f"{months} months old")
    if dog.get("weight_kg") is not None:
        parts.append(f"{dog['weight_kg']} kg")
    line = ", ".join(parts)
    pronoun = PRONOUNS.get(dog.get("sex"))
    return f"{line} (say {pronoun})." if pronoun else f"{line}."


def totals_line(dog: dict):
    if dog.get("eaten_today_g") is None:
        return None
    planned = dog.get("planned_today_g")
    of = f" of {planned} g planned" if planned is not None else ""
    return f"{dog['name']} has eaten {dog['eaten_today_g']} g today{of}."


def comparison_line(dogs: list):
    """Computed here so the model never subtracts. Only for exactly two dogs with totals."""
    known = [d for d in dogs if d.get("eaten_today_g") is not None]
    if len(known) != 2:
        return None
    first, second = known
    difference = first["eaten_today_g"] - second["eaten_today_g"]
    if difference == 0:
        return f"{first['name']} and {second['name']} have eaten the same amount today."
    more, less = (first, second) if difference > 0 else (second, first)
    return f"{more['name']} has eaten {abs(difference)} g more than {less['name']} today."


def _history_texts(history: list) -> list:
    return [h.get("text", "") for h in (history or [])[-HISTORY_TURNS:] if h.get("role") == "user"]


def roster_line(dogs: list):
    """Always sent, so the assistant knows who the dogs are ("who are my dogs", a name it does not know)."""
    described = [f"{d['name']} ({' '.join(str(p) for p in (d.get('sex'), d.get('breed')) if p) or 'dog'})"
                 for d in dogs if d.get("name")]
    if not described:
        return "The owner has no dogs set up in the app yet."
    joined = described[0] if len(described) == 1 else ", ".join(described[:-1]) + " and " + described[-1]
    return f"The owner's dogs in the app: {joined}. There are no other dogs."


def _window_line(topics: set, question: str, history: list):
    """Refund or exchange: decided in code from how long the owner has had Kibbly.
    Returns (line, decision) where decision is True, False or None (date unknown)."""
    kind = "exchange" if "exchange" in topics else "refund"
    owned = days_owned([question] + list(reversed(_history_texts(history))))
    if not owned:
        if re.search(POLICY_QUESTION, question, re.IGNORECASE):
            return None, None   # asking about the policy itself: the notes answer it, no need to ask when
        return (f"The owner did not say when Kibbly was delivered. Ask when, and say {kind}s are possible within "
                f"{RETURN_WINDOW_DAYS} days of delivery if it is undamaged."), None
    allowed = refund_allowed(owned[0])
    line = window_fact(owned[0], owned[1], kind)
    if allowed:  # the next step goes in the decision, so it is never skipped
        wanted = " and the color or model wanted" if kind == "exchange" else ""
        line += f" Tell the owner to email {SUPPORT_EMAIL} with the order number{wanted}."
    return line, allowed


def build_context(question: str, dogs: list = None, facts: list = None, history: list = None) -> str:
    """Only the facts and notes this question needs, as a short block for the prompt."""
    dogs, facts = dogs or [], facts or []
    names = [d.get("name", "") for d in dogs if d.get("name")]
    topics = topics_of(question)
    named = mentioned_dogs(question, names)
    compare = is_comparison(question) and len(dogs) > 1
    about_dogs = bool(named) or compare or bool(topics & {"eating", "health"})
    focus = dogs if (compare or (about_dogs and not named)) else [d for d in dogs if d.get("name") in named]
    focus_names = [d.get("name") for d in focus]

    lines = [roster_line(dogs)]
    computed = comparison_line(focus) if compare else None
    if computed:
        # First, and the per meal lines are left out, so the model has nothing to redo the math with.
        lines.append(f"{computed} (already calculated: use this number exactly)")
    for dog in focus:
        lines.append(profile_line(dog))
        total = totals_line(dog)
        if total:
            lines.append(total)
    for fact in facts:
        if fact.startswith(DEVICE_PREFIXES):
            if topics & {"food_level", "hardware", "status"}:
                lines.append(fact)
        elif about_dogs and not computed:
            line_dogs = mentioned_dogs(fact, names)
            if not line_dogs or set(line_dogs) & set(focus_names):
                lines.append(fact)
    allowed = None
    if topics & {"returns", "exchange"}:
        line, allowed = _window_line(topics, question, history)
        if line:
            lines.append(line)

    block = "Facts:\n" + "\n".join(f"- {line}" for line in lines)
    # Off topic or unclear (no topic, no dog): give the model the list of what it can help with.
    note_topics = topics if (topics or about_dogs) else {"scope"}
    notes = notes_for(note_topics)
    if allowed is False:  # no refund or exchange: do not offer the steps to start one, only the warranty
        notes = [note for note in notes if not note.startswith((RETURN_STEPS, EXCHANGE_STEPS))]
    if notes:
        block += "\nKibbly help notes:\n" + "\n".join(f"- {note}" for note in notes)
    return block


def history_messages(history: list) -> list:
    """The last few messages as chat turns for the model (role user or assistant)."""
    turns = []
    for item in (history or [])[-HISTORY_TURNS:]:
        role = "assistant" if item.get("role") == "assistant" else "user"
        text = str(item.get("text", "")).strip()[:HISTORY_CHARS]
        if text:
            turns.append({"role": role, "content": text})
    return turns


def tidy(answer: str) -> str:
    """Remove a 'Kibbly:' label the model may copy from the examples, and stray quotes."""
    answer = answer.strip()
    if answer.lower().startswith("kibbly:"):
        answer = answer[len("kibbly:"):].strip()
    return answer.strip('"').strip()


def _prompt(question: str, dogs, facts, history) -> tuple:
    context = build_context(question, dogs, facts, history)
    return context, f"{context}\n\nOwner: {question}"


def _options(question, history, conversation):
    """The earlier turns: the server kept conversation (exact, so Ollama reuses its work) if there is
    one, else the shown history the app sent. Longer answers are allowed only for step by step topics."""
    turns = list(conversation) if conversation is not None else history_messages(history)
    tokens = LONG_TOKENS if topics_of(question) & LONG_TOPICS else SHORT_TOKENS
    return {"history": turns, "temperature": CHAT_TEMPERATURE, "max_tokens": tokens}


def instant_reply(question: str, dogs: list = None, owner_name: str = None, kcal_per_kg: int = None):
    """Answers made in code, no model: safety first, then small talk, then meal plans. None otherwise."""
    dogs = dogs or []
    return (safety_reply(question)
            or small_talk(question, owner_name, [d.get("name") for d in dogs if d.get("name")])
            or (plan_reply(question, dogs, kcal_per_kg) if is_meal_plan(question) else None))


def _remember(conversation, user: str, raw: str):
    """Append this turn exactly as the model saw and wrote it (raw, before any cleaning)."""
    if conversation is not None and raw.strip():
        conversation.extend([{"role": "user", "content": user}, {"role": "assistant", "content": raw}])


def ask(provider: LLMProvider, question: str, dogs: list = None, facts: list = None,
        history: list = None, owner_name: str = None, conversation: list = None, kcal_per_kg: int = None) -> dict:
    """conversation: the server kept turns of this chat (language/conversations.py); this turn is
    appended to it on success. Answers made in code are not added, so the model's cached prompt stays
    valid."""
    quick = instant_reply(question, dogs, owner_name, kcal_per_kg)
    if quick:
        return {"answer": quick, "model": "template", "grounded_on": ""}
    context, user = _prompt(question, dogs, facts, history)
    gate = EmojiGate(emoji_allowed(topics_of(question), history))
    try:
        raw = "".join(provider.generate_stream(SYSTEM, user, **_options(question, history, conversation)))
        answer = clean_spacing(gate(tidy(raw)))
        if not answer:
            raise ValueError("empty answer")
        _remember(conversation, user, raw)
    except (ProviderError, ValueError):
        answer = FALLBACK
    return {"answer": answer, "model": provider.name, "grounded_on": context}


def stream(provider: LLMProvider, question: str, dogs: list = None, facts: list = None,
           history: list = None, owner_name: str = None, conversation: list = None, kcal_per_kg: int = None):
    """Yield the answer in pieces as it is written. Answers made in code come back at once. A 'Kibbly:'
    label at the start is held back and removed. Yields the fallback if the model fails before any text."""
    quick = instant_reply(question, dogs, owner_name, kcal_per_kg)
    if quick:
        yield quick
        return
    _, user = _prompt(question, dogs, facts, history)
    gate = EmojiGate(emoji_allowed(topics_of(question), history))
    head, started, raw = "", False, []
    try:
        for piece in provider.generate_stream(SYSTEM, user, **_options(question, history, conversation)):
            raw.append(piece)
            piece = gate(piece)
            if not piece:
                continue
            if started:
                yield piece
                continue
            head += piece
            if len(head) >= 8:  # enough to see whether it starts with the label
                started = True
                cleaned = tidy(head)
                if cleaned:
                    yield cleaned + (" " if head.endswith(" ") else "")
        if not started and tidy(head):
            started = True
            yield tidy(head)
    except ProviderError:
        if not started:
            yield FALLBACK
        return
    if not started:
        yield FALLBACK
        return
    _remember(conversation, user, "".join(raw))
