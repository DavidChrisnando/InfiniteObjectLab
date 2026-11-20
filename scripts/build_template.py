"""
Builds template/lab_template.blend: the fixed "lab" every video starts from.

It contains: wooden chopping board, knife (blade + handle), backdrop, soft studio
lights, camera, and our render settings (Eevee, 1080 x 1920, 30 fps, 16 samples).
The object being cut is NOT in the template; produce.py adds it from a recipe.

How to run (Claude normally does this):
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        --python scripts/build_template.py

Scale: 1 Blender unit = 1 metre. The board's top surface is at height 0,
so objects sit at z = 0 and the knife "touches the board" at z = 0.
"""

import bpy
import bmesh
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import materials  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJECT, "template", "lab_template.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Lab"


def link(obj, coll):
    coll.objects.link(obj)
    return obj


lab = bpy.data.collections.new("LAB")          # fixed set pieces
scene.collection.children.link(lab)
subject = bpy.data.collections.new("SUBJECT")  # produce.py puts the object + pieces here
scene.collection.children.link(subject)


# ---------- chopping board: 36 x 26 cm, 2.5 cm thick, top at z = 0 ----------
def rounded_box(name, sx, sy, sz, bevel, segments=4):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segments,
                    profile=0.5, affect="EDGES", harden_normals=False)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    return mesh


board = link(bpy.data.objects.new("Board", rounded_box("Board", 0.36, 0.26, 0.025, 0.004)), lab)
board.location = (0, 0, -0.0125)
board.data.materials.append(materials.wood())
board.data.shade_smooth_by_angle(angle=0.6) if hasattr(board.data, "shade_smooth_by_angle") else None

# ---------- backdrop: big floor plane under the board ----------
fl_mesh = bpy.data.meshes.new("Backdrop")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0)
bm.to_mesh(fl_mesh)
bm.free()
floor = link(bpy.data.objects.new("Backdrop", fl_mesh), lab)
floor.location = (0, 0, -0.0251)
floor.data.materials.append(materials.simple("Backdrop", (0.16, 0.14, 0.13), 0.9))

# ---------- knife ----------
# The knife's origin is the middle of the blade's cutting edge, so
# "knife z = 0" means the edge is touching the board. The blade lies in the
# Y-Z plane (it cuts along X), the handle points toward +Y (away from camera).
blade_len, blade_h, blade_t = 0.20, 0.045, 0.0016
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(blade_t, blade_len, blade_h), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, blade_h / 2), verts=bm.verts)
for v in bm.verts:                      # sharpen: bottom edge comes to a point
    if v.co.z < 1e-6:
        v.co.x = 0.0
for v in bm.verts:                      # angled tip at the -Y end
    if v.co.y < 0 and v.co.z > blade_h * 0.5:
        v.co.y += 0.03
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
blade_mesh = bpy.data.meshes.new("Blade")
bm.to_mesh(blade_mesh)
bm.free()
knife = link(bpy.data.objects.new("Knife", blade_mesh), lab)
knife.data.materials.append(materials.steel())

handle = link(bpy.data.objects.new("KnifeHandle", rounded_box("KnifeHandle", 0.022, 0.11, 0.026, 0.006)), lab)
handle.parent = knife
handle.location = (0, blade_len / 2 + 0.055, blade_h * 0.62)
handle.data.materials.append(materials.simple("Handle", (0.03, 0.03, 0.035), 0.35))

knife.location = (0, 0, 0.12)  # parked above the board; produce.py animates it

# ---------- soft studio lights ----------
world = bpy.data.worlds.new("LabWorld")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.55, 0.58, 1)
bg.inputs["Strength"].default_value = 0.22
scene.world = world

for name, loc, energy, size in [
    ("KeyLight", (0.35, -0.35, 0.55), 8, 0.5),
    ("FillLight", (-0.45, -0.25, 0.35), 2.5, 0.7),
    ("RimLight", (-0.1, 0.45, 0.4), 7, 0.35),
]:
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size = energy, size
    lo = link(bpy.data.objects.new(name, data), lab)
    lo.location = loc
    # point each light at the middle of the board
    direction = -lo.location.copy()
    lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# ---------- camera: fixed 3/4 view from the front-right, portrait ----------
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam_data.clip_start = 0.01
cam_data.clip_end = 20
cam = link(bpy.data.objects.new("Camera", cam_data), lab)
aim = bpy.data.objects.new("CameraAim", None)   # the point the camera looks at
link(aim, lab)
aim.location = (0, 0, 0.015)
track = cam.constraints.new("TRACK_TO")
track.target = aim
cam.location = (0.13, -0.29, 0.21)   # close enough that the object fills ~70% of the width
scene.camera = cam

# ---------- render settings ----------
r = scene.render
r.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16          # decided in Phase 0 (see DECISIONS.md)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 30
r.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in \
    [i.identifier for i in scene.view_settings.bl_rna.properties["look"].enum_items] else "None"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print(f"[template] saved {OUT}")
