# Autonomous feeder demo (STM32)

The whole feeder with no button: the ultrasonic sensor sees an animal at the bowl, the camera takes a photo, the AI says who it is, and the motor serves the right dog. Built on 17 December 2026 from the three parts already tested on the board: motor (circuit 1), ultrasonic sensor (circuit 3) and camera link (circuit 5, [esp32_link test](../tests/esp32_link/README.md)).

A demo program: the final feeder program (schedule from the app, scale, sound, offline feeding) can start from it. Messages: [esp32_feeder_link README](../esp32_feeder_link/README.md).

```
HC-SR04: something closer than 25 cm for 0.3 s
  -> STM32 sends PHOTO,<meal dog> to the ESP32-CAM
  -> ESP32-CAM sends the photo to the AI server on the laptop
  -> STM32 gets DOG,<who>,<percent>,<action>
  -> serve: one auger turn (20 g), look again, repeat while the same dog stays, up to 60 g
     block: nothing (red LED), unknown dog: a small portion once, no dog: nothing
```

## The meals

The meals follow the owner's calling order, set at the top of `main.c`:

| Setting | Value | Meaning |
|---|---|---|
| `MEAL_ORDER` | `"biscuit", "mochi"` | Biscuit's meal first; when it is done, Mochi's |
| `MEAL_GRAMS` | 60 | Per meal: 3 turns of 20 g |
| `PRESENT_MM` | 250 | An animal closer than 25 cm starts a check. Tune it with the [ultrasonic test](../tests/ultrasonic_hc_sr04/README.md) |
| `CLEAR_MM` | 300 | Farther than 30 cm: the bowl is clear |

So during the demo:

| Who comes to the bowl | Biscuit's meal | Mochi's meal | Both have eaten |
|---|---|---|---|
| Biscuit | **served** in 20 g bursts while it stays | blocked | blocked (no seconds) |
| Mochi | blocked | **served** | blocked |
| A dog never recorded | a small portion, once per meal | same | same |
| A person, nothing | nothing | nothing | nothing |

The **blue button** starts a new day: every dog may eat again. It is the only button, and it is optional.

## What to do on each PC

### Zaineb's laptop (the AI)

1. Phone hotspot **Taz** on (2.4 GHz), laptop on Taz.
2. Double click `ai_v2\kibbly_demo.bat`, choose **1**. Keep the "Kibbly AI server" window open; it loads the AI and tells the camera the laptop address.
3. Nothing else. The camera finds the laptop by itself.

### The PC with STM32CubeIDE (only to load the program)

1. `git pull` in the kibbly folder (or copy [main.c](main.c) from GitHub).
2. STM32CubeIDE: File, New, STM32 Project, **Board Selector**, **NUCLEO-F439ZI**, name `feeder_demo`; answer **No** to "Initialize all peripherals with their default Mode?".
3. Replace everything in `Core/Src/main.c` with [main.c](main.c).
4. Plug in the Nucleo USB, then the motor's 12 V adapter, click **Run**.

The program stays in the Nucleo. After that the Nucleo can be unplugged from this PC and powered from Zaineb's laptop or any USB charger: it runs on its own.

## Watching it (optional)

On whichever PC the Nucleo USB is plugged into, a serial monitor on the **STLink Virtual COM Port** at **115200** shows every step:

```
Kibbly feeder demo: ultrasonic, camera, AI, motor. No button needed.
INFO,camera link OK
INFO,new day: meals in the order biscuit mochi, 60 g each
INFO,now serving the meal of biscuit
D,812
PRESENT
PHOTO
stm> PHOTO,biscuit
cam> OK
cam> DOG,biscuit,86,serve
AI,biscuit,86,serve
FEED,1,serve
P,40 ... STOP,3200
INFO,biscuit has 20 g of 60 g
...
INFO,meal of biscuit done
INFO,now serving the meal of mochi
```

Or open Youssef's 3D dispenser ([hardware/live_demo](../../hardware/live_demo/README.md)) instead of the serial monitor: it reads the same lines and turns the 3D auger with the real motor. Only one program can use the port at a time.

| LED | Meaning |
|---|---|
| LD2 blue blinking | Watching the bowl |
| LD1 green | The motor is turning |
| LD3 red | A block, or blinking: the camera or the AI did not answer |

## Demo script

1. Start the AI (laptop, choice 1), then power the Nucleo. Wait for `camera link OK` (up to 25 s, the camera joins WiFi first).
2. Hold **Mochi** in front of the camera and sensor: **red LED, no food** (it is Biscuit's meal).
3. Hold **Biscuit**: the motor turns, again and again while Biscuit stays, until 60 g.
4. Biscuit's meal is done: now hold **Mochi**: Mochi is served.
5. Hold **Biscuit** again: blocked, no seconds.
6. Blue button: a new day.

Camera and sensor must look at the same spot: hold the dog photo 10 to 15 cm from the camera, inside 25 cm of the sensor.

## If it fails

| Sign | Fix |
|---|---|
| Nothing happens when a photo is held | `D,` lines: is the distance below 250? If not, hold closer or raise `PRESENT_MM`. `D,-1`: sensor wiring (ultrasonic test) |
| `NOFEED,error`, red LED blinking | The camera or the AI did not answer: AI server running on the laptop (choice 1)? Camera on the hotspot (laptop menu choice 2)? |
| `NOFEED,nothing` with a dog photo | The camera sees no dog face: closer, brighter, whole face on the screen |
| Served dog is blocked | The meal order: is it that dog's meal? Blue button for a new day |
| Motor does not turn on `FEED` | 12 V adapter, then the stepper test checks |
| The camera restarts again and again | Weak 5 V: capacitor in place, or feed the rail from the 5 V supply of circuit 7 |
