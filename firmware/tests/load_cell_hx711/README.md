# Load cell test (circuit 2)

STM32 test program for the 5 kg load cell and the HX711: it takes the zero at start, then prints every reading (about ten a second) with the raw value, the change from the zero and the weight in grams. Wiring: [circuit 2](../../../hardware/circuits_by_part/02_load_cell_hx711/README.md). Result: [test record](../../../hardware/03_component_tests/load_cell_hx711.md).

Written in December 2026, run on the board until it worked, calibrated on 17 December 2026 (`COUNTS_PER_GRAM 368`).

## Steps

1. **Wire circuit 2.** HX711 VCC on the 3.3 V rail, GND on the GND rail, DAT on D4 (PF14), CLK on D3 (PE13). Load cell: red E+, black E−, white A−, green A+.
2. **STM32CubeIDE:** File, New, STM32 Project, tab **Board Selector**, choose **NUCLEO-F439ZI**, name it `load_cell_test`.
3. "Initialize all peripherals with their default Mode?": answer **No**.
4. Replace everything in `Core/Src/main.c` with [main.c](main.c).
5. **Empty the scale**, nothing touching the plate, then plug in the USB and click **Run**.
6. Serial monitor on the **STLink Virtual COM Port** at **115200**.

## What you should see

```
Kibbly load cell test: DAT PF14 (D4), CLK PE13 (D3)
Taking the zero: keep the scale EMPTY
Zero = 515450. Now put weight on the scale.
#1  raw 515465  change 15  weight 0.0 g
...
#40  raw 618600  change 103150  weight 280.2 g
```

| What you see | Meaning |
|---|---|
| About ten lines a second, empty scale near 0.0 g | **Works** |
| `HX711 not answering`, red LED | DAT never goes low: no power on the HX711 (VCC and GND), or DAT and CLK swapped |
| Lines far faster than ten a second, raw stuck at −1 | The HX711 has no power: DAT just follows CLK through the chip. Check VCC |
| `AT THE LIMIT` (raw −8388608 or 8388607) | The signal is out of range: one of the 4 load cell wires is wrong or open. Measure A+ and A− (both should be about half of E+, about 1.6 V) |
| Empty scale reads tens or hundreds of grams below 0 | The zero was taken with something on the plate or touching it. Empty it and restart |
| Small negative value when empty (under 2 g) | Normal warm up drift |

## Calibration

1. Restart with the scale empty (zero).
2. Put a known weight on it, let go, note the `change`.
3. `COUNTS_PER_GRAM` = change ÷ weight in grams. Set it in main.c and run again.

| Date | Weight | Change | Counts per gram |
|---|---|---|---|
| 17 December 2026 | 300 g object | 114 200 | 381 |
| 17 December 2026 | 280 g object | 103 150 | 368 (in main.c now) |

The two values differ by 3.5 %: one of the two objects is not exactly the weight assumed. **Still to check** on a kitchen scale.
