# ESP32-CAM link test (circuit 5, with the motor of circuit 1)

STM32 test program for the link between the Nucleo and the ESP32-CAM. Press the blue button: the STM32 asks the camera `PHOTO,biscuit`, the camera asks the AI server, and on `serve` the motor turns one turn. A test of the wiring and of the whole chain, not the feeder program (that one is Moetaz's, from `firmware/esp32_feeder_link/README.md`, section 4).

Written on 17 December 2026. Run on the board the same day: the camera answered `DOG,biscuit,86,serve` (0.6 s for photo, WiFi and AI) and the blue button check with Biscuit turned the motor. First time the whole chain worked: camera, AI server, STM32, motor.

## Before

1. Circuit 5 wired: [circuit 5](../../../hardware/circuits_by_part/05_esp32_cam_link/README.md), wires E1 to E9 in [the wiring list, section 5](../../../hardware/04_wiring_list.md#5-esp32-cam-camera-board). The DevKit of circuit 6 unplugged, or wired the [second way](../../../hardware/circuits_by_part/06_esp32_cam_flashing/README.md#second-way-the-esp32-cam-already-wired-to-the-feeder) (no VIN wire).
2. Circuit 1 (motor) wired as for [the stepper test](../stepper_drv8825/README.md), with its 12 V supply.
3. The camera runs [`firmware/esp32_feeder_link`](../../esp32_feeder_link/README.md), and the AI server runs on the laptop: `ai_v2\kibbly_demo.bat`, choice 1.

## Steps

1. **STM32CubeIDE:** File, New, STM32 Project, tab **Board Selector**, choose **NUCLEO-F439ZI**, name it `esp32_link_test`.
2. "Initialize all peripherals with their default Mode?": answer **No**.
3. Open `Core/Src/main.c` and **replace everything** in it with [main.c](main.c). No pin needs to be set in the .ioc.
4. Plug in the Nucleo USB, then the 12 V adapter of the motor.
5. Click **Run** (the green play button).
6. Open a serial monitor on the **STLink Virtual COM Port** at **115200** (CubeIDE: Window, Show View, Console, then the screen icon, Command Shell Console, Serial Port; or PuTTY, or the VS Code Serial Monitor).

Do not regenerate code from the .ioc afterwards: that would overwrite `main.c`.

## What you should see

```
Kibbly ESP32-CAM link test: PC6 to IO14, IO15 to PC7, 115200 baud
Checking the link (PING)...
stm> PING
cam> OK
INFO,link OK. Press the blue button for PHOTO,biscuit, or type a line for the camera.
```

Then show Biscuit to the camera and press the **blue button**:

```
PRESENT
stm> PHOTO,biscuit
PHOTO
cam> OK
cam> DOG,biscuit,78,serve
AI,biscuit,78,serve
FEED,1,serve
P,40
P,80
...
STOP,3200
```

| Shown to the camera | Camera answers | Board does |
|---|---|---|
| Biscuit (the meal's dog) | `DOG,biscuit,..,serve` | LD1 green on, **motor one turn** (about 20 g) |
| Mochi | `DOG,mochi,..,block` | LD3 red for 2 s, no motor |
| A dog never recorded | `DOG,unknown,..,unknown_portion` | Motor a quarter turn (small portion) |
| Nothing or a person | `DOG,none,0,nothing` | LD2 blue for 1 s, no motor |
| AI server off | `DOG,error,0,error` | LD2 blue for 1 s, no motor |

You can also type lines in the serial monitor: they go to the camera (`PHOTO,mochi`, `STATUS`, `PING`).

The same lines (`P`, `AI`, `FEED`, `STOP`) drive the 3D dispenser of [hardware/live_demo](../../../hardware/live_demo/README.md): close the serial monitor, open the page, click Connect board, then press the blue button.

| Setting in main.c | Value | Meaning |
|---|---|---|
| `MEAL_DOG` | `"biscuit"` | The dog whose meal the blue button checks |
| `STEPS_PER_TURN` | 3200 | One turn, about 20 g with the auger |
| `HALF_PERIOD_US` | 625 | One turn in 4 s, as in the stepper test |
| USART6 | PC6 TX, PC7 RX, 115200 | The ESP32-CAM link |
| USART3 | PD8 TX, PD9 RX, 115200 | The ST-LINK virtual COM port |

## If it fails

| Sign | Fix |
|---|---|
| `no answer from the camera`, LD3 on | PC6 to the 1 kohm to IO14, IO15 to PC7 (TX to RX), GND shared, camera on **5V**, microSD slot empty. The camera must run `esp32_feeder_link`, not `esp32_camera_test` |
| `cam> DOG,error,0,error` | The camera cannot reach the AI server: start it with `kibbly_demo.bat`, choice 1 (it also gives the camera the laptop address) |
| The camera restarts again and again | Weak 5 V on WiFi peaks: 470 uF capacitor in place (long leg on +), short 5V and GND wires, or the 5 V supply of circuit 7 |
| `serve` but the motor does not turn | 12 V adapter plugged in? Then the checks of the [stepper test](../stepper_drv8825/README.md) |
| Nothing at all in the serial monitor | Wrong port or speed: STLink Virtual COM Port, 115200 |
