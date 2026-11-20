"""
Object library: builds the object to be cut from a recipe.

Every object is a closed, solid mesh (no holes), sitting on the board (bottom
at z = 0), centred on x = 0, y = 0. Closed meshes matter: the slicer fills each
cut with a solid face, which only works if the outside has no gaps.

Recipe example:
    "object": {"shape": "rounded_box", "size": [0.09, 0.06, 0.032], "roundness": 0.3}

Shapes so far:
    rounded_box  soap bar, cake, brick (roundness 0.1 = boxy, 1.0 = egg-like)
    sphere       apple, ball, marble
"""

import bpy
import bmesh


def _rounded_box(bm, size, roundness):
    # Start from a dense sphere and push each point toward the box corners.
    # Smaller exponent = flatter sides and sharper corners.
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    e = max(0.05, min(1.0, roundness))
    for v in bm.verts:
        v.co = [(abs(c) ** e) * (1 if c >= 0 else -1) for c in v.co]
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)


def _sphere(bm, size):
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)


SHAPES = {"rounded_box": _rounded_box, "sphere": _sphere}


def build(spec, name="Subject"):
    shape = spec.get("shape")
    if shape not in SHAPES:
        raise ValueError(f"Unknown object shape '{shape}'. Use one of: {', '.join(SHAPES)} "
                         f"(or add a new shape to scripts/objects.py).")
    bm = bmesh.new()
    if shape == "rounded_box":
        _rounded_box(bm, spec["size"], spec.get("roundness", 0.3))
    else:
        _sphere(bm, spec["size"])
    # sit the object on the board: lowest point at z = 0
    min_z = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -min_z), verts=bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)
