"""
Slicer, Stage 1 (real slices): plans the cuts and prepares every cut piece
BEFORE any animation, so nothing is calculated during the render.

How it works:
  The knife cuts slices off the RIGHT end (+X), working leftward, one stroke at a time.
  For cut number k we prepare:
    slice k      the piece between cut k-1 and cut k (slice 1 is the right end cap)
    remainder k  everything to the left of cut k (the uncut block)
  Before cut 1 the camera sees the whole object. On the frame of cut k, the
  old remainder is hidden and "slice k + remainder k" appear in exactly the
  same place, so you can't see the swap; then the slice tips over onto the pile.
  Every cut face is filled with a solid face that uses the inside material.

  Each piece's origin (pivot point) is its bottom-right corner, so tipping it
  over to the right is a simple rotation.

  Pieces after k cuts = k + 1. Exact, by construction.
"""

import bpy
import bmesh
from mathutils import Vector, Matrix


def plan_cuts(obj, count):
    """Evenly spaced cut positions, from the right end leftward.
    The last piece left over is as thick as the slices."""
    xs = [v.co.x for v in obj.data.vertices]
    lo, hi = min(xs), max(xs)
    step = (hi - lo) / (count + 1)
    return [round(hi - step * (k + 1), 6) for k in range(count)]


def _piece_mesh(src_mesh, x_lo, x_hi, name):
    """Copy of the source mesh, keeping only the part between x_lo and x_hi,
    with the open cut(s) filled by solid faces in material slot 1 (inside)."""
    bm = bmesh.new()
    bm.from_mesh(src_mesh)
    if x_lo is not None:   # remove everything left of x_lo
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(x_lo, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    if x_hi is not None:   # remove everything right of x_hi
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(x_hi, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    open_edges = [e for e in bm.edges if e.is_boundary]
    if open_edges:
        res = bmesh.ops.holes_fill(bm, edges=open_edges, sides=0)
        for f in res["faces"]:
            f.material_index = 1      # inside material
            f.smooth = False          # flat, crisp cut face
            for e in f.edges:
                e.smooth = False      # sharp edge where the cut meets the skin
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in src_mesh.materials:
        mesh.materials.append(m)
    return mesh


def _make_piece(name, mesh, collection):
    """Object whose origin is the bottom-right corner of the piece."""
    xs = [v.co.x for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    pivot = Vector((max(xs), 0.0, min(zs)))
    mesh.transform(Matrix.Translation(-pivot))
    obj = bpy.data.objects.new(name, mesh)
    obj.location = pivot
    collection.objects.link(obj)
    return obj


def build_stage1(obj, cut_xs, collection):
    """Returns (slices, remainders). slices[k] and remainders[k] belong to cut k+1."""
    src = obj.data
    slices, remainders = [], []
    prev = None
    for k, x in enumerate(cut_xs, start=1):
        slices.append(_make_piece(f"Slice_{k:03d}", _piece_mesh(src, x, prev, f"Slice_{k:03d}"), collection))
        remainders.append(_make_piece(f"Remainder_{k:03d}", _piece_mesh(src, None, x, f"Remainder_{k:03d}"), collection))
        prev = x
    return slices, remainders
