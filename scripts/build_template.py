"""
Builds template/lab_template.blend: the fixed "lab" every video starts from.

It contains: wooden chopping board, knife (blade with a ground cutting edge +
handle), soft warm studio lights, a reflection probe so steel looks like steel,
camera, and render settings (Eevee, 1080 x 1920, 30 fps, 32 samples).
The object being cut is NOT in the template; produce.py adds it from a recipe
and also animates the camera.

How to run (Claude normally does this):
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        --python scripts/build_template.py

Scale: 1 Blender unit = 1 metre. The board's top surface is at height 0,
so objects sit at z = 0 and the knife edge touches the board at z = 0.
"""

import bpy
import bmesh
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import materials  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJECT, "template", "lab_template.blend")

# Knife size: blade length is 1.5 x a standard 9 cm object.
BLADE_LEN = 0.135      # 13.5 cm blade
BLADE_H = 0.034        # 3.4 cm tall at the heel
SPINE_T = 0.0020       # 2 mm thick at the spine
EDGE_BAND = 0.0035     # height of the ground cutting edge (the bright strip)
EDGE_T = 0.0005        # thickness where the edge grind starts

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


def rounded_box(name, sx, sy, sz, bevel, segments=4):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segments,
                    profile=0.5, affect="EDGES")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


# ---------- chopping board: 40 x 30 cm, 2.5 cm thick, top at z = 0 ----------
board = link(bpy.data.objects.new("Board", rounded_box("Board", 0.40, 0.30, 0.025, 0.004)), lab)
board.location = (0.03, 0.02, -0.0125)
board.data.materials.append(materials.wood())

# ---------- floor under the board ----------
fl_mesh = bpy.data.meshes.new("Backdrop")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0)
bm.to_mesh(fl_mesh)
bm.free()
floor = link(bpy.data.objects.new("Backdrop", fl_mesh), lab)
floor.location = (0, 0, -0.0251)
floor.data.materials.append(materials.simple("Backdrop", (0.32, 0.26, 0.22), 0.8))


# ---------- knife ----------
def knife_blade_mesh():
    """Chef's knife blade, built from cross-sections along its length.

    Lies in the Y-Z plane (cuts along X). Origin = middle of the straight
    cutting edge, so knife z = 0 means the edge touches the board.
    Heel (handle end) at +Y, tip at -Y. The last 25% curves up to the tip.
    Faces in material slot 1 are the ground cutting edge (a bright strip)."""
    bm = bmesh.new()
    steps = 60
    rings = []
    for i in range(steps + 1):
        u = i / steps                                   # 0 = heel, 1 = tip
        y = BLADE_LEN / 2 - u * BLADE_LEN
        edge_z = 0.6 * BLADE_H * max(0.0, (u - 0.75) / 0.25) ** 2
        spine_z = BLADE_H - 0.4 * BLADE_H * max(0.0, (u - 0.8) / 0.2) ** 2
        taper = 1.0 - 0.9 * max(0.0, (u - 0.85) / 0.15)  # thinner toward the tip
        band = min(EDGE_BAND, (spine_z - edge_z) * 0.5)
        pts = [(0.0, edge_z),                              # the sharp edge
               (EDGE_T * taper, edge_z + band),            # top of the edge grind, right side
               (SPINE_T / 2 * taper, spine_z),             # spine, right
               (-SPINE_T / 2 * taper, spine_z),            # spine, left
               (-EDGE_T * taper, edge_z + band)]           # top of the edge grind, left side
        rings.append([bm.verts.new((x, y, z)) for x, z in pts])
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(5):
            f = bm.faces.new((a[j], a[(j + 1) % 5], b[(j + 1) % 5], b[j]))
            f.material_index = 1 if j in (0, 4) else 0     # edge grind strips
    bm.faces.new(rings[0][::-1])                           # heel end cap
    tip = bm.verts.new((0, -BLADE_LEN / 2 - 0.002, 0.6 * BLADE_H))
    for j in range(5):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % 5], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = False
    mesh = bpy.data.meshes.new("Blade")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


knife = link(bpy.data.objects.new("Knife", knife_blade_mesh()), lab)
knife.data.materials.append(materials.steel())
knife.data.materials.append(materials.steel_edge())

handle = link(bpy.data.objects.new("KnifeHandle", rounded_box("KnifeHandle", 0.017, 0.085, 0.021, 0.006)), lab)
handle.parent = knife
handle.location = (0, BLADE_LEN / 2 + 0.042, BLADE_H * 0.62)
handle.data.materials.append(materials.simple("Handle", (0.025, 0.02, 0.02), 0.3, coat=0.5))
knife.location = (0, 0, 0.12)  # parked above the board; produce.py animates it

# ---------- warm, bright studio lighting ----------
world = bpy.data.worlds.new("LabWorld")
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
# soft warm gradient (bright above, darker below) so steel has something to reflect
coord = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.45
ramp.color_ramp.elements[0].color = (0.42, 0.33, 0.26, 1)   # warm, not black: the blade reflects this
ramp.color_ramp.elements[1].position = 0.75
ramp.color_ramp.elements[1].color = (1.0, 0.92, 0.82, 1)
mapr = nt.nodes.new("ShaderNodeMapRange")
mapr.inputs["From Min"].default_value = -1
nt.links.new(coord.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
nt.links.new(mapr.outputs["Result"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.25
scene.world = world

WARM = (1.0, 0.86, 0.72)
COOL = (0.80, 0.88, 1.0)
for name, loc, energy, size, color in [
    ("KeyLight", (0.30, -0.30, 0.45), 9, 0.35, WARM),    # main light, warm, front-right
    ("FillLight", (-0.40, -0.25, 0.25), 1.2, 0.6, COOL),  # soft fill, keeps shadows from going black
    ("RimLight", (-0.05, 0.40, 0.30), 7, 0.25, WARM),    # back light: bright outline on top edges
    ("TopSoftbox", (0.0, -0.05, 0.55), 3, 0.5, WARM),     # big soft top light: shine on glossy surfaces
]:
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size, data.color = energy, size, color
    lo = link(bpy.data.objects.new(name, data), lab)
    lo.location = loc
    lo.rotation_euler = (-lo.location).to_track_quat("-Z", "Y").to_euler()

# Bright "softbox" card out of shot: the long highlight you see sliding along the blade
card_mesh = bpy.data.meshes.new("ReflectionCard")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
bm.to_mesh(card_mesh)
bm.free()
card = link(bpy.data.objects.new("ReflectionCard", card_mesh), lab)
card.scale = (0.12, 1.0, 1.0)
card.location = (0.30, 0.0, 0.25)
card.rotation_euler = (0, math.radians(-60), 0)
card.data.materials.append(materials.emitter("CardGlow", (1.0, 0.95, 0.88), 3.0))
card.visible_camera = False      # only shows up in reflections

probe_data = bpy.data.lightprobes.new("ReflectionProbe", "SPHERE")
probe = link(bpy.data.objects.new("ReflectionProbe", probe_data), lab)
probe.location = (0.02, 0, 0.05)
probe.scale = (0.4, 0.4, 0.4)

# ---------- camera (produce.py sets its exact position and move per video) ----------
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam_data.clip_start = 0.01
cam_data.clip_end = 20
cam = link(bpy.data.objects.new("Camera", cam_data), lab)
aim = link(bpy.data.objects.new("CameraAim", None), lab)   # the point the camera looks at
aim.location = (0, 0, 0.015)
track = cam.constraints.new("TRACK_TO")
track.target = aim
cam.location = (0.11, -0.22, 0.23)
scene.camera = cam

# ---------- render settings ----------
r = scene.render
r.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32          # see DECISIONS.md (16 showed slight grain once reflections were on)
scene.eevee.use_raytracing = True            # real reflections on the blade and glossy surfaces
scene.eevee.ray_tracing_method = "SCREEN"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 30
r.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
looks = [i.identifier for i in scene.view_settings.bl_rna.properties["look"].enum_items]
for wanted in ("AgX - Punchy", "AgX - Medium High Contrast", "Punchy", "Medium High Contrast"):
    try:
        scene.view_settings.look = wanted   # more contrast so colours pop on a phone
        break
    except TypeError:
        pass
print(f"[template] colour look: {scene.view_settings.look} (available: {looks})")
scene.view_settings.exposure = 0.0

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print(f"[template] saved {OUT}")
