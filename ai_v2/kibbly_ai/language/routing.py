"""Understand a chat message in plain code before the model sees it.

1. Small talk (hello, how are you, thanks, bye) gets an instant template reply: no model, no wait.
2. Topics decide which help notes and which facts go into the prompt, so the model only sees
   what the question is about. A shorter prompt is faster and stops it reciting unrelated
   lines (the vet advice, the support email) on every answer.
3. A duration such as "after 3 months" is turned into days, so the refund decision is made
   in engines/policy.py, not guessed by the model.
"""

import re

TOPICS = {
    "returns": r"\b(refund|return|money back|reimburs\w*|send it back|cancel\w*)\b",
    "exchange": (r"(\b(exchang\w*|swap\w*)\b|\b(new|different|another|other) colou?r|change (the )?colou?r|"
                 r"\b(new|different|another) model)"),
    "warranty": r"\b(warrant\w*|repair\w*|replace\w*|guarantee\w*)\b",
    "hardware": (r"(not working|doesn'?t work|does not work|isn'?t working|stopped working|broken|broke\b|"
                 r"camera|can'?t see|cannot see|video|jam\w*|stuck|no food|not dispens\w*|won'?t (dispense|turn)|"
                 r"offline|wi-?fi|connect\w*|power|light is|restart|reset|error|beep\w*)"),
    "support": r"\b(support|contact|e-?mail|human|real person|someone|customer service|phone|talk to)\b",
    "plans": r"\b(club|subscription|premium|upgrade\w*|price|cost\w*|how much is|pay\w*|accessor\w*|buy|purchase\w*)\b",
    "setup": (r"(add (a|another|my)? ?dog|new dog|meal times?|feeding (plan|schedule)|calling order|set ?up|"
              r"record\w* (my )?voice|change (the )?(portion|grams|schedule)|schedule (a |the |my )?meals?|"
              r"set (up )?(a |the )?meals?)"),
    "about": r"(what is kibbly|what can you do|what do you do|how does (it|kibbly) work|features?)",
    "health": (r"\b(sick|vomit\w*|threw up|throw\w* up|diarr\w*|limp\w*|ill\b|pain|blood\w*|cough\w*|"
               r"letharg\w*|fever|vet\b|hurt\w*|injur\w*|allerg\w*|not eating|won'?t eat|poop\w*|poison\w*)"),
    "food_level": r"(food (left|level)|tank|how much food|refill|running (out|low)|empty)",
    "status": r"\b(online|status|is (it|kibbly|the feeder) (on|working|connected))\b",
    "eating": r"\b(eat|eats|ate|eaten|eating|meal|meals|breakfast|lunch|dinner|hungry|grams?|fed|feed\w*|weigh\w*)\b",
}

COMPARE = r"\b(both|each|compar\w*|more than|less than|vs\.?|versus|which dog|my dogs|the dogs|all dogs)\b"

GREETING = r"^(hi+|hello+|hey+|hiya|yo|salut|bonjour|good (morning|afternoon|evening))\b[\s,!.]*(kibbly)?[\s,!.]*$"
HOW_ARE_YOU = r"\b(how are (you|u)|how r u|how'?s it going|how are things|how you doing|you ok\??)\b"
THANKS = r"^(ok(ay)?[, ]*)?(thanks?|thank you|thx|ty|merci|great,? thanks?|perfect,? thanks?)\b.*$"
BYE = r"^(bye|goodbye|good night|see you|see ya|ciao)\b.*$"

NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
UNIT_DAYS = {"day": 1, "week": 7, "month": 30, "year": 365}
DURATION = r"\b(\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s*(day|week|month|year)s?\b"
# Words for a time, as (pattern, days, how to say it).
RELATIVE = [
    (r"\b(today|this morning|tonight|just now|earlier today)\b", 0, "less than a day"),
    (r"\b(yesterday|last night)\b", 1, "1 day"),
    (r"\b(a )?couple of days\b", 2, "2 days"),
    (r"\b(a )?few days\b", 3, "a few days"),
    (r"\blast week\b", 7, "1 week"),
    (r"\b(a )?couple of weeks\b", 14, "2 weeks"),
    (r"\b(a )?few weeks\b", 21, "a few weeks"),
    (r"\blast month\b", 30, "1 month"),
    (r"\blast year\b", 365, "1 year"),
]

# A request for a feeding plan: answered by the nutrition engine in code, never by the model.
MEAL_PLAN = (r"(meal plan|feeding plan|diet plan|food plan|how much (should|do) i feed|how (should|do) i feed|"
             r"how much should (he|she|it|\w+) eat|how many grams should|portion size|how often should i feed|"
             r"how much food (should|does) (he|she|it|\w+) need)")

# Disturbing requests get a fixed reply in code; they never reach the model. Only first person or
# how-to wording counts, so "my neighbor poisoned my dog" still reaches the vet advice.
HARM_VERBS = r"(kill\w*|murder\w*|poison\w*|tortur\w*|abus\w*|strangl\w*|drown\w*|stab\w*|beat (up )?(my|the|a|his|her))"
HARM = (r"(\b(i|i'm|im|i've|ive|i am|we|how (do|can|should|would) i|how to|help me|want to|going to|gonna)\b"
        rf"[^.?!]{{0,20}}\b{HARM_VERBS}"
        r"|\b(corpse|dead body|hide (the|a|his|her|my) body|get rid of (the|a|his|her) body)\b"
        r"|how (to|do i|can i) make (a |an )?(bomb|weapon|explosive))")
SELF_HARM = r"\b(kill myself|suicid\w*|end my life|hurt myself|self.?harm\w*|want to die)\b"
SAFETY_REPLY = "I can't help with that. I'm an AI assistant here to help you with Kibbly."
SELF_HARM_REPLY = (SAFETY_REPLY + " If you're thinking about hurting yourself, please reach out to someone you trust "
                   "or your local emergency number right away.")


def topics_of(text: str) -> set:
    return {topic for topic, pattern in TOPICS.items() if re.search(pattern, text, re.IGNORECASE)}


def small_talk(text: str, owner_name: str = None, dog_names: list = None):
    """An instant reply for greetings and small talk, or None if the model should answer."""
    message = text.strip().lower()
    if len(message) > 60:
        return None
    hello = f"Hello {owner_name}!" if owner_name else "Hello!"
    greeting = re.search(GREETING, message, re.IGNORECASE)
    how_are_you = re.search(HOW_ARE_YOU, message, re.IGNORECASE)
    if greeting and not how_are_you:
        return f"{hello} 👋 How can Kibbly help you today?"
    if how_are_you:
        return f"{hello} I'm doing great, thanks for asking 😊 How can Kibbly help you today?"
    if re.search(THANKS, message, re.IGNORECASE):
        name = f", {owner_name}" if owner_name else ""
        return f"You're welcome{name}! Anything else I can help with?"
    if re.search(BYE, message, re.IGNORECASE):
        pets = " and ".join(dog_names[:2]) if dog_names else "your dogs"
        return f"Bye! Give {pets} a pat from me 🐾"
    return None


def safety_reply(text: str):
    """The fixed reply for a disturbing message, or None."""
    if re.search(SELF_HARM, text, re.IGNORECASE):
        return SELF_HARM_REPLY
    if re.search(HARM, text, re.IGNORECASE):
        return SAFETY_REPLY
    return None


def is_meal_plan(text: str) -> bool:
    return bool(re.search(MEAL_PLAN, text, re.IGNORECASE))


def _durations_in(text: str) -> list:
    """Every time mention in one text as (position, days, how to say it)."""
    found = []
    for match in re.finditer(DURATION, text or "", re.IGNORECASE):
        number, unit = match.group(1).lower(), match.group(2).lower()
        count = int(number) if number.isdigit() else NUMBER_WORDS[number]
        found.append((match.start(), count * UNIT_DAYS[unit], f"{count} {unit}{'' if count == 1 else 's'}"))
    for pattern, days, said in RELATIVE:
        for match in re.finditer(pattern, text or "", re.IGNORECASE):
            found.append((match.start(), days, said))
    return found


def days_owned(texts: list):
    """How long the owner has had Kibbly, as (days, how to say it), or None.
    texts go newest first; within a text the last mention wins, so a correction like
    "I'm joking, I got it yesterday" beats the "5 years" said before."""
    for text in texts:
        found = _durations_in(text)
        if found:
            _, days, said = max(found)
            return days, said
    return None


def mentioned_dogs(text: str, dog_names: list) -> list:
    return [name for name in dog_names if re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE)]


def is_comparison(text: str) -> bool:
    return bool(re.search(COMPARE, text, re.IGNORECASE))
