"""Time a realistic chat, turn by turn, with and without the server kept conversation.

  .venv\\Scripts\\python.exe -m evaluation.chat.conversation_speed

With the conversation, each question is appended to the exact previous prompt, so Ollama only
reads the new part. Without it, every question is read in full. Needs Ollama with gemma3:4b.
"""

import sys
import time

from evaluation.chat.cases import OWNER, SAMPLE_DOGS, SAMPLE_FACTS
from kibbly_ai.config import load_settings
from kibbly_ai.language import chat
from kibbly_ai.language.providers import make_provider

TURNS = ["hello", "how much did biscuit eat today?", "and mochi?", "how much food is left?",
         "what is kibbly club", "thanks!"]


def run(keep_conversation: bool):
    provider, conversation, history, times = make_provider(load_settings()), [], [], []
    for question in TURNS:
        start = time.perf_counter()
        result = chat.ask(provider, question, SAMPLE_DOGS, SAMPLE_FACTS, history, OWNER,
                          conversation if keep_conversation else None)
        seconds = time.perf_counter() - start
        history += [{"role": "user", "text": question}, {"role": "assistant", "text": result["answer"]}]
        times.append(seconds)
        print(f"  {seconds:5.1f}s  {question!r:36} {result['answer']}")
    return times


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("Without server kept conversation (every question read in full):")
    without = run(False)
    print("With server kept conversation (only the new question read):")
    kept = run(True)
    print("\n| turn | without | with |\n|---|---|---|")
    for question, a, b in zip(TURNS, without, kept):
        print(f"| {question} | {a:.1f} s | {b:.1f} s |")
    print(f"| **total** | **{sum(without):.0f} s** | **{sum(kept):.0f} s** |")
