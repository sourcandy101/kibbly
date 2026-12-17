# Run the Kibbly AI on any Windows PC

For anyone in the team who runs the camera test or the demo without Claude. Everything happens in one menu: double click `ai_v2\kibbly_demo.bat`.

## Once, before the presentation day (good internet needed)

1. Install **Python 3.11** from https://www.python.org/downloads/release/python-3119/ and tick **Add python.exe to PATH** on the first screen.
2. Get the repo: `git clone https://github.com/sourcandy101/kibbly` (or Code, Download ZIP on GitHub, then unzip).
3. Double click `ai_v2\kibbly_demo.bat`. The first time, it installs everything: about 2 GB, 10 to 30 minutes. Do it on a good WiFi, never on the phone hotspot (the hotspot timed out on the model download).
4. When the menu shows, choose **6**: it should list Biscuit and Mochi (the demo dogs come from `ai_v2\demo_gallery`).

After this, the PC needs no internet: models and dogs are stored in `ai_v2\local\`.

## Every time

| Step | What |
|---|---|
| 1 | Turn on the phone hotspot (2.4 GHz). Power the ESP32-CAM: it joins the hotspot by itself |
| 2 | Connect the PC to the same hotspot |
| 3 | Double click `ai_v2\kibbly_demo.bat` |
| 4 | **2** Find the camera: it searches the hotspot and remembers the address |
| 5 | **3** Camera check: 3 photos, and what the AI sees in each |
| 6 | **5** Live test: it says which dog to show and waits for Enter before each group |
| 7 | **1** Start the AI server: loads the models, tells the camera where the server is, and opens the dashboard on http://localhost:8000/docs (keep the server window open) |

## The menu

| Choice | What it does |
|---|---|
| 1 | Starts the AI server in its own window and opens the dashboard in the browser |
| 2 | Finds the ESP32-CAM on the WiFi and saves its address |
| 3 | Camera check: 3 photos, size, speed, and what the AI found |
| 4 | Records a dog from the camera: 15 photos in 10 seconds (a new id adds a dog, the same id replaces it) |
| 5 | Live test: SERVE for the meal's dog, BLOCK for the other dog, "unknown dog" for any other |
| 6 | Lists the recorded dogs |
| 7 | Installs again or downloads missing models (if setup was cut) |
| 8 | Feeder check in the browser: the line the STM32 would get, for example `DOG,biscuit,81,serve` (camera with the `esp32_feeder_link` program) |

## Tips from the tests

1. Show the dog photos at **full brightness**, phone **tilted so no light reflects**, **10 to 15 cm** from the camera, and keep still during a check.
2. Use the **same pictures** that were recorded: the AI recognizes those dogs, not the breed.
3. Campus WiFi blocks the PC from reaching the camera: always use a phone hotspot.
4. After recording a dog (4), restart the server (close its window, choose 1) so the dashboard knows it.
5. The camera's hotspot name and password are inside the camera program (`firmware/esp32_feeder_link/include/secrets.h`, never on GitHub). A different hotspot means flashing the camera again (see `firmware/esp32_feeder_link/README.md`).

## If something fails

| Sign | Fix |
|---|---|
| "Python 3.11 is missing" | Install it (step 1), tick Add to PATH, double click again |
| "Install failed" or "Model download failed" | Internet: move to a good WiFi and choose 7 |
| "No camera found" | Camera powered and its LED was not stuck? PC on the same hotspot? Not campus WiFi? Then 2 again |
| The live test says unknown for a recorded dog | Closer, brighter, no reflection; or record that dog again with 4 |
| Dashboard does not open | The server window shows the error; it needs about 20 s the first time |

## For Zaineb: keep the demo dogs in step

`ai_v2\demo_gallery` holds the recorded dogs as numbers (12 fingerprints per dog, no photos). After recording dogs again on the main laptop, copy `D:\kibbly_data\galleries\demo\*` into `ai_v2\demo_gallery\` and push, so every PC gets the same dogs.
