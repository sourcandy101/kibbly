# Integration test: presence feeding (sensor and motor)

Tested in December 2026 by Moetaz El Ouaer, after the motor and HC-SR04 tests of 30 November.

## 1. Parts

Motor and DRV8825 ([circuit 1](../circuits_by_part/01_stepper_motor_drv8825/README.md)) and HC-SR04 ([circuit 3](../circuits_by_part/03_ultrasonic_hc_sr04/README.md)).

## 2. Program

[`firmware/tests/presence_feed/`](../../firmware/tests/presence_feed/README.md): something closer than 40 cm for 3 readings, then a quarter turn open, 1 s hold, a quarter turn back, motor off.

## 3. Test and result

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Hand in front of the sensor | Motor opens | The motor turns | yes |
| Serial log | open, hold, closing, closed | open, hold 1 s, closing, closed | yes |
| Motor closes (turns back) | Turns back to the start | Reported "it turns and it does not close" | **no** |
| Hold time | 3 s first, then 1 s on request | 1 s | yes |

## 4. Problems and fixes

1. **The motor does not close.** The program does set DIR low to close (the log and the code agree). Suggested check: meter on the driver carrier D pin, 3.3 V while open and 0 V while closing. **Result not recorded: not solved.** The motor later turned both ways in the motor test, so the DIR wire may simply have been loose at the time.
2. While writing it, the timing used microseconds computed in a way that would go wrong when the cycle counter wraps around; fixed before running by measuring time from raw cycle counts.

This program was replaced by the autonomous demo ([feeder_demo_chain.md](feeder_demo_chain.md)), which uses the camera and the AI before turning the motor.
