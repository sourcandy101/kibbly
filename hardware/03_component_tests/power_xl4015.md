# Component test: power with the XL4015

Installed and checked in December 2026 by Moetaz El Ouaer. Circuit: [circuit 7](../circuits_by_part/07_power/README.md).

## 1. Component

| Item | Value |
|---|---|
| Part | XL4015 step down converter, 12 V adapter with DC jack |
| Supply voltage | 12 V in, set to 5.0 V out |
| Connected to | Motor driver Vin (12 V), top + rail (5 V for the HC-SR04 and the ESP32-CAM) |

## 2. Wiring

| From | To | Note |
|---|---|---|
| 12 V adapter, DC jack | Motor driver Vin and XL4015 IN | 12 V never touches the breadboard |
| XL4015 OUT, set to 5.0 V | Top + rail | |
| Nucleo 3V3 | Bottom + rail | |
| Nucleo 5V to top + rail (wire R1) | **Removed** | The XL4015 now feeds the top rail; two 5 V sources must not be joined |
| All GND | Shared | |

Power on: Nucleo USB first, then the adapter. Power off: the reverse.

## 3. Test code

None: checked with the multimeter.

## 4. Test and result

| Test | Expected | Measured | Pass |
|---|---|---|---|
| XL4015 output, adjusted with its screw | 5.0 V | 5.0 V | yes |
| Whole circuit after installing | Everything runs | "Everything is fine" | yes |
| ESP32-CAM 5V pin during the link test | About 5 V | 0.1 V at first, then 5 V | yes after the fix, see problem 1 |
| Load test: 5 V rail while the motor turns and the camera uses WiFi | Stays above 4.75 V | Not measured | **not tested** |

## 5. Problems and fixes

1. **The camera had no power** (0.1 V) during the first link test. With R1 removed, the top + rail is fed only by the XL4015, and the XL4015 only by the 12 V adapter. With USB alone, nothing on the top rail is powered. Fix: always plug in the adapter. Then check the chain in order when a 5 V part is dead: XL4015 IN (12 V), XL4015 OUT (5 V), top + rail near the XL4015, top + rail near the part (a long breadboard rail can be split in the middle), the part's own pin.
2. **Before the XL4015**, the USB and the 12 V jack were both connected and the 5 V rail came from the Nucleo 5V pin (wire R1). Circuit 7 plans the XL4015 so the 5 V parts (ESP32-CAM WiFi peaks, HC-SR04, later the speaker) do not draw through the Nucleo; R1 was removed when it was installed.
