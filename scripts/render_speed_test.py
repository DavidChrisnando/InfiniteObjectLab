"""
Phase 0 render speed test.

What it does: builds a simple stand-in for our real scene (wooden board, a glossy
object, a knife-shaped blade, soft studio lights, fixed camera), animates it,
renders a short clip at full size (1080 x 1920, 30 fps) with Eevee, and reports
how many seconds each frame took.

How to run (Claude normally runs this for you):
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        --python scripts/render_speed_test.py -- --frames 30 --samples 64

Results are printed at the end and saved to output/tests/render_speed_<samples>.txt
"""

import bpy
import sys
import time
import math
import os
import argparse

# ---------- read settings passed after "--" ----------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--frames", type=int, default=30, help="how many frames to render")
parser.add_argument("--samples", type=int, default=64, help="Eevee quality samples (higher = nicer, slower)")
args = parser.parse_args(argv)

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PROJECT, "output", "tests", f"speed_{args.samples}")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- empty scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, roughness, metallic=0.0, coat=0.0):
    """A simple shiny material. color is (r, g, b) from 0 to 1."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def wood_material():
    """Procedural wood-like board, so the test includes a textured surface."""
    mat = material("Board", (0.45, 0.27, 0.13), 0.55)
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.17, 0.08, 1)
    ramp.color_ramp.elements[1].color = (0.55, 0.35, 0.18, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


# ---------- objects ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.03))
board = bpy.context.object
board.name = "Board"
board.scale = (0.40, 0.28, 0.03)
bpy.ops.object.modifier_add(type="BEVEL")
board.modifiers["Bevel"].width = 0.01
board.data.materials.append(wood_material())

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0, 0, 0.06), segments=64, ring_count=32)
obj = bpy.context.object
obj.name = "TestObject"
bpy.ops.object.shade_smooth()
obj.data.materials.append(material("Glossy", (0.95, 0.25, 0.35), 0.15, coat=1.0))

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.25))
blade = bpy.context.object
blade.name = "Blade"
blade.scale = (0.002, 0.20, 0.05)
blade.data.materials.append(material("Steel", (0.8, 0.8, 0.82), 0.2, metallic=1.0))

bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.06))
floor = bpy.context.object
floor.data.materials.append(material("Backdrop", (0.12, 0.12, 0.14), 0.8))

# ---------- animation: object spins, blade chops up and down ----------
end = args.frames
scene.frame_start, scene.frame_end = 1, end
obj.rotation_euler = (0, 0, 0)
obj.keyframe_insert("rotation_euler", frame=1)
obj.rotation_euler = (0, 0, math.radians(90))
obj.keyframe_insert("rotation_euler", frame=end)
for f in range(1, end + 1, 10):
    blade.location.z = 0.25
    blade.keyframe_insert("location", frame=f)
    blade.location.z = 0.07
    blade.keyframe_insert("location", frame=f + 5)

# ---------- soft studio lights ----------
for name, loc, energy, size in [("Key", (0.5, -0.5, 0.8), 60, 0.6),
                                ("Fill", (-0.6, -0.3, 0.5), 25, 0.8),
                                ("Rim", (0, 0.6, 0.6), 40, 0.4)]:
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size = energy, size
    lo = bpy.data.objects.new(name, light)
    lo.location = loc
    scene.collection.objects.link(lo)
    con = lo.constraints.new("TRACK_TO")
    con.target = obj

world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
scene.world = world

# ---------- fixed camera, framed for 9:16 ----------
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam = bpy.data.objects.new("Camera", cam_data)
cam.location = (0, -0.75, 0.45)
scene.collection.objects.link(cam)
con = cam.constraints.new("TRACK_TO")
con.target = obj
scene.camera = cam

# ---------- render settings: our production target ----------
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = args.samples
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT_DIR, "frame_")

# ---------- time each frame ----------
times = []
_start = [0.0]


def on_pre(*_):
    _start[0] = time.perf_counter()


def on_post(*_):
    times.append(time.perf_counter() - _start[0])
    print(f"[speed test] frame {len(times)}/{end}: {times[-1]:.2f} s", flush=True)


bpy.app.handlers.render_pre.append(on_pre)
bpy.app.handlers.render_post.append(on_post)

wall = time.perf_counter()
bpy.ops.render.render(animation=True)
wall = time.perf_counter() - wall

# The first frame includes one-off shader compiling, so the steady speed ignores it.
steady = times[1:] if len(times) > 1 else times
avg = sum(steady) / len(steady)
report = (
    f"Eevee samples: {args.samples}\n"
    f"Frames rendered: {len(times)} at 1080x1920\n"
    f"First frame (includes shader setup): {times[0]:.2f} s\n"
    f"Steady average: {avg:.2f} s per frame (min {min(steady):.2f}, max {max(steady):.2f})\n"
    f"Total wall time: {wall:.1f} s\n"
    f"Estimate for one 20 s video (600 frames): {avg * 600 / 60:.1f} min\n"
    f"Estimate for 5 videos (3,000 frames): {avg * 3000 / 3600:.1f} hours\n"
)
print("\n===== RENDER SPEED RESULT =====\n" + report, flush=True)
with open(os.path.join(PROJECT, "output", "tests", f"render_speed_{args.samples}.txt"), "w") as fh:
    fh.write(report)
