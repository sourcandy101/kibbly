# Component test: ultrasonic sensor HC-SR04

Tested on 30 November 2026 by Moetaz El Ouaer. Circuit: [circuit 3](../circuits_by_part/03_ultrasonic_hc_sr04/README.md).

## 1. Component

| Item | Value |
|---|---|
| Part | HC-SR04 ultrasonic distance sensor |
| Supply voltage | 5 V from the Nucleo 5V pin, through the top + rail |
| Connected to | STM32 (NUCLEO-F439ZI) |

## 2. Wiring

| Component pin | Board pin | Note |
|---|---|---|
| VCC | Top + rail (5 V) | Must be 5 V, not the 3.3 V rail |
| Gnd | Top − rail (GND) | |
| Trig | Column 25, then D10 · PD14 | No resistor: 3.3 V is enough for the sensor |
| Echo | Column 26 top half, 1 kohm across the gap, column 26 bottom half, then D9 · PD15 | 2 kohm from column 26 bottom half to GND: the divider turns 5 V into 3.3 V |

Photo of the wiring: none yet.

## 3. Test code

[`firmware/tests/ultrasonic_hc_sr04/`](../../firmware/tests/ultrasonic_hc_sr04/README.md): ten measurements a second, printed on the ST-LINK virtual COM port at 115200 baud, green LED below 40 cm.

## 4. Test and result

Each line below comes from 20 s of readings (about 200 measurements).

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Program runs | Blue LED blinks, one line every 100 ms | 10 lines a second | yes |
| Nothing close, wall in front | Steady reading of the wall distance | 90 to 91 cm, within about 1 cm | yes, steady; the real distance to the wall is still to be checked with a tape measure |
| Hand at about 50 cm | About 50 cm, clear | 48 to 55 cm, clear | yes |
| Hand at 42 to 44 cm | Clear (above 40 cm) | 42 to 44 cm, clear | yes |
| Hand at 30 to 36 cm | Animal present | 30 to 36 cm, present | yes |
| Hand at 12 to 18 cm | Animal present | 12 to 18 cm, present | yes |
| Failed readings | Rare | 1 of 200 | yes |

With nothing close, a few readings jump to about 201 cm (a far reflection). They never fall below 40 cm, so they cause no false presence.

## 5. Problems and fixes

1. **No echo on every reading** at first: the echo never reached PD15. Fixed by rewiring.
2. **Echo stayed high** after the first rewiring: PD15 never went low. Fixed by rewiring.
3. **Fixed reading of 4.0 to 4.1 cm** that ignored both the wall and a hand: the sensor answered with the same short pulse every time, which is what an HC-SR04 does when it hears its own sound (often from 3.3 V on VCC, or something touching the front). Fixed by a further rewiring; the exact change was not recorded.
4. **Swapping the two resistors** (2 kohm on the Echo side, 1 kohm to GND) gave "no echo" on every reading: PD15 then sees only about 1.7 V, which the STM32 reads as low. Keep the 1 kohm on the Echo side.
5. The stepper motor from circuit 1 stayed wired during the test. The test program holds its EN pin high, so the driver stays off and does not disturb the sensor.
6. **In the feeder demo on 17 December 2026** (trigger below 25 cm): the sensor read about 22.5 cm with no dog, so something on the table was inside the trigger distance and the feeder took photos all the time. It also often missed the phone held for the camera (38 to 51 cm, the phone was beside its beam). Fix: nothing within 30 cm except the dog, the sensor next to the camera pointing the same way, a flat surface (the phone held square to the sensor). See [the chain test](../06_integration/feeder_demo_chain.md).

Still to do: check the 90 to 91 cm wall reading against a tape measure (**not tested**).
