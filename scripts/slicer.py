"""
Slicer, Stage 1 (real slices): plans the cuts and prepares every cut piece
BEFORE any animation, so nothing is calculated during the render.

How it works:
  The knife cuts slices off the left end (-X), one stroke at a time.
  For cut number k we prepare:
    slice k      the thin piece between cut k-1 and cut k
    remainder k  everything to the right of cut k (the uncut block)
  Before cut 1 the camera sees the whole object. On the frame of cut k, the
  old remainder is hidden and "slice k + remainder k" appear in exactly the
  same place, so you can't see the swap; then the slice eases away.
  Every cut face is filled with a solid face that uses the inside material.

  Pieces after k cuts = k + 1. Exact, by construction.
"""

import bpy
import bmesh


def plan_cuts(obj, count):
    """Evenly spaced cut positions along X, leaving the last piece as thick as the slices."""
    xs = [v.co.x for v in obj.data.vertices]
    lo, hi = min(xs), max(xs)
    step = (hi - lo) / (count + 1)
    return [round(lo + step * (k + 1), 6) for k in range(count)]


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


def build_stage1(obj, cut_xs, collection):
    """Returns (slices, remainders). slices[k] and remainders[k] belong to cut k+1."""
    src = obj.data
    slices, remainders = [], []
    prev = None
    for k, x in enumerate(cut_xs, start=1):
        s = bpy.data.objects.new(f"Slice_{k:03d}", _piece_mesh(src, prev, x, f"Slice_{k:03d}"))
        r = bpy.data.objects.new(f"Remainder_{k:03d}", _piece_mesh(src, x, None, f"Remainder_{k:03d}"))
        collection.objects.link(s)
        collection.objects.link(r)
        slices.append(s)
        remainders.append(r)
        prev = x
    return slices, remainders
