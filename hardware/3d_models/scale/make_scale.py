"""Build the Kibbly scale (load cell mount) in Blender and place it under the dispenser outlet.

Run in this folder: Blender --background --python make_scale.py   (after ../dispenser/make_dispenser.py)
Printed parts: scale_base.stl, scale_spacer.stl (print 2), scale_plate.stl. Also scale.blend (scale alone,
load cell and bowl shown), feeder_assembly.blend (scale under the dispenser) and two pictures.
1 Blender unit = 1 mm. The floor is z = 0, the load cell lies along x.
"""
import math
import os

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
DISPENSER_BLEND = os.path.join(HERE, "..", "dispenser", "dispenser.blend")

# ---- load cell (5 kg bar, usual size: measure yours and change these numbers)
CELL_L, CELL_W, CELL_H = 80.0, 12.7, 12.7
HOLES_FROM_END = (5.0, 20.0)      # hole centres from each end: two holes 15 mm apart
SCREW_CLEAR, HEAD_D, HEAD_DEPTH = 5.5, 10.0, 3.0  # M5 x 16 button head screws (ISO 7380: head 9.5 x 2.75); for M4 holes in the cell use 4.5
SCREW_L, HEAD_H = 16.0, 2.75
# ---- printed parts
BASE_L, BASE_W, BASE_T = 150.0, 60.0, 5.0
SPACER_L, SPACER_W, SPACER_T = 25.0, 20.0, 6.0
PLATE_D, PLATE_T = 190.0, 6.0
RIM_IN, RIM_W, RIM_H = 160.0, 3.0, 5.0     # ring that keeps the bowl in place: inside = bowl bottom + 2 mm
STOP_D, STOP_H, STOP_HOLE = 10.0, 3.0, 2.8  # overload stop: M3 x 10 grub screw (no head) from below, under the free end
BASE_FIX_D = 4.5                            # 4 holes to screw the base to the feeder floor
# ---- bowl shown (not printed): bottom 150, top 180, 60 tall
BOWL_BOTTOM, BOWL_TOP, BOWL_H = 150.0, 180.0, 60.0
CHUTE_GAP = 10.0                            # gap between the bowl rim and the dispenser chute

Z_CELL0 = BASE_T + SPACER_T
Z_CELL1 = Z_CELL0 + CELL_H
Z_PLATE0 = Z_CELL1 + SPACER_T
Z_PLATE1 = Z_PLATE0 + PLATE_T
X0 = -CELL_L / 2
FIX_HOLES = [X0 + h for h in HOLES_FROM_END]              # fixed end (left), screwed to the base
FREE_HOLES = [-X0 - h for h in HOLES_FROM_END]            # free end (right), holds the plate
STOP_X = sum(FREE_HOLES) / 2

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system, scene.unit_settings.scale_length, scene.unit_settings.length_unit = "METRIC", 0.001, "MILLIMETERS"


def new_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def cyl(name, d, z0, z1, x=0.0, y=0.0, segs=96, d2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=d / 2, radius2=(d2 or d) / 2, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0 + z1) / 2))
    return new_obj(name, bm)


def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return new_obj(name, bm)


def boolean(target, other, op):
    m = target.modifiers.new(op, "BOOLEAN")
    m.operation, m.object, m.solver = op, other, "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(other, do_unlink=True)


# part 1: base, with the overload stop boss and 4 fixing holes; screws come from below (heads sunk in)
base = box("Scale_part_1_base", -BASE_L / 2, BASE_L / 2, -BASE_W / 2, BASE_W / 2, 0, BASE_T)
boolean(base, cyl("stop_boss", STOP_D, BASE_T - 0.5, BASE_T + STOP_H, STOP_X), "UNION")
boolean(base, cyl("stop_hole", STOP_HOLE, -1, BASE_T + STOP_H + 1, STOP_X, segs=32), "DIFFERENCE")
for x in FIX_HOLES:
    boolean(base, cyl("hole", SCREW_CLEAR, -1, BASE_T + 1, x, segs=48), "DIFFERENCE")
    boolean(base, cyl("head", HEAD_D, -1, HEAD_DEPTH, x, segs=48), "DIFFERENCE")
for sx in (-1, 1):
    for sy in (-1, 1):
        boolean(base, cyl("fix", BASE_FIX_D, -1, BASE_T + 1, sx * (BASE_L / 2 - 8), sy * (BASE_W / 2 - 8), 32), "DIFFERENCE")


# part 2: spacer (print two): one under the fixed end, one on top of the free end
def spacer(name, x_centre, z0):
    s = box(name, x_centre - SPACER_L / 2, x_centre + SPACER_L / 2, -SPACER_W / 2, SPACER_W / 2, z0, z0 + SPACER_T)
    for h in HOLES_FROM_END:
        hx = x_centre - SPACER_L / 2 + h if x_centre < 0 else x_centre + SPACER_L / 2 - h
        boolean(s, cyl("hole", SCREW_CLEAR, z0 - 1, z0 + SPACER_T + 1, hx, segs=48), "DIFFERENCE")
    return s


sp_low = spacer("Scale_part_2_spacer_fixed_end", X0 + SPACER_L / 2, BASE_T)
sp_high = spacer("Scale_part_2_spacer_free_end", -X0 - SPACER_L / 2, Z_CELL1)

# part 3: plate for the bowl, with a ring that keeps the bowl in place; screws come from above (heads sunk in)
plate = cyl("Scale_part_3_plate", PLATE_D, Z_PLATE0, Z_PLATE1)
ring = cyl("rim", RIM_IN + 2 * RIM_W, Z_PLATE1 - 0.5, Z_PLATE1 + RIM_H)
boolean(ring, cyl("rim_in", RIM_IN, Z_PLATE1 - 1, Z_PLATE1 + RIM_H + 1), "DIFFERENCE")
boolean(plate, ring, "UNION")
for x in FREE_HOLES:
    boolean(plate, cyl("hole", SCREW_CLEAR, Z_PLATE0 - 1, Z_PLATE1 + 1, x, segs=48), "DIFFERENCE")
    boolean(plate, cyl("head", HEAD_D, Z_PLATE1 - HEAD_DEPTH, Z_PLATE1 + 1, x, segs=48), "DIFFERENCE")

# load cell (shown, owned): bar with the two side holes in the middle and an arrow
cell = box("Load_cell_5kg_not_printed", X0, -X0, -CELL_W / 2, CELL_W / 2, Z_CELL0, Z_CELL1)
for dx in (-6.0, 6.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=5.5, radius2=5.5, depth=CELL_W + 2)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(dx, 0, (Z_CELL0 + Z_CELL1) / 2))
    boolean(cell, new_obj("gauge_hole", bm), "DIFFERENCE")
boolean(cell, box("gauge_slot", -6, 6, -CELL_W, CELL_W, (Z_CELL0 + Z_CELL1) / 2 - 2, (Z_CELL0 + Z_CELL1) / 2 + 2), "DIFFERENCE")
for x in FIX_HOLES + FREE_HOLES:
    boolean(cell, cyl("hole", 5.0, Z_CELL0 - 1, Z_CELL1 + 1, x, segs=32), "DIFFERENCE")

# screws (shown, bought): four M5 x 16 button head, one M3 x 10 grub screw
steel = []
def screw(name, x, z_head_top, down):
    """Button head screw; down=True: head on top, shank going down; else head at the bottom, shank going up."""
    if down:
        h = cyl(name, 9.5, z_head_top - HEAD_H, z_head_top, x, segs=32)
        boolean(h, cyl("shank", 5.0, z_head_top - HEAD_H - SCREW_L, z_head_top - HEAD_H + 0.1, x, segs=24), "UNION")
    else:
        h = cyl(name, 9.5, z_head_top, z_head_top + HEAD_H, x, segs=32)
        boolean(h, cyl("shank", 5.0, z_head_top + HEAD_H - 0.1, z_head_top + HEAD_H + SCREW_L, x, segs=24), "UNION")
    steel.append(h)
    return h
base_screws = [screw("M5x16_base_screw", x, HEAD_DEPTH - HEAD_H, False) for x in FIX_HOLES]
plate_screws = [screw("M5x16_plate_screw", x, Z_PLATE1 - HEAD_DEPTH + HEAD_H, True) for x in FREE_HOLES]
grub = cyl("M3x10_grub_screw_overload_stop", 3.0, 0.5, 10.5, STOP_X, segs=24)
steel.append(grub)

# bowl (shown, not printed)
bowl = cyl("Bowl_not_printed", BOWL_BOTTOM, Z_PLATE1, Z_PLATE1 + BOWL_H, d2=BOWL_TOP)
boolean(bowl, cyl("bowl_in", BOWL_BOTTOM - 4, Z_PLATE1 + 2, Z_PLATE1 + BOWL_H + 1, d2=BOWL_TOP - 4), "DIFFERENCE")


def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.4
    return m


green, alu = mat("Green", (0.1, 0.45, 0.2, 1)), mat("Aluminium", (0.8, 0.82, 0.85, 1))
for ob, m in ((base, green), (sp_low, mat("Orange", (0.9, 0.35, 0.05, 1))), (sp_high, None), (plate, green),
              (cell, alu), (bowl, mat("Steel", (0.6, 0.6, 0.62, 1))), *[(o, mat("Screw", (0.15, 0.15, 0.16, 1))) for o in steel]):
    ob.data.materials.clear()
    ob.data.materials.append(m or sp_low.data.materials[0])


def export(ob, fname):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    loc = ob.location.copy()
    bpy.ops.wm.stl_export(filepath=os.path.join(HERE, fname), export_selected_objects=True)


export(base, "scale_base.stl")
export(sp_low, "scale_spacer.stl")
export(plate, "scale_plate.stl")
sizes = {ob.name: [round(v, 1) for v in ob.dimensions] for ob in (base, sp_low, plate)}

# camera and light
world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
scene.world = world
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scene.collection.objects.link(cam)
cam.data.lens, cam.data.clip_end = 45, 5000
scene.camera = cam
for rot, e in (((40, 20, 30), 4.0), ((60, -30, 200), 2.0)):
    s = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    s.data.energy = e
    s.rotation_euler = tuple(math.radians(v) for v in rot)
    scene.collection.objects.link(s)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900

# picture 1: the scale exploded (parts lifted apart, bowl hidden)
bowl.hide_render = True
lift = {sp_low: 25, cell: 50, sp_high: 75, plate: 100, **{o: 100 for o in plate_screws}, **{o: -25 for o in base_screws}, grub: -25}
for ob, dz in lift.items():
    ob.location.z = dz
cam.location, cam.rotation_euler = (0, -470, 230), (math.radians(68), 0, 0)
scene.render.filepath = os.path.join(HERE, "scale_parts_exploded.png")
bpy.ops.render.render(write_still=True)
for ob in lift:
    ob.location.z = 0
bowl.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scale.blend"))

# whole feeder: the dispenser above, its chute CHUTE_GAP above the bowl rim, the bowl centred under the outlet
with bpy.data.libraries.load(DISPENSER_BLEND) as (src, dst):
    dst.objects = [n for n in src.objects]
disp = [ob for ob in dst.objects if ob is not None]
for ob in disp:
    if ob.type in ("MESH", "EMPTY") and ob.name not in ("Camera",):
        scene.collection.objects.link(ob)
root = bpy.data.objects["Dispenser"]
OUTLET_MID, CHUTE_BOTTOM = (228.0 + 285.0) / 2, -50.0     # from make_dispenser.py: outlet span, chute bottom under the axis
axis_z = Z_PLATE1 + BOWL_H + CHUTE_GAP - CHUTE_BOTTOM
root.location = (-OUTLET_MID, 0, axis_z)
for ob in disp:
    if ob.name.endswith("_cutaway_view") or ob.name.startswith("Auger_part"):
        ob.hide_render = True
cam.location, cam.rotation_euler = (-110, -820, 150), (math.radians(90), 0, 0)
scene.render.filepath = os.path.join(HERE, "feeder_scale_under_dispenser.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "feeder_assembly.blend"))
print("SCALE DONE", sizes, "plate top", Z_PLATE1, "bowl rim", Z_PLATE1 + BOWL_H, "chute bottom", Z_PLATE1 + BOWL_H + CHUTE_GAP,
      "dispenser axis", axis_z)
