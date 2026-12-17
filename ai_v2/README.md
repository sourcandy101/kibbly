# Kibbly AI v2

Owner: Zaineb Sassi (AI and Data Lead).

A rebuild of the Kibbly AI from scratch, on a stronger foundation. The first version in `ai/` stays as it is: it documents the prompt engineering experiments (v1 to v3) and is not developed further.

## Principles

1. Numbers, decisions and safety live in code. Models perceive (images) or write (text); they never decide how much food a dog gets.
2. Every feature has its own test cases and evaluation before it is called done.
3. Every model sits behind a swappable interface.
4. Never give a medical diagnosis, never invent data, recommend a vet when something is unusual.

## Steps

| Step | Topic | Status |
|---|---|---|
| 1 | Review the AI feature ideas and agree the scope (see `scope.md`) | done |
| 2 | Shared data model (see `../schemas/`) | done, waiting for team review |
| 3 | Architecture of the AI server (see `architecture.md`) | done |
| 4 | Dog recognition (see `evaluation/recognition/README.md`) | done on public data: 91.3% right dog, 0% wrong dog at simulated feeder quality; to confirm with real photos |
| 5 | Nutrition engine and feeding plan | done: `engines/nutrition.py` and `POST /plans` |
| 6 | Meal insights (reports, alerts) | done: `engines/stats.py`, `language/report.py`, `POST /reports/daily`, and Ask Kibbly chat (`language/chat.py`, `POST /chat` + `/chat/stream`). Model comparison eval still to run |
| 7 | Server API for the ESP32-CAM and the app | recognition, feeder config/meals/visits/alerts, plans, chat and reports all live; protocol in `../docs/esp32_server_protocol.md`. Remaining: `POST /dogs/{dog_id}/enroll`. See `STATUS.md` for where to pick up. |

This table is updated at the end of each step.

## Setup

**Any Windows PC, no Claude needed:** double click `kibbly_demo.bat` (setup, camera finder, recording, live test, server). Guide: `run_on_another_pc.md`.

Everything lives on the D: drive (C: is full). Model caches: `D:\ai_cache` (user variables `HF_HOME`, `YOLO_CONFIG_DIR`, `TORCH_HOME`, `PIP_CACHE_DIR`). Datasets: `D:\kibbly_data`, never in the repo.

```
cd D:\kibbly\ai_v2
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe -m uvicorn kibbly_ai.api.app:app --port 8000
```

Then open http://localhost:8000/docs to try the endpoints.
