# Component test: ESP32-CAM link to the STM32

Tested on 17 December 2026 by Moetaz El Ouaer, with Zaineb running the AI server on the second laptop. Circuit: [circuit 5](../circuits_by_part/05_esp32_cam_link/README.md).

## 1. Component

| Item | Value |
|---|---|
| Part | ESP32-CAM running [`firmware/esp32_feeder_link`](../../firmware/esp32_feeder_link/README.md) |
| Supply voltage | 5 V from the top + rail, which is fed by the XL4015 (circuit 7) from the 12 V adapter |
| Connected to | STM32 USART6, 115200 baud; AI server over the phone hotspot |

## 2. Wiring

| Component pin | Board pin | Note |
|---|---|---|
| IO14 (RX) | 1 kohm, then D16 · PC6 (USART6 TX) | |
| IO15 (TX) | D21 · PC7 (USART6 RX) | |
| 5V | Top + rail | Needs the 12 V adapter plugged in: the Nucleo 5V wire (R1) was removed when the XL4015 was installed |
| GND | Top − rail | |
| 470 uF | Across the top rails, column 38 | WiFi current peaks |
| microSD slot | Empty | A card would share IO14 and IO15 |

Photo of the wiring: none yet.

## 3. Test code

STM32: [`firmware/tests/esp32_link/`](../../firmware/tests/esp32_link/README.md) (PING at start, blue button sends `PHOTO,biscuit`, motor one turn on `serve`). Built with the CubeIDE GNU tools and loaded with STM32CubeProgrammer instead of the CubeIDE Run button; same program.

## 4. Test and result

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Camera 5V pin, first try | About 5 V | 0.1 V | no, see problem 1 |
| Camera 5V pin after the fix | About 5 V | 5 V | yes |
| Link at start | `cam> OK`, `link OK` | `cam> OK`, `link OK` | yes |
| `STATUS` | IP, server, signal | `INFO,ip 172.20.10.7,server 172.20.10.6:8000,signal -41 dBm,camera ok` (later −52 dBm) | yes |
| First run, 7 presses showing Biscuit | `serve`, motor one turn | 6 times `DOG,biscuit,66 to 80,serve` with one full turn each (STOP every 3200 steps); once `none` | yes |
| Second run, 15 presses | Right answer each time | Biscuit 7 times `serve` (67 to 90 %), Mochi 3 times `block` (66 to 81 %), nothing 6 times `nothing`; every press answered, every turn completed | yes |

## 5. Problems and fixes

1. **`no answer from the camera`, and every `PING` came back as `cam> PG`.** The camera 5V pin read 0.1 V: the camera had no power. Since the XL4015 was installed and the Nucleo 5V wire R1 removed, the top + rail gets 5 V only from the XL4015, which runs only when the 12 V adapter is plugged in. Fix: 12 V adapter in and 5 V reaching the camera (the rail was traced back from the XL4015 output). The `PG` was the STM32's own `PING` echoed back through the unpowered camera with letters lost; it stopped once the camera had power.
2. **Sometimes the camera's `OK` arrives as an empty line** (`cam>` with nothing after it), about 1 time in 15. The `DOG` answer that follows always arrived, so feeding is not affected. Not fixed; reported to Zaineb.
3. **A typed `STATUS` once went out as `SSTATUS`**: a letter left from an earlier try was still in the STM32 line buffer. Sending an empty line first clears it.
4. **Biscuit served at 66 %** while the system architecture says serve only at 80 % or more. The serve decision is made by the AI server (`ai_v2/kibbly_ai/engines/serving.py`). Question sent to Zaineb; not answered yet.
5. **Earlier camera attempt on 30 November 2026** (before this link test): no COM port appeared for the ESP32 DevKit (probably a charge only USB cable), `secrets.h` still had placeholder values, and the camera was not found on the hotspot `Mohamed Moetaz’s iPhone` (the name has a curly apostrophe, which may be the cause). The camera was later flashed and tested by the team (by 16 December).
