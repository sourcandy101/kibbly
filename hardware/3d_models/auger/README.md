# Auger

![Auger preview](auger_preview.png)

The screw that the NEMA 17 motor turns to push the kibble from the hopper to the outlet. Made in Blender by [make_auger.py](make_auger.py); every size is a number at the top of the script. The tube around it is in [../dispenser](../dispenser/README.md).

| Dimension | mm |
|---|---|
| Total length | 300 |
| Outer diameter (flight) | 50 |
| Core diameter | 16 |
| Pitch (one turn every) | 40 |
| Flight thickness | 3 |
| Turns | 6.5 |
| Motor hub: diameter, length | 22, 25 |
| Motor hole: D shape, diameter, across the flat, depth | 5.2, 4.7, 20 |
| M3 set screw hole: diameter, from the motor end | 2.8, 5 (so it presses on our 20 mm shaft) |
| Far end stub: diameter, length | 10, 15 |
| Joint between the halves: hex peg across flats, length; socket clearance | 10, 12; 0.3 |

About 30 g of kibble per turn, so a 5 g burst is about 1/6 turn.

| File | Use |
|---|---|
| `auger_part_a_motor.stl` | **Print this:** motor half, 150 mm plus the 12 mm hex peg |
| `auger_part_b_end.stl` | **Print this:** far half, 150 mm with the hex socket |
| `auger_full.stl` | The same auger in one piece, only for a printer at least 300 mm tall |
| `auger.blend` | Open in Blender |
