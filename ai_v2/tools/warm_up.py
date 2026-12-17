"""Wait for the AI server, then send it one photo so the models are loaded before the feeder asks.

The first recognition loads the models (about 20 s). The ESP32-CAM gives up after 10 s, so
kibbly_demo.bat runs this right after starting the server.
"""

import json
import pathlib
import sys
import time
import urllib.request

SERVER = "http://127.0.0.1:8000"
PHOTO = pathlib.Path(__file__).resolve().parents[1] / "evaluation" / "real_camera" / "2026-11-16_run2" / "check_0001_1.jpg"


def main():
    print("Waiting for the AI server...", flush=True)
    for _ in range(90):
        try:
            with urllib.request.urlopen(SERVER + "/health", timeout=2) as response:
                if json.loads(response.read()).get("status") == "ok":
                    break
        except Exception:
            time.sleep(1)
    else:
        print("The AI server did not start: look at its window for the error.")
        sys.exit(1)

    print("Loading the recognition models (about 20 s)...", flush=True)
    request = urllib.request.Request(SERVER + "/recognize", data=PHOTO.read_bytes(), method="POST",
                                     headers={"Content-Type": "image/jpeg", "X-Kibbly-Key": "demo_feeder_key"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            response.read()
    except urllib.error.HTTPError as error:
        if error.code == 503:
            print("No dogs recorded yet: record some with choice 4, then restart the server.")
            sys.exit(1)
        if error.code != 401:  # a changed feeder key still loads the models
            raise
    print("AI ready.")


if __name__ == "__main__":
    main()
