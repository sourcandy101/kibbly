# Ask Kibbly chat evaluation

The owner tested the chat on 29 November 2026 and found it robotic and long, adding the vet advice and the
support email to every answer, dumping the feeder status on "how are you", not saying no to a refund after
3 months, calling Mochi "he", forgetting the previous question, and slow. `cases.py` turns that conversation
into 13 cases with automatic checks; `evaluate_chat.py` runs them on the live model.

## What changed (v4 to v5 of the chat)

| Problem | Fix | Where |
|---|---|---|
| Hello and how are you went to the model | Instant templates with the owner's name | `language/routing.py` |
| Every note and fact in every prompt, so the model recited them | Topics pick only the notes and facts a question needs | `routing.py`, `knowledge.py`, `chat.build_context` |
| Refund after 3 months not refused | Duration parsed in code, refund decided by a rule | `engines/policy.py` |
| Wrong comparison (215 g instead of 195 g) | Difference computed in code, put first, meal lines left out | `chat.comparison_line` |
| "380 g left" read from "620 of 1000 g" | Unambiguous wording: "620 g of food left, 62 percent full" | app `chat_screen.jsx` |
| "he" for Mochi | Sex and pronouns sent with each dog | `chat.profile_line` |
| Robotic, too long, "Yes," on every answer | Short prompt with four style examples, yes or no only for yes or no questions | `chat.SYSTEM` |
| Emoji everywhere | Code keeps at most one, none on serious topics, never two answers in a row | `chat.EmojiGate` |
| No memory | Last messages sent; server keeps each conversation | `language/conversations.py` |

## Results (gemma3:4b, demo laptop, CPU only)

| Version | Cases passed | Checks passed | Notes |
|---|---|---|---|
| Owner's test (before) | most failed | | see the problem list above |
| First run of the fixes | 10/13 | 78/81 | wrong comparison, checks too strict |
| Final | **13/13** | **96/96** | average 22.6 s per model answer, small talk instant |

Model comparison with the same prompt and cases:

| Model | Cases | Average time | Main failures |
|---|---|---|---|
| **gemma3:4b** | **13/13** | 22.6 s | none |
| gemma3:1b | 3/13 | 15.1 s | invented Mochi's color ("chocolate brown coat"), wrong comparison (75 g), "Yes," on every answer |

Decision: keep gemma3:4b. The smaller model is faster but invents facts.

## Speed: where the time goes

Measured with Ollama's own timings on one question:

| Part | Tokens | Time |
|---|---|---|
| Reading the prompt | 593 | 18.0 s |
| Writing the answer | 18 | 5.0 s |

Reading dominates. An identical prompt is re-read in 0.7 s, but gemma3 only reuses Ollama's work when the
new prompt starts with the exact previous one. So the server keeps each conversation and appends the new
question (`conversations.py`). A realistic 6 turn chat (`conversation_speed.py`):

| | Total | Follow up questions |
|---|---|---|
| Without the kept conversation | 92 s | 22 to 27 s |
| With it | **69 s** | **13 to 18 s** |

On this laptop a model answer stays around 13 to 20 s. The large speed jump needs a faster model host
(the cloud model planned in `../../scope.md`, or a machine with a GPU).

## Run

```
.venv\Scripts\python.exe -m evaluation.chat.evaluate_chat [--model gemma3:1b]
.venv\Scripts\python.exe -m evaluation.chat.conversation_speed
```
Results: `results_chat_<model>.md` and `.jsonl`.
