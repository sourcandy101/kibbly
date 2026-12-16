"""Build the Kibbly dispenser in Blender: the tube, hopper, outlet, end cap and NEMA 17 mount around the auger.

Run in this folder: Blender --background --python make_dispenser.py   (after ../auger/make_auger.py)
Makes dispenser.blend (tube halves, auger and motor in place), tube_part_a_motor.stl, tube_part_b_outlet.stl,
dispenser_preview.png (cut open) and dispenser_parts.png (the 4 printed parts). 1 Blender unit = 1 mm.
The auger axis is Z, the motor end at Z = 0; "up" (the hopper side) is +Y.
"""
import math
import os

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
AUGER_BLEND = os.path.join(HERE, "..", "auger", "auger.blend")

BORE_D, WALL = 54.0, 3.0              # 2 mm clearance around the 50 mm auger
OD = BORE_D + 2 * WALL
PLATE_T, GAP = 5.0, 3.0               # motor plate, and the gap between it and the auger hub
Z_PLATE0, Z_PLATE1 = -GAP - PLATE_T, -GAP
NEMA, NEMA_HOLES, NEMA_BOSS = 42.3, 31.0, 22.0
NEMA_LEN, SHAFT_LEN = 40.0, 20.0      # our 17HS4401: 40 mm body, 5 mm D shaft a little over 20 mm long
CAP0, CAP1 = 287.0, 297.0             # end cap holding the auger stub (stub is z 285 to 300)
STUB_HOLE = 10.6
INLET = (25.0, 105.0)                 # hopper opening along the tube, on top
OUTLET = (228.0, 285.0)               # outlet opening, underneath
OPEN_W = 46.0
SPLIT = 150.0                         # the tube is printed in two halves bolted at this flange
FLANGE_D, FLANGE_T, BOLT_R = 84.0, 4.0, 36.0
FOOT_Y = -50.0
FEET = ((40.0, 60.0), (115.0, 135.0))  # both on half A, so nothing stands over the bowl under the outlet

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


def cyl(name, d, z0, z1, x=0.0, y=0.0, segs=96):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=d / 2, radius2=d / 2, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0 + z1) / 2))
    return new_obj(name, bm)


def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return new_obj(name, bm)


def frustum(name, y0, w0, l0, y1, w1, l1, zc):
    bm = bmesh.new()
    lo = [bm.verts.new((sx * w0 / 2, y0, zc + sz * l0 / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [bm.verts.new((sx * w1 / 2, y1, zc + sz * l1 / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def boolean(target, other, op):
    m = target.modifiers.new(op, "BOOLEAN")
    m.operation, m.object, m.solver = op, other, "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(other, do_unlink=True)


def tube_half(name, z0, z1):
    t = cyl(name, OD, z0, z1)
    fz = (SPLIT - FLANGE_T, SPLIT) if z1 <= SPLIT + 1 else (SPLIT, SPLIT + FLANGE_T)
    boolean(t, cyl("flange", FLANGE_D, *fz), "UNION")
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        boolean(t, cyl("bolt", 3.4, fz[0] - 1, fz[1] + 1, BOLT_R * math.cos(a), BOLT_R * math.sin(a), 24), "DIFFERENCE")
    for f0, f1 in FEET:
        if z0 <= f0 and f1 <= z1:
            boolean(t, box("foot", -OD / 2 - 6, OD / 2 + 6, FOOT_Y, 0, f0, f1), "UNION")
    return t


# tube half A: motor plate, tube, hopper
a = tube_half("Tube_part_A_motor", Z_PLATE1, SPLIT)
plate = box("plate", -NEMA / 2 - 4, NEMA / 2 + 4, -NEMA / 2 - 4, NEMA / 2 + 4, Z_PLATE0, Z_PLATE1 + 0.5)
boolean(plate, cyl("boss", NEMA_BOSS + 0.6, Z_PLATE0 - 1, Z_PLATE1 + 1), "DIFFERENCE")
for sx in (-1, 1):
    for sy in (-1, 1):
        boolean(plate, cyl("m3", 3.4, Z_PLATE0 - 1, Z_PLATE1 + 1, sx * NEMA_HOLES / 2, sy * NEMA_HOLES / 2, 24), "DIFFERENCE")
boolean(a, plate, "UNION")
zc, ln = (INLET[0] + INLET[1]) / 2, INLET[1] - INLET[0]
boolean(a, frustum("hopper", 10, OPEN_W + 2 * WALL, ln + 2 * WALL, 115, 130, 140, zc), "UNION")
boolean(a, frustum("hopper_in", 10, OPEN_W, ln, 116, 130 - 2 * WALL, 140 - 2 * WALL, zc), "DIFFERENCE")
boolean(a, cyl("bore", BORE_D, Z_PLATE1, SPLIT + 1), "DIFFERENCE")

# tube half B: tube, outlet chute, end cap with the hole for the auger stub
b = tube_half("Tube_part_B_outlet", SPLIT, CAP1)
zc, ln = (OUTLET[0] + OUTLET[1]) / 2, OUTLET[1] - OUTLET[0]
boolean(b, box("chute", -(OPEN_W / 2 + WALL), OPEN_W / 2 + WALL, FOOT_Y, 0, OUTLET[0] - WALL, OUTLET[1] + WALL), "UNION")
boolean(b, box("chute_in", -OPEN_W / 2, OPEN_W / 2, FOOT_Y - 1, 0, OUTLET[0], OUTLET[1]), "DIFFERENCE")
boolean(b, cyl("bore", BORE_D, SPLIT - 1, CAP0), "DIFFERENCE")
boolean(b, cyl("stub_hole", STUB_HOLE, CAP0 - 1, CAP1 + 1), "DIFFERENCE")

# NEMA 17 17HS4401 (shown only): 42.3 mm body, 22 mm boss, 5 mm shaft 24 mm long
motor = box("NEMA17_17HS4401_not_printed", -NEMA / 2, NEMA / 2, -NEMA / 2, NEMA / 2, Z_PLATE0 - NEMA_LEN, Z_PLATE0)
boolean(motor, cyl("boss", NEMA_BOSS, Z_PLATE0 - 1, Z_PLATE0 + 2), "UNION")
boolean(motor, cyl("shaft", 5.0, Z_PLATE0, Z_PLATE0 + SHAFT_LEN, segs=32), "UNION")

# the auger and its two halves, from their own file
with bpy.data.libraries.load(AUGER_BLEND) as (src, dst):
    dst.objects = ["Auger", "Auger_part_A_motor_end", "Auger_part_B_far_end"]
auger, aug_a, aug_b = dst.objects
for ob in dst.objects:
    scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = (0, 0, 0), (0, 0, 0)


def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgba
    p.inputs["Roughness"].default_value = 0.4
    return m


grey = mat("Tube grey", (0.75, 0.75, 0.72, 1))
for ob, m in ((a, grey), (b, grey), (motor, mat("Motor", (0.12, 0.12, 0.13, 1)))):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def export(ob, fname):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=os.path.join(HERE, fname), export_selected_objects=True)


export(a, "tube_part_a_motor.stl")
export(b, "tube_part_b_outlet.stl")
sizes = {ob.name: [round(v, 1) for v in ob.dimensions] for ob in (a, b, aug_a, aug_b)}

# fit check against the 17HS4401
shaft_end = Z_PLATE0 + SHAFT_LEN
print("FIT shaft inside the auger hub:", round(shaft_end - 0.0, 1), "mm of the 20 mm hole; set screw at 5 mm is",
      "on the shaft" if shaft_end > 5 + 1.4 else "OFF the shaft")
print("FIT boss hole 22.6 for the 22 mm boss; plate", PLATE_T, "mm for the 2 mm boss; M3 holes on", NEMA_HOLES, "mm")

# cut-away copies for the picture (made in tube coordinates)
cuts = []
for ob in (a, b):
    c = ob.copy()
    c.data = ob.data.copy()
    c.name = ob.name + "_cutaway_view"
    scene.collection.objects.link(c)
    boolean(c, box("cut", -200, 0, -200, 200, -100, 400), "DIFFERENCE")
    cuts.append(c)

root = bpy.data.objects.new("Dispenser", None)
scene.collection.objects.link(root)
for ob in (a, b, motor, auger, aug_a, aug_b, *cuts):
    ob.parent = root
root.rotation_euler = (math.radians(90), 0, math.radians(90))   # axis along +x, hopper up

world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
scene.world = world
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scene.collection.objects.link(cam)
cam.data.lens, cam.data.clip_end = 40, 5000
scene.camera = cam
for rot, e in (((40, 20, 30), 4.0), ((60, -30, 200), 2.0)):
    s = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    s.data.energy = e
    s.rotation_euler = tuple(math.radians(v) for v in rot)
    scene.collection.objects.link(s)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900

# picture 1: assembled, cut open
for ob in (a, b, aug_a, aug_b):
    ob.hide_render = True
cam.location, cam.rotation_euler = (150, -520, 230), (math.radians(68), 0, 0)
scene.render.filepath = os.path.join(HERE, "dispenser_preview.png")
bpy.ops.render.render(write_still=True)

# picture 2: the four printed parts apart
for ob in (auger, motor, *cuts):
    ob.hide_render = True
for ob in (a, b, aug_a, aug_b):
    ob.hide_render = False
b.location = (0, 0, 60)                    # tube half B moved along the axis
aug_a.location = (0, -150, 0)              # auger halves below, apart
aug_b.location = (0, -150, 60)
cam.location, cam.rotation_euler = (180, -700, 260), (math.radians(72), 0, 0)
scene.render.filepath = os.path.join(HERE, "dispenser_parts.png")
bpy.ops.render.render(write_still=True)

# saved file: assembled with the full auger; the halves and cut-away copies hidden (eye in the Outliner)
b.location = aug_a.location = aug_b.location = (0, 0, 0)
for ob in (auger, motor):
    ob.hide_render = False
for ob in (aug_a, aug_b, *cuts):
    ob.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dispenser.blend"))
print("DISPENSER DONE", sizes)
