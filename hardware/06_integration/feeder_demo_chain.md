# Integration test: autonomous feeder chain (sensor, camera, AI, motor)

Tested on 17 December 2026 by Moetaz El Ouaer (STM32 side) with Zaineb (AI server on the second laptop).

## 1. Parts

| Part | Circuit | Role |
|---|---|---|
| HC-SR04 | [3](../circuits_by_part/03_ultrasonic_hc_sr04/README.md) | Something closer than 25 cm for 0.3 s starts a visit |
| ESP32-CAM | [5](../circuits_by_part/05_esp32_cam_link/README.md) | `PHOTO,<meal dog>` in, `DOG,<who>,<percent>,<action>` out |
| AI server | `ai_v2` on the second laptop | Recognises the dog and decides the action |
| Motor and DRV8825 | [1](../circuits_by_part/01_stepper_motor_drv8825/README.md) | Turns the auger on `serve` |
| Power | [7](../circuits_by_part/07_power/README.md) | 12 V adapter, XL4015 at 5 V for the camera and the sensor |

The dogs were shown as photos on a phone held in front of the sensor and the camera.

## 2. Program

[`firmware/stm32_feeder_demo/main.c`](../../firmware/stm32_feeder_demo/main.c) (Zaineb), built with the CubeIDE GNU tools and loaded with STM32CubeProgrammer.

Changes made **only on the test laptop** for this test, not in the repository file:

| Setting | Repository value | Last tested value | Why |
|---|---|---|---|
| `MEAL_ORDER` | biscuit, mochi | mochi, biscuit | To show Mochi fed first |
| `BURST_STEPS` | 3200 (one turn) | 9600 (three turns) | A bigger portion that is easy to see |
| `MEAL_GRAMS`, `BURST_GRAMS` | 60, 20 | 10, 10 | One serve per meal: the whole portion at once, no bursts |
| `HALF_PERIOD_US` | 625 | 625 (1250 was tried, see problem 5) | The speed that works with the auger |

## 3. Test and result

Last runs, with the changes above:

| Step | Expected | Measured | Pass |
|---|---|---|---|
| Start | `camera link OK`, Mochi's meal | `camera link OK`, `now serving the meal of mochi` | yes |
| Mochi shown | `serve`, three turns | `DOG,mochi,81,serve`, 9600 steps | yes |
| Biscuit shown | `serve`, three turns | `DOG,biscuit,91,serve`, 9600 steps | yes |
| Biscuit or Mochi again | `block`, no food | `block: every dog has eaten`, several times | yes |
| A dog the AI does not know | Small portion once per meal | `DOG,unknown,40,unknown_portion`: quarter turn once, then `unknown dog already had its portion` | yes |
| Nothing in front of the camera | `nothing`, no food | `DOG,none,0,nothing` | yes |
| New day (board reset or blue button) | Mochi's meal again | `new day`, Mochi recognised and served | yes |

Earlier run with the repository values (Biscuit first, 20 g bursts): Mochi `block` at 79 % and 90 % during Biscuit's meal (correct), Biscuit `serve` at 78 % with one turn.

## 4. Problems and fixes

1. **`no answer from the camera` at every visit** after the Nucleo USB was moved between the laptops: the camera had lost its 5 V. Fixed by restoring the power (see [power test](../03_component_tests/power_xl4015.md)).
2. **The sensor read about 22.5 cm with no dog**: something sat in front of it, inside the 25 cm trigger, so the feeder took photos all the time (`nothing` every time) and never saw the bowl clear. Fix: nothing within 30 cm of the sensor except the dog.
3. **"Only works once for Biscuit"**: after the first burst the log said `the dog left`. The sensor mostly read 38 to 51 cm: the phone was in front of the camera but not of the sensor. Fix: sensor and camera side by side, pointing the same way, phone straight in front of both at about 15 cm. Use `http://<camera ip>/capture` to aim the camera.
4. **Many `DOG,none` answers** (31 of 38 visits in one run): the sensor saw the phone but the camera did not. Same fix as problem 3. **Still the weak point of the demo.**
5. **The motor buzzed and did not turn** (or turned only a little) while the board sent all its steps (`STOP` lines correct, pins confirmed). This happened at 400 steps per second (`HALF_PERIOD_US 1250`) with the auger. The motor test at 800 steps per second turned fine, with the auger too, and the chain then worked at 800 steps per second. Kept at 625. The cause at the slow speed was not proven (possibly resonance or too little current: Vref is still 0.40 V).
6. **Blue button pressed several times**: each press starts a new day, so the meal went back to 0 g each time. Press it once per demo.
7. **Biscuit served at 66 % and 71 %** while the architecture says 80 %. Decided by the AI server; question sent to Zaineb.

## 5. Not tested yet

1. The repository version of the demo with its own settings, end to end (only the first steps were run with it).
2. The 3D page of `hardware/live_demo` following the motor.
3. The whole chain powered from a USB charger, without a laptop.
