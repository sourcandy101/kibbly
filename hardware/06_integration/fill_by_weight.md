# Integration test: fill by weight (motor and load cell)

**Status: NOT TESTED yet.** The program was written, built and loaded on the Nucleo on 17 December 2026; no fill has been run.

## 1. Parts

Motor and DRV8825 ([circuit 1](../circuits_by_part/01_stepper_motor_drv8825/README.md)) and load cell with HX711 ([circuit 2](../circuits_by_part/02_load_cell_hx711/README.md)), bowl on the scale under the auger outlet.

## 2. Program

[`firmware/tests/fill_by_weight/`](../../firmware/tests/fill_by_weight/README.md): blue button, new zero, the motor turns until the scale reads 300 g on 2 readings in a row, then stops; safety stop after 60 s.

## 3. Test and result

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Stops at 300 g | `STOP: target reached` | Not tested | |
| Final weight after 2 s | A little above 300 g | Not tested | |
| Time and turns for 300 g | About 1 minute, about 15 turns (estimate) | Not tested | |
| Readings while the motor turns | Steady enough to stop at the right time | Not tested | |
| Safety stop | Motor off after 60 s with an empty hopper | Not tested | |

## 4. Problems and fixes

None yet.
