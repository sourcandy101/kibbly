# Component test: load cell and HX711

Tested in December 2026 and calibrated on 17 December 2026 by Moetaz El Ouaer. Circuit: [circuit 2](../circuits_by_part/02_load_cell_hx711/README.md).

## 1. Component

| Item | Value |
|---|---|
| Part | 5 kg bar load cell, HX711 amplifier board |
| Supply voltage | 3.3 V rail for the HX711 (VCC and GND) |
| Connected to | STM32 (NUCLEO-F439ZI) |

## 2. Wiring

| Component pin | Board pin | Note |
|---|---|---|
| HX711 VCC | 3.3 V rail | Missing at first, see problem 1 |
| HX711 GND | GND rail | |
| HX711 DAT (DT) | D4 · PF14 | |
| HX711 CLK (SCK) | D3 · PE13 | |
| Load cell red, black | E+, E− | Power for the bar |
| Load cell green, white | A+, A− | Signal |

Photo of the wiring: none yet.

## 3. Test code

[`firmware/tests/load_cell_hx711/`](../../firmware/tests/load_cell_hx711/README.md): zero at start, then raw value, change and grams about ten times a second.

## 4. Test and result

| Test | Expected | Measured | Pass |
|---|---|---|---|
| Readings arrive | About 10 a second | 10 a second | yes |
| Empty scale, raw value | Somewhere in the middle of the range, steady | About 503 000 to 515 000, steady | yes |
| Noise, empty | Small | About ±50 counts (±0.2 g) | yes |
| Finger press on the free end | Large change, back to zero when released | +250 000 to +1 000 000, back to about 0 each time | yes |
| 300 g object, calibration 1 | Steady change | +114 200 (381 counts per gram) | yes |
| Same 300 g object read back with 381 | 300 g | 299.3 to 299.6 g, back to 0.0 g when removed | yes |
| 280 g object, calibration 2 | Steady change | +103 150 (368 counts per gram), back to 0.1 g when removed | yes |
| The two calibrations agree | Same value | 381 and 368: 3.5 % apart | **no: to check** |
| Drift over a few minutes, empty | Under 1 g | 0 to −0.3 g, up to about −1 g after a long run | yes |

`COUNTS_PER_GRAM 368` is in the test program now.

## 5. Problems and fixes

1. **Lines arriving about 425 times a second, raw always −1.** The HX711 had no power. Without VCC, DAT simply follows CLK through the chip (measured about 2.6 kohm between them), so every "reading" was fake. Fixed by wiring VCC and GND; the meter then read 3.3 V across them.
2. **Meter self test after the power fix** (passed): DAT 0 V with CLK on GND, E+ 3.2 V, DAT 3.316 V with CLK on 3.3 V, back to 0 V.
3. **Readings at the right speed but stuck at −8388608** (the bottom limit). Measured A+ 1.6 V (correct, half of E+) but **A− 3.2 V** (wrong, should also be about 1.6 V). The colours were checked and were correct. Suggested check: swap the green and white wires and see whether the 3.2 V follows the wire (load cell or wire fault) or stays on the pin (HX711 board fault). The result of that check was not recorded; when the test was run again on 17 December the readings were normal, so the fault was fixed in the wiring in between.
4. **Empty scale reading −673 g** in the live view. The zero had been taken with about 673 g on the plate or with something pressing it. Fix: empty the scale, nothing touching the plate, then restart to take a new zero.
5. **A timed calibration run failed:** the zero was taken with about 36 g extra on the plate (a hand, a cable or the container), and the 300 g object never appeared in the readings. Fix: calibrate step by step on spoken cues ("zero", "weight", "empty") instead of a fixed timing. That run gave calibration 2.
6. **Two calibrations 3.5 % apart** (381 with the 300 g object, 368 with the 280 g object). Either one object is not the weight assumed, or the load cell moved on its mount between the two (the empty reading moved from about 503 000 to about 515 000). **Not solved yet:** weigh both objects on a kitchen scale, then recalibrate with the better one.
7. **For the feeder program:** show 0 g for anything within about ±2 g of zero, and take a new zero slowly while the bowl is empty and steady, to hide the warm up drift. Not written yet.
