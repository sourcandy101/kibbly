# Button and LED test (circuit 10)

**Status: NOT TESTED on the board yet.** Written and built on 17 December 2026; the button and the LED are not wired yet.

STM32 test program for the feeder's push button (PF12) and status LED (PG14). Wiring: [circuit 10](../../../hardware/circuits_by_part/10_button_led/README.md).

## Steps

1. Wire circuit 10 with the USB unplugged: 330 ohm resistor and LED from D1 (PG14) to GND, button from D8 (PF12) to GND. No resistor or capacitor on the button: the STM32 internal pull up is used.
2. New STM32CubeIDE project for **NUCLEO-F439ZI**, answer **No**, replace `Core/Src/main.c` with [main.c](main.c), **Run**.
3. Serial monitor on the **STLink Virtual COM Port** at **115200**.

## What you should see

| You do | Expected |
|---|---|
| Nothing | The LED blinks once a second; `Button reads free (3.3 V): good` at start |
| One press | One line: `press 1` (never more: 50 ms debounce) |
| 2 presses within 2 s | `2 presses: PAIRING`, LED blinks fast for 5 s |
| 5 presses | `5 presses: RESET`, LED flashes 3 times |
| Hold 3 s | `HELD 3 s: SHUT DOWN`, LED off for 3 s |

The green LED LD1 on the Nucleo is on while the button is held. The variable `button` also counts the bounces the debounce ignored, readable with the debugger.

| Sign | Fix |
|---|---|
| `Button reads PRESSED at start` | PF12 is wired straight to GND: the button must sit between PF12 and GND |
| LED stays dark | LED the wrong way round (long leg toward the resistor) |
| One press prints several lines | Bounce longer than 50 ms: raise `DEBOUNCE_MS` |
