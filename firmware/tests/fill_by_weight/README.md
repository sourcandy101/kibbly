# Fill by weight test (motor and load cell together)

**Status: NOT TESTED on the board yet.** Written, built and loaded on the Nucleo on 17 December 2026, but no fill has been run.

STM32 program that turns the auger until the scale under the bowl reads 300 g, then stops. It joins the motor of [circuit 1](../../../hardware/circuits_by_part/01_stepper_motor_drv8825/README.md) and the load cell of [circuit 2](../../../hardware/circuits_by_part/02_load_cell_hx711/README.md). Planned record: [06_integration/fill_by_weight.md](../../../hardware/06_integration/fill_by_weight.md).

## Steps

1. Circuits 1 and 2 wired, 12 V adapter for the motor, hopper with food, **empty bowl on the scale under the outlet**.
2. New STM32CubeIDE project for **NUCLEO-F439ZI**, answer **No**, replace `Core/Src/main.c` with [main.c](main.c), **Run**.
3. Serial monitor on the **STLink Virtual COM Port** at **115200**.
4. Press the **blue button**: new zero, the motor turns, the weight goes up, the motor stops at 300 g, then the final weight after 2 s.

## What it does

| Step | What happens |
|---|---|
| Start | Takes the zero (the empty bowl counts as zero), then prints `weight ... g` about ten times a second |
| Blue button | New zero, motor on (green LED), forward at one turn in 4 s |
| While turning | Reads the scale between steps without stopping the motor |
| 2 readings in a row at 300 g or more | Motor off, `STOP: target reached`, number of steps and seconds |
| 2 s later | `FINAL weight ... g` (the food still falling adds a little) |
| 60 s without reaching 300 g | Motor off, red LED: hopper empty or auger jammed |
| HX711 silent for 0.5 s | Motor off, red LED |

| Setting in main.c | Value | Meaning |
|---|---|---|
| `TARGET_GRAMS` | 300 | Stop weight |
| `COUNTS_PER_GRAM` | 368 | From the load cell calibration of 17 December 2026 |
| `MAX_FILL_MS` | 60000 | Safety stop; 300 g may need about 15 turns (about 1 minute), so this may have to be raised |
| `HALF_PERIOD_US` | 625 | 800 steps per second, the speed that works with the auger |

## To check when it is tested

1. How long 300 g takes and how many turns.
2. How far past 300 g the final weight goes (food in the air when the motor stops). If it is too much, stop a few grams early.
3. Whether the motor vibration disturbs the scale readings while it turns.
