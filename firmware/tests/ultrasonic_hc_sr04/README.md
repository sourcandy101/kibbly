# Ultrasonic sensor test (circuit 3)

STM32 test program for the HC-SR04: it measures the distance ten times a second, prints it on the USB serial port and lights the green LED when something is closer than 40 cm. Wiring and checks: [circuit 3](../../../hardware/circuits_by_part/03_ultrasonic_hc_sr04/README.md). Result: [test record](../../../hardware/03_component_tests/ultrasonic_hc_sr04.md).

Written and run on the board on 30 November 2026. Built with the GNU tools that come with STM32CubeIDE 2.2 and the STM32Cube F4 package 1.28.3; it uses only the HAL modules every CubeIDE project includes.

## Steps

1. **Wire circuit 3.** Only the laptop USB is needed: the sensor takes 5 V from the Nucleo 5V pin.
2. **STM32CubeIDE:** File, New, STM32 Project, tab **Board Selector**, choose **NUCLEO-F439ZI**, name it `ultrasonic_test`.
3. "Initialize all peripherals with their default Mode?": answer **No**.
4. Open `Core/Src/main.c` and **replace everything** in it with [main.c](main.c). No pin needs to be set in the .ioc: the file sets its own clock and pins.
5. Plug in the USB and click **Run** (the green play button).
6. To see the numbers, open a serial monitor (for example PuTTY, or the Serial Monitor extension in VS Code) on the port named **STMicroelectronics STLink Virtual COM Port**, at **115200** baud.

Do not regenerate code from the .ioc in this project afterwards: that would overwrite `main.c`.

## What you should see

| What you see | Meaning |
|---|---|
| Blue LED (LD2) blinking fast, lines such as `#120  distance 50.3 cm  echo 2918 us  clear` | **The program runs** |
| Green LED (LD1) on, `ANIMAL PRESENT` | Something is closer than 40 cm |
| Red LED (LD3) on, `no echo` | The echo never reaches PD15: check that Trig and Echo are not swapped, 5 V on VCC, and the divider (1 kohm from Echo, 2 kohm to GND) |
| Red LED on, `echo stays high` | PD15 never goes low: check that the D9 wire is in the bottom half of column 26, and that the 2 kohm goes to GND |
| The same short distance (about 4 cm) whatever is in front | The sensor hears its own sound instead of the echo: check 5 V (not 3.3 V) on VCC and that nothing touches the front |
| No LED at all | The program does not run: check the Run result in CubeIDE and the USB cable |

A few readings near 200 cm while nothing is close are far reflections (a wall behind, the ceiling): harmless, since only "closer than 40 cm" matters to the feeder.

| Setting in main.c | Value | Meaning |
|---|---|---|
| `PRESENCE_CM` | 40 | Below this, an animal is present |
| `PERIOD_MS` | 100 | Ten measurements a second; at least 60 ms apart so old echoes die out |
| TRIG, ECHO | PD14 (D10), PD15 (D9) | Wiring list section 8 |
| Serial | USART3 TX on PD8, 115200 baud | Wired to the ST-LINK virtual COM port on the board |
| Motor EN | PF15 held high | A motor still wired from circuit 1 stays off |
| Clock | 16 MHz, internal HSI | Same as the stepper test |

The last result is also kept in the variable `sonar` (count, status, echo in microseconds, distance in mm), so the debugger can read it live.
