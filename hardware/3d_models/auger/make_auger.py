"""Build the Kibbly auger in Blender (1 Blender unit = 1 mm).

Run in this folder: Blender --background --python make_auger.py
Makes auger.blend (full auger plus the two printable halves), auger_full.stl, auger_part_a_motor.stl,
auger_part_b_end.stl and auger_preview.png.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))

LENGTH = 300.0        # total length
OUTER_D = 50.0        # flight outer diameter
CORE_D = 16.0         # core shaft diameter
PITCH = 40.0          # one turn of the flight every 40 mm
FLIGHT_T = 3.0        # flight thickness along the axis
HUB_D, HUB_L = 22.0, 25.0          # motor end hub
END_D, END_L = 10.0, 15.0          # far end stub (turns in the end cap)
SHAFT_D, SHAFT_FLAT, SHAFT_DEPTH = 5.2, 4.7, 20.0   # NEMA 17 D shaft: 5 mm, 4.5 mm across the flat, plus clearance
SCREW_D, SCREW_Z = 2.8, 5.0        # M3 set screw: 5 mm from the end, on a 20 mm shaft too (tap it, or use a heat insert)
HEX_AF, HEX_L, HEX_CLEAR = 10.0, 12.0, 0.3   # joint between the two halves
SPLIT_Z = 150.0
FLIGHT_START, FLIGHT_END = HUB_L, LENGTH - END_L

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system, scene.unit_settings.scale_length, scene.unit_settings.length_unit = "METRIC", 0.001, "MILLIMETERS"


def obj_from_bmesh(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def cylinder(name, d, z0, z1, segs=96):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=d / 2, radius2=d / 2, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, (z0 + z1) / 2))
    return obj_from_bmesh(name, bm)


def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return obj_from_bmesh(name, bm)


def hexagon(name, af, z0, z1):
    return cylinder(name, af / math.cos(math.pi / 6), z0, z1, segs=6)


def flight(name):
    r_in, r_out = CORE_D / 2 - 1.0, OUTER_D / 2
    z_len = FLIGHT_END - FLIGHT_START - FLIGHT_T
    turns = z_len / PITCH
    steps = int(turns * 96)
    bm = bmesh.new()
    rings = []
    for i in range(steps + 1):
        f = i / steps
        a, z = 2 * math.pi * turns * f, FLIGHT_START + z_len * f
        c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * c, r * s, z + dz)) for r, dz in ((r_in, 0), (r_out, 0), (r_out, FLIGHT_T), (r_in, FLIGHT_T))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bmesh(name, bm)


def boolean(target, other, op):
    m = target.modifiers.new(op, "BOOLEAN")
    m.operation, m.object, m.solver = op, other, "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(other, do_unlink=True)


# body: core, hub, end stub and flight in one solid
auger = cylinder("Auger", CORE_D, HUB_L - 1, LENGTH - END_L + 1)
boolean(auger, cylinder("hub", HUB_D, 0, HUB_L), "UNION")
boolean(auger, cylinder("end", END_D, LENGTH - END_L, LENGTH), "UNION")
boolean(auger, flight("flight"), "UNION")
for zg in (12.0, 18.0):   # two shallow grooves on the hub, like the reference picture, clear of the set screw
    ring = cylinder("groove", HUB_D + 2, zg, zg + 1.5)
    boolean(ring, cylinder("groove_in", HUB_D - 2, zg - 1, zg + 2.5), "DIFFERENCE")
    boolean(auger, ring, "DIFFERENCE")
# motor socket: D shaped hole, and the set screw hole from the axis out through the flat side (+x)
hole = cylinder("shaft", SHAFT_D, -1, SHAFT_DEPTH)
boolean(hole, box("flat", SHAFT_FLAT - SHAFT_D / 2, 5, -5, 5, -2, SHAFT_DEPTH + 1), "DIFFERENCE")
boolean(auger, hole, "DIFFERENCE")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=SCREW_D / 2, radius2=SCREW_D / 2, depth=HUB_D / 2 + 2)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
bmesh.ops.translate(bm, verts=bm.verts, vec=((HUB_D / 2 + 2) / 2, 0, SCREW_Z))
boolean(auger, obj_from_bmesh("screw", bm), "DIFFERENCE")


def copy(src, name):
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = name
    scene.collection.objects.link(ob)
    return ob


# two printable halves joined by a hex peg
part_a = copy(auger, "Auger_part_A_motor_end")
boolean(part_a, box("cut_a", -40, 40, -40, 40, SPLIT_Z, LENGTH + 5), "DIFFERENCE")
boolean(part_a, hexagon("peg", HEX_AF, SPLIT_Z - 1, SPLIT_Z + HEX_L), "UNION")
part_b = copy(auger, "Auger_part_B_far_end")
boolean(part_b, box("cut_b", -40, 40, -40, 40, -5, SPLIT_Z), "DIFFERENCE")
boolean(part_b, hexagon("socket", HEX_AF + HEX_CLEAR, SPLIT_Z - 1, SPLIT_Z + HEX_L + 0.5), "DIFFERENCE")
part_a.location.x, part_b.location.x = 90.0, 150.0

mat = bpy.data.materials.new("Auger blue")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.03, 0.12, 0.75, 1)
bsdf.inputs["Roughness"].default_value = 0.35
for ob in (auger, part_a, part_b):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def export(ob, fname):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    loc = ob.location.copy()
    ob.location = (0, 0, 0)
    bpy.ops.wm.stl_export(filepath=os.path.join(HERE, fname), export_selected_objects=True)
    ob.location = loc


export(auger, "auger_full.stl")
export(part_a, "auger_part_a_motor.stl")
export(part_b, "auger_part_b_end.stl")

# preview: the full auger lying like in the reference picture
for ob in (part_a, part_b):
    ob.hide_render = True
auger.rotation_euler = (0, math.radians(90), math.radians(25))
auger.location = (-150 * math.cos(math.radians(25)), -150 * math.sin(math.radians(25)), 0)
world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
scene.world = world
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scene.collection.objects.link(cam)
cam.location, cam.rotation_euler = (0, -300, 240), (math.radians(51), 0, 0)
cam.data.lens, cam.data.clip_end = 40, 5000
scene.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 4
sun.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
scene.collection.objects.link(sun)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1400, 900
scene.render.filepath = os.path.join(HERE, "auger_preview.png")
bpy.ops.render.render(write_still=True)
for ob in (part_a, part_b):
    ob.hide_render = False
auger.rotation_euler, auger.location = (0, 0, 0), (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "auger.blend"))
print("AUGER DONE", [round(v, 1) for v in auger.dimensions])
