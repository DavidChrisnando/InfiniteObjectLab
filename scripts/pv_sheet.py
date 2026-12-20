"""
Labelled comparison sheet for the papaya batch previews (20 Dec 2026). No ImageMagick / PIL / ffmpeg drawtext on
this Mac, so the labels are drawn with a small built-in 5x7 pixel font, in Blender's Python (numpy + bpy images).
  Blender -b --factory-startup --python scripts/pv_sheet.py -- <out.png> <tile_w> <rows.json>
rows.json: {"title": "...", "cols": ["f40", "f180"],
            "rows": [{"label": "5a baseline", "images": ["a.png", "b.png"]}, ...]}
Missing images leave a grey tile.
"""
import json
import sys

import bpy
import numpy as np

F = {  # 5x7 glyphs, rows top to bottom, '#' = ink
 "A": " ### #   ##   #######   ##   ##   #", "B": "#### #   ##   ##### #   ##   ##### ",
 "C": " ### #   ##    #    #    #   # ### ", "D": "#### #   ##   ##   ##   ##   ##### ",
 "E": "######    #    #### #    #    #####", "F": "######    #    #### #    #    #    ",
 "G": " ### #   ##    # ####   ##   # ####", "H": "#   ##   ##   #######   ##   ##   #",
 "I": " ###   #    #    #    #    #   ### ", "J": "  ###   #    #    #    ##   # ##  ",
 "K": "#   ##  # # #  ##   # #  #  # #   #", "L": "#    #    #    #    #    #    #####",
 "M": "#   ### ### # ##   ##   ##   ##   #", "N": "#   ###  ## # ##  ###   ##   ##   #",
 "O": " ### #   ##   ##   ##   ##   # ### ", "P": "#### #   ##   ##### #    #    #    ",
 "Q": " ### #   ##   ##   ## # ##  #  ## #", "R": "#### #   ##   ##### # #  #  # #   #",
 "S": " #####    #     ###     #    ##### ", "T": "#####  #    #    #    #    #    #  ",
 "U": "#   ##   ##   ##   ##   ##   # ### ", "V": "#   ##   ##   ##   ##   # # #   #  ",
 "W": "#   ##   ##   ## # ## # ## # # # # ", "X": "#   ##   # # #   #   # # #   ##   #",
 "Y": "#   ##   # # #   #    #    #    #  ", "Z": "#####    #   #   #   #   #    #####",
 "0": " ### #   ##  ### # ###  ##   # ### ", "1": "  #   ##    #    #    #    #   ### ",
 "2": " ### #   #    #   #   #   #    #####", "3": "#####   #   #     #    ##   # ### ",
 "4": "   #   ##  # # #  # #####   #    #  ", "5": "######    ####     #    ##   # ### ",
 "6": "  ##  #   #    #### #   ##   # ### ", "7": "#####    #   #   #   #    #    #   ",
 "8": " ### #   ##   # ### #   ##   # ### ", "9": " ### #   ##   # ####    #   #  ##  ",
 " ": " " * 35, ".": " " * 30 + "  #  ", ",": " " * 25 + "  #   #  ", "-": " " * 15 + "#####" + " " * 15,
 "_": " " * 30 + "#####", "+": "       #    #  #####  #    #       ", ":": "     ##   ##        ##   ##      ",
 "/": "    #    #   #   #   #   #    #    ", "%": "##   ##  #   #   #   #   #  ##   ##",
 "(": "   #   #   #    #    #     #     # ", ")": " #     #     #    #    #   #   #   ",
 "=": "          #####     #####          ", "x": "          #   # # #   #   # # #   #",
 ">": " #     #     #     #   #   #   #   ", "|": "  #    #    #    #    #    #    #  ",
}


def text(canvas, s, x, y, scale=3, col=(1, 1, 1)):
    """Draw s at (x, y) = top-left in a top-down canvas (h, w, 3)."""
    for ch in s.upper():
        g = F.get(ch, F[" "])
        for i, c in enumerate(g):
            if c == "#":
                r, k = divmod(i, 5)
                canvas[y + r * scale:y + (r + 1) * scale, x + k * scale:x + (k + 1) * scale] = col
        x += 6 * scale
    return x


def load(path, w, crop=None):
    try:
        img = bpy.data.images.load(path)
    except Exception:
        return None
    iw, ih = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(ih, iw, 4)[::-1, :, :3]   # top-down
    if crop:
        a = a[int(crop[1] * ih):int(crop[3] * ih), int(crop[0] * iw):int(crop[2] * iw)]
        ih, iw = a.shape[:2]
    # 21 Dec 2026: resample to exactly the tile width (nearest), keeping the aspect: half-res and full-res images,
    # cropped or not, come out the same size, and a crop wider than its tile is scaled, not cut off
    h = max(1, round(ih * w / iw))
    ys = np.minimum((np.arange(h) * ih / h).astype(int), ih - 1)
    xs = np.minimum((np.arange(w) * iw / w).astype(int), iw - 1)
    a = a[ys][:, xs]
    return a


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, tw, spec = argv[0], int(argv[1]), json.load(open(argv[2]))
    rows, cols = spec["rows"], spec["cols"]
    crops = spec.get("crops") or [None] * len(cols)     # per column [x0, y0, x1, y1] as shares of the frame
    def tile_h(cr):
        return tw * 16 // 9 if not cr else int(tw * (cr[3] - cr[1]) * 16 / ((cr[2] - cr[0]) * 9))
    th = max(tile_h(cr) for cr in crops)
    lab_w, head_h, pad = 300, 90, 6
    W = lab_w + len(cols) * (tw + pad)
    H = head_h + len(rows) * (th + pad)
    c = np.full((H, W, 3), 0.08, np.float32)
    text(c, spec.get("title", ""), 12, 12, 4)
    for j, name in enumerate(cols):
        text(c, name, lab_w + j * (tw + pad) + 10, 56, 4, (0.5, 0.95, 0.8))
    for i, r in enumerate(rows):
        y = head_h + i * (th + pad)
        words, line, ly = r["label"].split(" "), "", y + 10
        for wd in words:          # wrap the label to the label column
            if len(line) + len(wd) + 1 > 15:
                text(c, line, 10, ly, 3); ly += 26; line = wd
            else:
                line = (line + " " + wd).strip()
        text(c, line, 10, ly, 3)
        for j, p in enumerate(r["images"]):
            x = lab_w + j * (tw + pad)
            a = load(p, tw, crops[j]) if p else None
            if a is None:
                c[y:y + th, x:x + tw] = 0.25
                continue
            h_, w_ = min(th, a.shape[0]), min(tw, a.shape[1])
            c[y:y + h_, x:x + w_] = a[:h_, :w_]
    img = bpy.data.images.new("sheet", W, H, alpha=False)
    rgba = np.concatenate([c[::-1], np.ones((H, W, 1), np.float32)], 2)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = out
    img.file_format = "PNG"
    img.save()
    print("SHEET", out, W, H)


main()
