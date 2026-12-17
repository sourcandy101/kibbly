# Clock test (circuit 8)

**Status: NOT TESTED on the board yet.** Written and built in December 2026 (6948 bytes, no errors); the DS3231 was not wired when it was written.

STM32 test program for the DS3231 real time clock on the I2C bus. Wiring: [circuit 8](../../../hardware/circuits_by_part/08_i2c_clock_tank/README.md).

## Steps

1. Wire circuit 8: DS3231 SCL to D15 (PB8), SDA to D14 (PB9), VCC on the 3.3 V rail, GND on the GND rail, CR2032 coin cell in its holder.
2. New STM32CubeIDE project for **NUCLEO-F439ZI**, answer **No**, replace `Core/Src/main.c` with [main.c](main.c), **Run**. Build it just before running: the time it sets is the build time.
3. Serial monitor on the **STLink Virtual COM Port** at **115200**.

## What it does

1. Scans the I2C bus and lists every address that answers: DS3231 at 0x68, its EEPROM at 0x57, the VL53L0X tank sensor at 0x29 if wired.
2. If the clock lost its time (oscillator stop flag set: new board or empty coin cell), sets it to the build time. `FORCE_SET_TIME 1` sets it at every start.
3. Prints `20YY-MM-DD HH:MM:SS  clock temperature X.XX C` every second. The blue LED toggles every second; the red LED means the clock does not answer.

The bus is driven by plain GPIO (open drain, about 50 kHz), so nothing is set in the .ioc.

## To check when it is tested

1. Address 0x68 found.
2. The seconds count up by one every second.
3. Coin cell: unplug the USB, wait a few minutes, plug in again: the time must have kept running.
