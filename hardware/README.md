# Kibbly hardware

Owners: Youssef Bousnina (Embedded and Hardware Lead) and Hedi Ennaifer (Hardware and Electrical Lead).

This folder holds everything technical about the feeder: parts, architecture, wiring and test results. The code for the STM32 and the ESP32 lives in [`firmware/`](../firmware/). The main [README](../README.md) explains the project in general.

## MUST DO NOW: real hardware inventory

**Owners: Youssef and Hedi. Done on 24 November 2026: every part on hand is checked and the docs match it, so wiring can start. Only the speaker is still to buy.**

The parts list in [step 1](01_hardware_list.md) and the architecture in [step 2](02_system_architecture.md) are based on recommended parts. Before any coding or wiring, they must match the parts we really have.

| # | Task | Who | Done |
|---|---|---|---|
| 1 | Gather every hardware part the team physically has, in one place | Youssef and Hedi | Done on 24 November 2026 |
| 2 | Write the exact list of components (see what to record below) | Youssef and Hedi | Done on 24 November 2026 |
| 3 | Compare the real list with [01_hardware_list.md](01_hardware_list.md): what matches, what differs, what is missing | Youssef with Claude | Done on 24 November 2026: HX711 pin order reversed, VL53L0X board has 4 pins, 100 uF bought instead of 100 nF, speaker missing |
| 4 | Decide the changes: keep, replace or buy each differing or missing part | Youssef and Hedi | Done on 24 November 2026: the button capacitor is dropped (the code filters the bounce); the speaker is still to buy |
| 5 | Update [01_hardware_list.md](01_hardware_list.md) to the real parts | Youssef with Claude | Done on 24 November 2026: all 8 parts of the hardware bill, the 12 V adapter, the microSD card and the multimeter recorded. Still to check: resistor values, button terminals, microSD module pin order |
| 6 | Update [02_system_architecture.md](02_system_architecture.md) and the wiring list to the real parts | Youssef with Claude | Done on 24 November 2026: HX711 power wires swapped (VCC in column 15, GND in column 18), 4 pin VL53L0X, no button capacitor; circuits 2, 8, 10 and 11 redrawn |
| 7 | Start coding the boards (step 3 component tests, then step 5) | Youssef and Hedi | Started on 28 November 2026: motor and HC-SR04 tested on 30 November, ESP32-CAM camera by 16 December |

What to record for each part:

| Item | Example |
|---|---|
| Name | Load cell amplifier |
| Exact model printed on the board or the chip | HX711, green board, pins VCC DT SCK GND |
| Quantity | 1 |
| Supply voltage written on it or on the seller page | 2.6 to 5.5 V |
| Photo of both sides | `hx711_front.jpg`, `hx711_back.jpg` |
| Seller link, if known | |
| Condition | New, used, untested |

## What the feeder does

1. At meal time the feeder plays the call of the first dog ("Biscuit!") from the SD card.
2. An ultrasonic sensor notices when an animal comes in front of the bowl.
3. The ESP32-CAM takes a photo and asks the AI server which dog it is.
4. If it is the right dog, the STM32 turns the dispenser in small bursts of about 5 g while the dog stays there.
5. A scale under the bowl measures how much was served and how much was eaten.
6. The feeder writes the meal into the database, and the app shows it to the owner.

The feeder keeps working without internet: it follows the schedule saved on the SD card and uploads its logs when WiFi comes back.

## Two boards, two jobs

| Board | Job |
|---|---|
| **NUCLEO-F439ZI (STM32)** | Real time control: clock and schedule, motor, scale, sensors, speaker, SD card, button and LED |
| **ESP32 camera board** (ESP32-CAM, see step 1) | Camera and WiFi: photos to the AI server, reading and writing the database, passing orders to the STM32 |

The two boards talk to each other over a serial cable (UART).

## The database is our link to the software

The hardware never talks to the app directly. Everything goes through the Firebase database, which Moetaz owns.

| Direction | Data | Firebase collection |
|---|---|---|
| Database to feeder | Meal times and grams per dog | `schedules` |
| Database to feeder | Dog names, calling order, voice clips | `dogs` |
| Feeder to database | Each meal: dog, time, grams served, grams eaten, recognized, confidence | `meals` |
| Feeder to database | Alerts: skipped meal, unknown dog, wrong dog, jam, low tank, offline, power cut | `alerts` |
| Feeder to database | WiFi status and last time seen | `homes` |

The exact field names are agreed with Moetaz and are listed in `docs/SPEC.md` section 6.

## Workflow

We build the hardware in 7 steps, in order. Each step has its own file or folder. When a step is done, we update its file, tick it below and push.

| Step | What | Where | Status |
|---|---|---|---|
| 1 | List of hardware | [01_hardware_list.md](01_hardware_list.md) | Done on 24 November 2026, except the speaker (still to buy) |
| 2 | System architecture | [02_system_architecture.md](02_system_architecture.md) | Updated to the real parts on 10 November 2026 (decisions to confirm) |
| 3 | Wiring and testing each component alone | [03_component_tests/](03_component_tests/) | Started: 6 of 10 parts tested (motor and driver on 30 November 2026: works with the second motor, Vref to raise to 0.50 V, hot after 5 minutes; HC-SR04 on 30 November: passed; ESP32-CAM camera by 16 December: works; HX711 and load cell on 17 December: works, calibrated at 368 counts per gram, a 3.5 % gap between two calibrations to check; ESP32-CAM link to the STM32 on 17 December: works; power with the XL4015: set to 5.0 V, works). Programs written but **not tested**: clock (I2C), button and LED. Next: sound, I2C, microSD, button and LED |
| 4 | Wiring list for every component, with circuit pictures part by part | [04_wiring_list.md](04_wiring_list.md), [circuits_by_part/](circuits_by_part/README.md) | Written and updated to the real parts; all 11 circuit pictures done, full circuit in circuits_by_part/11_full_circuit. Circuits 1, 7 and 11 redrawn on 28 November 2026 for the DRV8825 carrier board |
| 5 | Code for the ESP32 and the STM32 | [`firmware/`](../firmware/) | Started: test programs for the motor and the HC-SR04 in `firmware/tests/`, an ESP32-CAM camera test in `firmware/esp32_camera_test/`. The motor, sensor and camera logic is being written by Moetaz and Zaineb. A live 3D page that follows the real motor is ready in `hardware/live_demo/` (17 December 2026); it connects to their program once the motor part is done. The full feeder programs are not written yet |
| 6 | Wiring and testing 2 or more components together | [06_integration/](06_integration/README.md) | Started on 17 December 2026: the autonomous chain (HC-SR04, ESP32-CAM, AI, motor) works; presence feeding partly works; fill by weight written, **not tested** |
| 7 | Final system | `07_final_system.md` | Not started |

**3D printed dispenser.** The auger, the tube with the hopper and motor plate, and the scale under the bowl are modelled in [3d_models/](3d_models/). Printing started on 16 December 2026.

Repository rules: English only, no dashes of any kind in docs, comments or commit messages (use numbered lists or tables), snake_case file names.
