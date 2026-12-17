# Presence feeding test (motor and ultrasonic sensor together)

**Status: partly tested.** The opening works; the closing was reported not working and the cause was never confirmed. See the [record](../../../hardware/06_integration/presence_feed.md).

STM32 program: when the HC-SR04 sees something closer than 40 cm for 3 readings in a row, the motor turns a quarter turn forward (open), waits 1 s, turns back (close) and switches off. It opens again only after 5 clear readings in a row. Circuits [1](../../../hardware/circuits_by_part/01_stepper_motor_drv8825/README.md) and [3](../../../hardware/circuits_by_part/03_ultrasonic_hc_sr04/README.md).

This was a first test of the idea "sensor then motor". The team's autonomous demo, [firmware/stm32_feeder_demo](../../stm32_feeder_demo/), replaced it with the camera and the AI in the chain.

## Steps

1. Circuits 1 and 3 wired, 12 V adapter for the motor.
2. New STM32CubeIDE project for **NUCLEO-F439ZI**, answer **No**, replace `Core/Src/main.c` with [main.c](main.c), **Run**.
3. Serial monitor on the **STLink Virtual COM Port** at **115200**.

| Setting in main.c | Value | Meaning |
|---|---|---|
| `OPEN_STEPS` | 800 | A quarter turn (3200 is one turn) |
| `OPEN_FORWARD` | 1 | Set to 0 if it opens the wrong way |
| `OPEN_HOLD_MS` | 1000 | Open time (first 3000, changed to 1 s on request) |
| `PRESENCE_CM` | 40 | Closer than this: something is there |
| `TRIGGER_READINGS`, `CLEAR_READINGS` | 3, 5 | Readings in a row to open, and to arm again |
| `HALF_PERIOD_US` | 625 | One turn in 4 s |

## If it opens but does not close

The program sets DIR high to open and low to close; the serial log showed "open, hold, closing, closed". With a meter on the driver carrier D pin: about 3.3 V while open, 0 V while closing. If D stays at 3.3 V, the DIR wire (D7, PF13) is loose; if it changes but the motor still turns one way only, a motor coil is wired wrong.
