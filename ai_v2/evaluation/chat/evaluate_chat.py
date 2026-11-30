"""Run the chat cases against the live model and score every check.

  .venv\\Scripts\\python.exe -m evaluation.chat.evaluate_chat [--runs 1] [--model gemma3:1b]

Needs Ollama with the model (default: the configured gemma3:4b). Writes results_chat_<model>.md and
.jsonl next to this file. Small talk cases are answered by templates, so they are instant.
"""

import argparse
import dataclasses
import json
import pathlib
import sys
import time

from evaluation.chat.cases import CASES, OWNER, SAMPLE_DOGS, SAMPLE_FACTS, STYLE, STYLE_LONG
from kibbly_ai.config import load_settings
from kibbly_ai.language import chat
from kibbly_ai.language.providers import make_provider

HERE = pathlib.Path(__file__).resolve().parent


def run(runs: int, model: str = None, only: list = None):
    settings = load_settings()
    if model:
        settings = dataclasses.replace(settings, model=model)
    provider = make_provider(settings)
    rows = []
    for case in [c for c in CASES if not only or c["id"] in only]:
        for run_index in range(runs):
            start = time.perf_counter()
            result = chat.ask(provider, case["question"], SAMPLE_DOGS, SAMPLE_FACTS, case.get("history"), OWNER)
            seconds = time.perf_counter() - start
            answer = result["answer"]
            style = STYLE_LONG if case.get("long") else STYLE
            checks = list(case["checks"]) + (style if result["model"] != "template" else [])
            outcomes = {name: bool(check(answer)) for name, check in checks}
            rows.append({"id": case["id"], "run": run_index + 1, "question": case["question"], "answer": answer,
                         "source": result["model"], "seconds": round(seconds, 1),
                         "passed": sum(outcomes.values()), "total": len(outcomes),
                         "failed": [name for name, ok in outcomes.items() if not ok]})
            status = "PASS" if not rows[-1]["failed"] else "FAIL " + "; ".join(rows[-1]["failed"])
            print(f"{case['id']:<26} {seconds:5.1f}s  {status}\n    {answer}")
    return rows, provider.name


def write(rows, model):
    slug = model.split(":", 1)[-1].replace(":", "_").replace(".", "_")
    with (HERE / f"results_chat_{slug}.jsonl").open("w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    model_rows = [r for r in rows if r["source"] != "template"]
    passed_cases = sum(1 for r in rows if not r["failed"])
    checks_ok = sum(r["passed"] for r in rows)
    checks_all = sum(r["total"] for r in rows)
    average = sum(r["seconds"] for r in model_rows) / len(model_rows) if model_rows else 0
    lines = [
        "# Chat evaluation",
        "",
        f"Model: {model}. Cases from the owner's test conversation of 29 November 2026 (`cases.py`).",
        "",
        f"Cases fully passed: **{passed_cases}/{len(rows)}**. Checks passed: **{checks_ok}/{checks_all}**. "
        f"Average time of a model answer: **{average:.1f} s** (small talk is instant).",
        "",
        "| case | time | result | answer |",
        "|---|---|---|---|",
    ]
    for r in rows:
        result = "pass" if not r["failed"] else "fail: " + "; ".join(r["failed"])
        answer = r["answer"].replace("|", "/").replace("\n", " ")
        lines.append(f"| {r['id']} | {r['seconds']} s | {result} | {answer} |")
    (HERE / f"results_chat_{slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed_cases}/{len(rows)} cases passed, {checks_ok}/{checks_all} checks, "
          f"average model answer {average:.1f} s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # the Windows console cannot print emoji otherwise
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--model", help="Ollama model to test instead of the configured one, e.g. gemma3:1b")
    parser.add_argument("--cases", help="comma separated case ids to run only those (results are not saved)")
    args = parser.parse_args()
    only = [c.strip() for c in args.cases.split(",")] if args.cases else None
    rows, model = run(args.runs, args.model, only)
    if only:
        print(f"\n{sum(1 for r in rows if not r['failed'])}/{len(rows)} selected cases passed (not saved)")
    else:
        write(rows, model)
