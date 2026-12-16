# Scale: load cell mount under the dispenser outlet

![Scale parts, exploded](scale_parts_exploded.png)

The 5 kg bar load cell mounted like a diving board: one end screwed to the base on a spacer, the other end holds the plate on a second spacer, so the bar bends under the bowl's weight. Made in Blender by [make_scale.py](make_scale.py); every size is a number at the top of the script.

![The scale under the dispenser](feeder_scale_under_dispenser.png)

## Before printing: measure your load cell

The holes come from the usual 5 kg bar. Check yours with a ruler, and tell us if a number differs (the script rebuilds every part in a minute):

| Load cell | Value used |
|---|---|
| Length x width x height | 80 x 12.7 x 12.7 mm |
| Holes at each end: centres from the end | 5 and 20 mm (15 mm apart) |
| Hole thread | M5 (if M4, the holes become 4.5 mm) |

## Printed parts

| # | File | Print | Size (mm) | Position | Supports | Time |
|---|---|---|---|---|---|---|
| 5 | `scale_base.stl` | 1 | 150 x 60 x 8 | Flat, boss up | None | about 1 h |
| 6 | `scale_spacer.stl` | **2** | 25 x 20 x 6 | Flat | None | about 15 min each |
| 7 | `scale_plate.stl` | 1 | 190 x 190 x 11 | Flat, ring up | None | about 3 h |

PETG or PLA, 0.2 mm layers, 4 walls, 40 % infill (stiff parts give steadier readings).

## Dimensions

| Part | Dimension | mm |
|---|---|---|
| Base | Size, thickness | 150 x 60, 5 |
| Base | Two M5 holes under the fixed end, counterbored from below for the screw heads | 5.5, head pocket 10 x 3 |
| Base | Overload stop boss under the free end: diameter, height, M3 hole | 10, 3, 2.8 |
| Base | Four holes to screw it to the feeder floor: diameter, from each edge | 4.5, 8 |
| Spacer | Size, two M5 holes 15 apart | 25 x 20 x 6, 5.5 |
| Plate | Diameter, thickness | 190, 6 |
| Plate | Ring that keeps the bowl: inside, wall, height | 160, 3, 5 |
| Plate | Two M5 holes over the free end, counterbored from above | 5.5, head pocket 10 x 3 |
| Stack | Floor to bar bottom, bar top, plate top | 11, 23.7, 35.7 |

The plate's ring fits a bowl whose bottom is up to 158 mm across. Measure your bowl: the ring's inside should be the bowl bottom plus 2 mm.

## Screws (bought)

| Screw | Number | Where |
|---|---|---|
| M5 x 16 button head (ISO 7380, head 2.75 mm tall) | 4 | 2 from below: base, spacer, into the fixed end. 2 from above: plate, spacer, into the free end. The heads sink into the pockets, so the base sits flat and the bowl sits flat |
| M3 x 10 grub screw (no head) | 1 | Overload stop, from below into the boss |
| 4 wood or M4 screws | 4 | Base to the feeder floor |

## Assembly

1. Base screws: M5 x 16 from below through the base and a spacer into the **fixed end** of the cell (the end with the wires).
2. Plate screws: M5 x 16 from above through the plate and the second spacer into the **free end**. The arrow on the cell points down.
3. Overload stop: tap the boss (M3), turn in the grub screw from below until its tip is just under the bar. Put 5 kg on the plate (a 5 L bottle of water): turn the screw up until it almost touches the bar, so heavier pushes rest on the screw.
4. Nothing else touches the plate: no wire, no wall, and the dispenser chute stays 10 mm above the bowl rim.

## Placing it under the dispenser

| | mm above the floor |
|---|---|
| Plate top | 35.7 |
| Bowl rim (bowl 60 tall, as drawn) | 95.7 |
| Bottom of the dispenser chute and feet (10 mm gap) | 105.7 or more |
| Dispenser axis | 155.7 or more |

The bowl centre is under the middle of the outlet, 256 mm from the inside of the motor plate. The dispenser stands on a shelf of the feeder body at the height of its feet; the shelf must stop before the bowl. With a taller bowl, raise the shelf by the same amount.
