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


def test_refund_window():
    assert policy.refund_allowed(14) and policy.refund_allowed(30)
    assert not policy.refund_allowed(90)
    assert "NOT possible" in policy.refund_fact(90, "3 months")
