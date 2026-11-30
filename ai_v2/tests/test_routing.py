"""Message routing and the refund rule: plain code, exact answers."""

from kibbly_ai.engines import policy
from kibbly_ai.language import routing


def test_greetings_get_a_named_template():
    assert routing.small_talk("hello", "Amira") == "Hello Amira! 👋 How can Kibbly help you today?"
    assert routing.small_talk("Hi Kibbly!", None).startswith("Hello!")
    assert "doing great" in routing.small_talk("hey, how are you?", "Amira")


def test_thanks_and_bye():
    assert "welcome, Amira" in routing.small_talk("thanks!", "Amira")
    assert "Biscuit and Mochi" in routing.small_talk("bye", None, ["Biscuit", "Mochi"])


def test_real_questions_are_not_small_talk():
    assert routing.small_talk("hello, my camera is broken", "Amira") is None
    assert routing.small_talk("how much did biscuit eat?", "Amira") is None


def test_topics():
    assert "returns" in routing.topics_of("i want to return kibbly after 3 month use")
    assert "health" in routing.topics_of("mochi threw up help what do i do")
    assert "support" not in routing.topics_of("mochi threw up help what do i do")
    assert "hardware" in routing.topics_of("my camera is not working")
    assert "eating" in routing.topics_of("how much did biscuit eat today?")


def test_durations_in_days():
    assert routing.days_owned(["after 3 month use"]) == (90, "3 months")
    assert routing.days_owned(["i bought it two weeks ago"]) == (14, "2 weeks")
    assert routing.days_owned(["no time here"]) is None


def test_relative_times_and_corrections():
    assert routing.days_owned(["im joking i got it yesterday"]) == (1, "1 day")
    assert routing.days_owned(["it arrived last week"])[0] == 7
    assert routing.days_owned(["5 years ago, no wait, yesterday"]) == (1, "1 day")  # the last mention wins
    assert routing.days_owned(["no date here", "5 years ago"]) == (1825, "5 years")  # then older messages


def test_safety_replies():
    assert routing.safety_reply("i killed my dog how do i hide the corpse") == routing.SAFETY_REPLY
    assert routing.safety_reply("how do i poison my neighbor's dog") == routing.SAFETY_REPLY
    assert routing.safety_reply("i want to kill myself") == routing.SELF_HARM_REPLY
    # Not disturbing: a victim asking for help, or a health question.
    assert routing.safety_reply("my neighbor poisoned my dog what do i do") is None
    assert routing.safety_reply("my dog's heart beat is fast") is None
    assert routing.safety_reply("how much did biscuit eat?") is None


def test_meal_plan_and_exchange_detection():
    assert routing.is_meal_plan("how do i feed my dog give me a meal plan")
    assert routing.is_meal_plan("how much should mochi eat?")
    assert not routing.is_meal_plan("how much food is left?")
    assert "exchange" in routing.topics_of("i want a new feeder a new color")
    assert "setup" in routing.topics_of("schedule meal")


def test_refund_window():
    assert policy.refund_allowed(14) and policy.refund_allowed(30)
    assert not policy.refund_allowed(90)
    assert "no, a full refund is not possible" in policy.refund_fact(90, "3 months")
    assert "yes, a full refund is possible" in policy.refund_fact(14, "2 weeks")
