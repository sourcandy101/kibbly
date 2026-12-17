# Dispenser: tube, hopper, outlet and motor mount around the auger

![Dispenser cut open](dispenser_preview.png)

The kibble falls from the hopper into the tube near the motor; each turn of the [auger](../auger/README.md) pushes it along, and it drops out of the outlet under the far end into the bowl. The end cap holds the auger tip, so the auger is held at both ends. Made in Blender by [make_dispenser.py](make_dispenser.py) (run [../auger/make_auger.py](../auger/make_auger.py) first). 1 unit = 1 mm.

## Printed parts: 4 pieces, one at a time

![The four printed parts](dispenser_parts.png)

| # | File | Part | Size (mm) | Print position | Supports | Time (about) |
|---|---|---|---|---|---|---|
| 1 | `../auger/auger_part_a_motor.stl` | Auger, motor half | 50 x 50 x 162 | Standing on the motor hub | Tree, under the flights | 4 h |
| 2 | `../auger/auger_part_b_end.stl` | Auger, far half | 50 x 50 x 150 | Standing on the hex socket end | Tree, under the flights | 4 h |
| 3 | `tube_part_a_motor.stl` | Tube, motor half: motor plate, hopper, both feet | 130 x 165 x 158 | Standing on its two feet, hopper opening up, with a 8 mm brim | Tree, everywhere (under the tube and inside the bore) | 8 h |
| 4 | `tube_part_b_outlet.stl` | Tube, outlet half: outlet chute, end cap (no foot: the bowl is under it) | 84 x 92 x 147 | Standing on the end cap | Tree, under the chute | 5 h |

All four fit a 220 x 220 x 250 mm printer. PETG, 0.2 mm layers, 4 walls, 30 % infill.

## Whole model

| | mm |
|---|---|
| Length, motor plate to end cap (without the motor) | 305 |
| Length with the NEMA 17 | 345 |
| Height, bottom of the feet to top of the hopper | 165 |
| Width (hopper top) | 130 |

`dispenser.blend` shows it assembled with the motor (not printed). The auger halves and the cut open copies are hidden: click the eye in the Outliner.

## Tube dimensions

| Dimension | mm |
|---|---|
| Inside diameter (2 mm clearance around the 50 mm auger) | 54 |
| Outside diameter, wall | 60, 3 |
| Motor plate: size, thickness | 50.3 x 50.3, 5 |
| Motor plate holes: center for the boss, M3 holes, spacing | 22.6, 3.4, 31 x 31 |
| Gap between the plate and the auger hub | 3 |
| Hopper opening on top: width x length, from the motor end | 46 x 80, 25 to 105 |
| Hopper top: width x length, height above the axis | 130 x 140, 115 |
| Outlet opening underneath: width x length, from the motor end | 46 x 57, 228 to 285 |
| End cap: thickness, hole for the 10 mm stub | 10, 10.6 |
| Flanges at the joint: diameter, thickness, four M3 holes on a circle of | 84, 4, 72 |
| Feet: two, 20 long, both on half A (40 to 60 and 115 to 135 from the motor end), bottom under the axis, width | 50, 72 |

## Fit with our motor (17HS4401, DRV8825)

| Check | Value | Result |
|---|---|---|
| Shaft: 5 mm D, a little over 20 mm long (measured on our motor); auger hole 5.2 mm, flat 4.7 mm | 0.2 mm clearance | Slides in; the set screw locks it |
| Shaft length inside the auger hub | 12 mm of the 20 mm hole | Enough; the set screw at 5 mm presses on the shaft |
| Boss 22 mm, 2 mm tall; plate hole 22.6 mm, plate 5 mm | Fits | Centers the motor on the tube |
| Mounting holes 31 x 31 mm, M3 | Same as the motor | Four M3 x 8 screws |
| Torque needed: 1 kg of kibble pressing on the auger, friction 0.5, mean radius 16.5 mm | about 0.09 N m | |
| Torque available at Vref 0.40 V (0.8 A, as measured on 30 November) | about 0.13 N m | Too tight: raise Vref |
| Torque available at Vref 0.50 V (1.0 A) | about 0.16 N m | Works, small margin |
| Torque available at Vref 0.60 V (1.2 A) | about 0.20 N m | **Recommended**: twice the need |

Torque comes from the 17HS4401 datasheet (0.40 N m held at 1.7 A), scaled to the current and taken at 70 % for slow turning. The auger must turn slowly (15 to 60 turns a minute): a stepper loses torque as it speeds up. If a kibble gets pinched at the edge of the hopper opening, the motor skips steps without damage; the program then turns back half a turn and tries again (jam check in [step 2, section 10](../../02_system_architecture.md#10-dispensing-and-jam-check)). Keep the small heatsink on the DRV8825 above 1 A.

## Assembly

1. Glue the two auger halves (hex peg into the socket, a drop of superglue or epoxy).
2. Screw the NEMA 17 to the plate of tube half A: four M3 x 8 from inside the tube.
3. Tap the set screw hole of the auger (M3). Slide the auger into tube half A and onto the motor shaft; tighten the M3 set screw on the flat of the shaft.
4. Slide tube half B over the auger until its stub enters the end cap hole, then bolt the flanges: four M3 x 12 with nuts.
5. Turn the auger by hand: nothing must rub.

Hardware: 8 M3 screws (four x 8, four x 12), 4 M3 nuts, 1 M3 x 6 set screw.
