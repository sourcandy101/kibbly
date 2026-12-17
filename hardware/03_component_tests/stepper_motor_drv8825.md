# Component test: stepper motor and DRV8825 driver

Tested on 30 November 2026 by Moetaz El Ouaer. Circuit: [circuit 1](../circuits_by_part/01_stepper_motor_drv8825/README.md).

## 1. Component

| Item | Value |
|---|---|
| Part | NEMA 17 stepper motor, DRV8825 driver on its carrier board (Keyes 4988 PCB) |
| Supply voltage | 12 V adapter for the motor (carrier Vin); 3.3 V on the carrier 5V pin for the switches |
| Connected to | STM32 (NUCLEO-F439ZI) |

## 2. Wiring

| Component pin | Board pin | Note |
|---|---|---|
| Carrier S (STEP) | Column 11, then D6 · PE9 | |
| Carrier D (DIR) | Column 10, then D7 · PF13 | |
| Carrier E (EN) | Column 9, then D2 · PF15 | Low turns the motor on |
| Carrier 5V | Column 8, 3.3 V rail | Never the 5 V rail |
| Carrier Vin, GND | DC jack + screw, top − rail | 12 V never touches the breadboard |
| Motor coils | Carrier 1A and 1B, 2A and 2B | One coil pair on each side |
| Micro step switches | 1 OFF, 2 OFF, 3 ON | 1/16 step, 3200 steps per turn |

Photo of the wiring: none yet.

## 3. Test code

[`firmware/tests/stepper_drv8825/`](../../firmware/tests/stepper_drv8825/README.md): one turn forward in 4 s, a 1 s pause, one turn back, a 2 s rest, again and again.

## 4. Test and result

The signal timings were read from the STM32 pin registers through the ST-LINK while the program ran.

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Turn forward plus pause (EN low, DIR high, STEP pulsing, blue LED on) | 4 s plus 1 s | 5.0 s | yes |
| Turn back (DIR low) | 4 s | 4.0 s | yes |
| Rest (EN high, green LED blinking) | 2 s | 2.0 s | yes |
| First motor | Turns forward, then back | Shook, ground, crept slowly the same way both times | no: motor faulty |
| Second motor | Turns forward, then back | Works | yes |
| Vref | 0.50 V (1 A) | 0.40 V (0.8 A) | to raise to 0.50 V; **not raised yet** |
| Exactly one turn (tape flag stops at the same place) | Same place every cycle | Not recorded yet | **not tested** |
| Heat after 5 minutes | Warm, not too hot to touch | Hot, and the motor started to lag | **no**, see problem 3 |
| With the auger fitted, 800 steps per second (17 December 2026) | Turns forward and back | Works | yes |
| With the auger, 400 steps per second, 3 turns (17 December 2026) | Turns | Buzzed, turned little or not at all | **no**, see problem 4 |

## 5. Problems and fixes

1. **The first motor shook, ground and crept the same way** whether DIR asked for forward or back, while the STM32 signals were confirmed correct. A stepper does this when one coil is open or the pairs are mixed. Swapping in a second motor fixed it, so the first motor most likely has a broken coil: label it faulty and keep it out of the feeder.
2. **Vref measured 0.40 V** instead of 0.50 V. 0.8 A is enough to turn the bare shaft, but the auger pushing kibble needs the full 1 A. Raise it to 0.50 V (never above 0.75 V), then do the heat check.
3. **Hot and lagging after 5 minutes** of the test running without stop. The test program keeps the motor on while it turns forward and back, so the coils carry current most of the time. Not solved yet: check the motor label rating against Vref, and keep the motor off (EN high) between feeds, as the feeder programs already do.
4. **Buzzing without turning in the feeder demo** at 400 steps per second (`HALF_PERIOD_US 1250`) with the auger fitted, while the STM32 sent every step (pins read through the ST-LINK: STEP pulsing, DIR switching, EN low). The motor test at 800 steps per second turned fine with the auger. The demo was set back to 800 steps per second and then turned three full turns each time. The cause at the slow speed was not proven: possibly resonance at that speed, or too little current with Vref at 0.40 V.
5. **A buzz can also mean** one coil wire loose (the motor shakes back and forth without moving forward, as the first faulty motor did) or a jammed auger. Checks in that order: turn the shaft by hand with the 12 V off, push the 4 motor wires into 1A, 1B, 2A, 2B, then Vref.
