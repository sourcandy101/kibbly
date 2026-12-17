"""Export the feeder model for the live 3D demo page.

Run in this folder: Blender --background --python make_live_model.py
Reads ../3d_models/scale/feeder_assembly.blend (dispenser on the scale, made by the scripts in ../3d_models)
and writes model/feeder.glb (the parts, in millimetres) and model/layout.json (where the auger axis,
the hopper, the outlet and the bowl are), both in glTF axes: x = Blender x, y = Blender z (up), z = minus Blender y.
"""
import json
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "3d_models", "scale", "feeder_assembly.blend")
OUT = os.path.join(HERE, "model")

# same values as make_auger.py, make_dispenser.py and make_scale.py
PITCH, OUTER_D, CORE_D, BORE_D, WALL = 40.0, 50.0, 16.0, 54.0, 3.0
INLET, OUTLET, OPEN_W = (25.0, 105.0), (228.0, 285.0), 46.0
HOPPER = {"y0": 10.0, "y1": 115.0, "w0": OPEN_W, "l0": INLET[1] - INLET[0], "w1": 130.0 - 2 * WALL, "l1": 140.0 - 2 * WALL,
          "zc": (INLET[0] + INLET[1]) / 2}
BOWL_BOTTOM, BOWL_TOP, BOWL_H, BOWL_WALL = 150.0, 180.0, 60.0, 2.0

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
root = bpy.data.objects["Dispenser"]
M = root.matrix_world.copy()


def gl(v):
    return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]


def local_point(x, y, z):
    return gl(M @ Vector((x, y, z)))


def local_dir(x, y, z):
    return gl((M.to_3x3() @ Vector((x, y, z))).normalized())


bowl = bpy.data.objects["Bowl_not_printed"]
bz = [(bowl.matrix_world @ v.co).z for v in bowl.data.vertices]
layout = {
    "units": "mm",
    "auger": {"origin": local_point(0, 0, 0), "axis": local_dir(0, 0, 1), "up": local_dir(0, 1, 0), "open_side": local_dir(-1, 0, 0),
              "pitch": PITCH, "outer_d": OUTER_D, "core_d": CORE_D, "bore_d": BORE_D, "length": 300.0},
    "inlet": INLET, "outlet": OUTLET, "open_w": OPEN_W, "hopper": HOPPER,
    "bowl": {"center": gl(Vector((0, 0, min(bz) + BOWL_WALL))), "bottom_d": BOWL_BOTTOM - 2 * BOWL_WALL,
             "top_d": BOWL_TOP - 2 * BOWL_WALL, "height": BOWL_H - BOWL_WALL},
    "steps_per_turn": 3200,
}

colors = {
    "Auger": (0.95, 0.55, 0.12, 1), "Tube": (0.80, 0.84, 0.88, 1), "NEMA17": (0.10, 0.10, 0.11, 1),
    "Scale_part": (0.30, 0.55, 0.80, 1), "Load_cell": (0.75, 0.76, 0.78, 1), "Bowl": (0.62, 0.63, 0.66, 1), "M": (0.15, 0.15, 0.16, 1),
}
keep = []
for ob in list(bpy.data.objects):
    if ob.type != "MESH" or ob.name.startswith("Auger_part"):
        if ob.type != "MESH":
            continue
        bpy.data.objects.remove(ob, do_unlink=True)
        continue
    keep.append(ob)
for ob in keep:
    mw = ob.matrix_world.copy()
    ob.parent = None
    ob.matrix_world = mw
    ob.hide_render = ob.hide_viewport = False
    ob.hide_set(False)
    for key, rgba in colors.items():
        if ob.name.startswith(key):
            m = bpy.data.materials.new(ob.name + "_mat")
            m.use_nodes = True
            p = m.node_tree.nodes["Principled BSDF"]
            p.inputs["Base Color"].default_value = rgba
            p.inputs["Roughness"].default_value = 0.45
            p.inputs["Metallic"].default_value = 0.6 if key in ("Load_cell", "Bowl", "M") else 0.0
            ob.data.materials.clear()
            ob.data.materials.append(m)
            break
bpy.ops.object.select_all(action="DESELECT")
for ob in keep:
    ob.select_set(True)
bpy.context.view_layer.objects.active = keep[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

os.makedirs(OUT, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "feeder.glb"), export_format="GLB", use_selection=True,
                          export_yup=True, export_apply=True, export_cameras=False, export_lights=False)
with open(os.path.join(OUT, "layout.json"), "w") as f:
    json.dump(layout, f, indent=2)
print("LIVE MODEL DONE", [o.name for o in keep])
print(json.dumps(layout))
