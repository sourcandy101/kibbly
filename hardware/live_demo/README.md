# Live 3D demo: the dispenser follows the real motor

While the printed dispenser is not ready, this page shows it in 3D and moves it with the real NEMA 17. The STM32 sends its motor position in steps over the USB cable; the 3D auger turns to exactly that angle (3200 steps = 1 turn). The kibble in the tube moves 40 mm (one pitch) per turn, falls out of the outlet into the bowl, and stops the moment the motor stops.

![The page during a feed](live_demo_preview.png)

The page only watches the motor: it never decides when to feed. The motor, sensor and camera logic is written by Moetaz and Zaineb, and whatever their program does (turns, speed, reversing on a jam), the 3D follows.

## Status

| Part | State |
|---|---|
| 3D page, model and animation | Done on 17 December 2026; checked in Chrome (10 turns put about 200 g in the bowl) |
| Link to the team's motor program | To do once their motor part is on GitHub: a small add-on, `kibbly_live.c` and `kibbly_live.h`, sends the position lines below |

## What the page reads

Text lines on the ST-LINK serial port (USART3, 115200 baud), one per line. Only `P` is needed; the others are optional and fill the side panel.

| Line | Meaning | Needed |
|---|---|---|
| `P,6400` | Motor position in steps since power on (3200 per turn), sent about every 40 to 80 ms while turning | Yes |
| `FEED,10,<why>` | A feed starts: planned turns and the reason | Optional |
| `STOP,32000` | The motor stopped, final position | Optional |
| `D,283` | HC-SR04 distance in mm; `D,-1` when no echo | Optional |
| `MODE,1` or `MODE,0` | Online (camera recognition) or offline (sensor only) | Optional |
| `PRESENT`, `PHOTO` | Animal at the bowl, photo sent to the AI | Optional |
| `AI,dog_biscuit,87,serve` | AI answer: dog, percent, action | Optional |
| `NOFEED,<why>`, `INFO,<text>` | No food for this visit, any note | Optional |

Any other line the program prints appears in the log, so their own messages show too.

## How the motor position will be sent

Once the team's motor code is done, the add-on is chosen to fit it, with about one line changed in their code:

| How their code makes the steps | What is added |
|---|---|
| A loop that toggles the STEP pin, like the motor test | `live_step(forward)` next to the STEP toggle, and `live_init()` at start |
| A hardware timer making the STEP pulses | One line in that timer interrupt |
| A library | Read the library's own position counter |

The add-on sends `P,<steps>` from a timer interrupt about 25 times a second, so it never slows the motor. To make this one line: keep all the stepping in one function, and use USART3 (the ST-LINK port) for messages.

## Start the page

1. **Mac:** double click `start_demo.command`. **Windows:** double click `start_demo.bat`. Both serve this folder on `http://localhost:8080` and open it. (By hand: `python3 -m http.server 8080` in this folder, then open `http://localhost:8080` in Chrome.)
2. Plug the Nucleo USB cable into the laptop. Close the serial console of STM32CubeIDE if it is open: only one program can read the port.
3. Click **Connect board** and choose the **STLink Virtual COM Port** (STMicroelectronics). Chrome remembers it: next time it connects by itself.

The page needs no internet: three.js is in `vendor/three` (MIT license) and the model is in `model/`. It needs Chrome or Edge, the browsers with Web Serial.

## Buttons

| Button | What it does |
|---|---|
| Connect board | Opens the USB port of the Nucleo, 115200 baud |
| Feed now | Sends `FEED` to the board. It works only if the team's program answers that line |
| Simulate | The same animation without a board: a full online feed, then a full offline feed on the next click. Rehearsal, or a backup if a cable fails |
| Refill hopper, Empty bowl | Reset the kibble between two runs |
| Clear tube | Switches between the tube cut open and a clear closed tube |
| Whole feeder, Auger close up, Outlet and bowl, Hopper from above | Camera views. Drag to turn, scroll to zoom, right drag to move |

Address options: `?autosim` runs the simulation on load, `?view=outlet` (or `auger`, `top`) starts in that view, `?bench=10` runs 10 turns of a feed frame by frame without timers and draws the result (an animation check: about 200 g reach the bowl; `?bench=6` stops after 6 turns).

## For the professor: why it is the real motor

1. The page never decides when to turn: it only draws the angle the board reports. Hold the auger shaft, or unplug the 12 V, and the motor stops: the 3D auger stops too.
2. The angle is the step count: 3200 steps per turn at 1/16 microstep. The panel shows the step count live.
3. The 3D runs 150 ms behind the motor, to stay smooth between two position lines.
4. The grams are an estimate, 20 g per turn (the auger plan value), until the HX711 scale is wired.

## If it fails

| Sign | Fix |
|---|---|
| A box says "Open this page in Chrome or Edge" | Safari and Firefox have no Web Serial. The Simulate button still works there |
| "Could not open the port" | Another program reads the port: close the CubeIDE serial console or any other serial monitor |
| No STLink port in the list | USB cable for data, not only for charging; try another USB port |
| The motor turns but the 3D does not move | The `P,` lines are missing: check that the program with the add-on is the one flashed |
| The 3D turns the wrong way compared with the real shaft | The 3D pushes kibble to the outlet with the shaft turning clockwise seen from the front of the motor. Swap DIR in the program, or one coil connector |
| The page is blank | Started by double clicking `index.html`: start it with `start_demo` instead (the browser blocks the model when opened as a file) |

## Files

| File | What |
|---|---|
| `index.html`, `app.js` | The page and the animation |
| `model/feeder.glb`, `model/layout.json` | The 3D parts and where the axis, hopper, outlet and bowl are |
| `make_live_model.py` | Makes the model from `hardware/3d_models/scale/feeder_assembly.blend`: `Blender --background --python make_live_model.py` |
| `vendor/three/` | three.js 0.187.0 (MIT license), only the files the page uses |
| `start_demo.command`, `start_demo.bat` | Launchers for macOS and Windows |
| `live_demo_preview.png` | The picture above |
