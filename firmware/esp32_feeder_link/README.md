# ESP32-CAM feeder link

The camera half of the feeder. When the STM32 sees an animal at the bowl it sends `PHOTO,<meal dog>`; this program takes a photo, asks the AI server (`POST /recognize`) and answers one line, for example `DOG,biscuit,81,serve`. The STM32 then turns the motor or not.

Audience: Moetaz (STM32 side), Hedi and Youssef (wiring), Zaineb (AI). Written on 17 December 2026, tested the same day over USB with the AI server (answers in 0.6 to 0.8 s).

```
HC-SR04 sees something ─► STM32 ── PHOTO,biscuit ──► ESP32-CAM ── photo ──► AI server (laptop)
                          STM32 ◄─ DOG,biscuit,81,serve ── ESP32-CAM ◄── who + what to do ──┘
                          STM32 turns the motor (serve) or not (block, nothing)
```

It replaces `firmware/esp32_camera_test` on the board and keeps everything that program did (`/status`, `/capture`), so all the `ai_v2/tools` keep working.

## 1. Flash it

Same steps as the camera test program (circuit 6, IO0 on GND, RST, Upload, remove IO0, RST):

1. Copy `include/secrets.example.h` to `include/secrets.h`: hotspot name and password (2.4 GHz). `AI_SERVER` is only a first guess, see step 3.
2. Open this folder in VS Code with PlatformIO and Upload, or `pio run -t upload --upload-port COM4`.
3. On the laptop, double click `ai_v2\kibbly_demo.bat` and choose **1** (start the AI server). It finds the camera and tells it the laptop address; the camera remembers it after a restart.

Serial monitor at boot (115200):

```
Kibbly feeder link starting
Camera ready (640 x 480 JPEG)
Joining WiFi "your_hotspot"....
WiFi connected, signal -48 dBm
Ready. Camera 172.20.10.7, AI server 172.20.10.6:8000. Test: http://172.20.10.7/check?meal=biscuit
```

The line `nvs_get_str len fail: server NOT_FOUND` on the very first boot is normal: no saved server address yet.

## 2. Test it without the STM32

| How | What to do | You see |
|---|---|---|
| Browser | Open `http://<camera ip>/check?meal=biscuit` (or menu choice **8**); refresh for a new check | `"stm32_gets": "DOG,biscuit,81,serve"` and the full AI answer |
| USB serial | Serial monitor on the DevKit port, type `PHOTO,biscuit` and Enter | `OK`, then `DOG,biscuit,81,serve`, then a `#` log line with the time |

Lines starting with `#` are logs for people, never sent to the STM32.

## 3. Messages on the link (for the STM32)

UART at **115200 baud, 8N1**, text lines ending with `\n` (a `\r` before it is ignored). The STM32 side is **USART6: PC6 TX, PC7 RX** (circuit 5).

### STM32 to ESP32-CAM

| Line | Meaning | ESP32-CAM answers |
|---|---|---|
| `PHOTO,biscuit` | Animal at the bowl during Biscuit's meal: take a photo and ask the AI | `OK` at once, then `DOG,...` within about 1 s (at most 11 s) |
| `PHOTO` | Same, but no meal is running | `OK`, then `DOG,...` (a known dog then gets `block`) |
| `PING` | Is the camera there? | `OK` |
| `STATUS` | Camera state | `INFO,ip 172.20.10.7,server 172.20.10.6:8000,signal -48 dBm,camera ok` |
| `OK`, `ERR` | The STM32 confirming a `DOG` line | nothing |

Anything else gets `ERR`.

### ESP32-CAM to STM32: the answer

`DOG,<who>,<percent>,<action>`

| who | percent | Meaning |
|---|---|---|
| a dog id (`biscuit`, `mochi`) | 49 to 100 | One of the home's dogs |
| `unknown` | 0 to 48 | A dog, but not one of the home's dogs |
| `none` | 0 | No dog: a person, a cat, or nothing |
| `error` | 0 | No answer: WiFi down, AI server off, or camera failed |

| action | What the STM32 does |
|---|---|
| `serve` | The meal's dog: dispense one burst, then check again (see section 4) |
| `block` | A home dog, but not this meal's dog (or no meal running): no food |
| `unknown_portion` | A dog the feeder does not know: one small portion, once per meal |
| `wait` | Unsure between two dogs: nothing now, `PHOTO` again in 2 s |
| `nothing` | No dog: nothing |
| `error` | Offline: follow the offline rule (feed in the owner's order without recognition, see `docs/handover_youssef.md`, failure table) |

The action is decided by the AI server (`ai_v2/kibbly_ai/engines/serving.py`), so the STM32 only follows it: it never compares percentages itself.

Examples:

```
STM32 -> PHOTO,biscuit       ESP32 -> OK        ESP32 -> DOG,biscuit,81,serve
STM32 -> PHOTO,biscuit       ESP32 -> OK        ESP32 -> DOG,mochi,89,block
STM32 -> PHOTO,biscuit       ESP32 -> OK        ESP32 -> DOG,unknown,30,unknown_portion
STM32 -> PHOTO,biscuit       ESP32 -> OK        ESP32 -> DOG,none,0,nothing
STM32 -> PHOTO,biscuit       ESP32 -> OK        ESP32 -> DOG,error,0,error
```

## 4. The feeding loop on the STM32 (for Moetaz)

Agreed on 17 December 2026: the ultrasonic sensor starts a check, and the feeder serves in **bursts while the same dog stays**, so a dog that pushes in is caught at the next check.

```
IDLE        HC-SR04 below PRESENT_MM for 300 ms   -> send PHOTO,<meal dog>, go to ASK
ASK         wait for the DOG line (give up after 12 s -> treat as error)
  serve            -> turn BURST_STEPS, served += BURST_GRAMS
                      served >= meal grams        -> meal done, IDLE
                      else wait RECHECK_MS; still present -> PHOTO again (ASK); gone -> IDLE (meal goes on later)
  block            -> no food; wait until the bowl is clear, IDLE
  unknown_portion  -> one burst if not given yet this meal, then wait until clear, IDLE
  wait             -> wait 2 s, PHOTO again (3 tries at most, then as nothing)
  nothing          -> wait 2 s, IDLE
  error            -> offline rule, IDLE
```

| Setting | Suggested start | Why |
|---|---|---|
| `PRESENT_MM` | 250 mm | Closer than this means an animal at the bowl; tune it with the HC-SR04 test |
| `BURST_STEPS` | 3200 (one turn) | About 20 g per turn with the auger (plan value until the scale is wired) |
| `BURST_GRAMS` | 20 | Same |
| `RECHECK_MS` | 1000 | A check takes about 1 s, so the dog is checked about every 2 s while eating |
| Demo meal | 60 g (3 bursts) | Short enough to show live |

Motor: reuse `firmware/tests/stepper_drv8825/main.c` (STEP PE9, DIR PF13, EN PF15, 3200 steps per turn). Ultrasonic: `firmware/tests/ultrasonic_hc_sr04/main.c`.

### Also print on USART3 for the 3D page

Youssef's live 3D dispenser (`hardware/live_demo`) reads the ST-LINK port (USART3, 115200). Printing these lines there makes the screen follow the real feeder:

| When | Print on USART3 |
|---|---|
| The motor turns (from a timer, about every 50 ms) | `P,<steps since power on>` |
| Presence seen | `PRESENT` and `D,<mm>` |
| `PHOTO` sent | `PHOTO` |
| `DOG` line received | `AI,<who>,<percent>,<action>` (the same values) |
| A burst starts | `FEED,1,<why>` (for example `FEED,1,serve biscuit`) |
| No food this visit | `NOFEED,<action>` |
| Motor stops | `STOP,<steps>` |

## 5. Wiring (circuit 5)

`hardware/circuits_by_part/05_esp32_cam_link`: STM32 PC6 (TX) through 1 kohm to IO14, IO15 to STM32 PC7 (RX), GND to GND, 5 V with the 470 uF capacitor. Keep the microSD slot empty (it shares IO14 and IO15). The DevKit can stay connected for flashing and logs (U0T and U0R are a different UART), but only as in the [second way of circuit 6](../../hardware/circuits_by_part/06_esp32_cam_flashing/README.md#second-way-the-esp32-cam-already-wired-to-the-feeder): **remove the DevKit VIN wire (F2)**, because the breadboard rail now powers the ESP32-CAM and two supplies must never meet; move the DevKit GND wire (F3) to the top GND rail, column 39; plug the Nucleo USB in before the DevKit USB.

## 6. HTTP on the camera

| Address | Answer |
|---|---|
| `/status` | JSON: IP, signal, frame size, memory, uptime, `program: feeder_link`, `ai_server` |
| `/capture` | A fresh 640 x 480 JPEG (`?flash=1` lights the LED) |
| `/check?meal=biscuit` | One full check: `stm32_gets` (the line), `ms`, `http`, and the AI answer |
| `/server?addr=IP:8000` | Sets the AI server address (saved). `kibbly_demo.bat` does it by itself |

## If it fails

| Sign | Cause and fix |
|---|---|
| `DOG,error,0,error` and log `http -1` | The camera cannot reach the AI server: server not started, or wrong address. Menu choice 1 sets it again |
| `DOG,error,0,error` and log `http -11` | The server answered too late: the first check after a server start loads the models. Menu choice 1 now warms them up first |
| `http 401` | `FEEDER_KEY` in secrets.h differs from the server's `KIBBLY_FEEDER_KEY` |
| `http 503` | No dogs recorded on the server: menu choice 4, then restart the server |
| The STM32 gets nothing | TX and RX crossed? (PC6 to IO14, IO15 to PC7), GND shared, both at 115200 |
