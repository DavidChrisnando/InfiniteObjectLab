"""
Automatic quality checks for the round format (six rounds) (called by rounds.py after export,
while the frame images still exist). Writes qc_report.txt and qc_report.json.

  CUTS     each round has exactly its planned number of cuts, and the knife in the
           scene completes a cut (edge reaches the board, or comes out of the far side
           for horizontal cuts) on exactly the frames in the cut log.
  COUNTER  on every frame the counter shows the cut log's CUTS and CUBES, both start at
           0 in every round, CUBES uses the approximately sign only from 10,000.
  CUBES    rounds made of real pieces: the final CUBES equals the number of real pieces.
  VIDEO    frame count, fps, 1080 x 1920 for full renders, file size; total length
           over 60 s and at most 75 s, only when all six rounds are in the video (24 Nov 2026:
           over 60 s, TikTok Creator Rewards; videos end 1 s after the last cut, about 68 to 69 s).
  FRAMES   no black frames; no frozen run longer than 1 s, except the final hold
           of the powder round (up to 3 s).
  AUDIO    once there are sounds: a cut sound starts on every knife stroke, no clipping,
           average level in range (audio_mix.check).
"""

import bpy
import os
import json
import shutil
import datetime

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _tag_checks(movie, frames_dir, first, last, full):
    """TAG: the @infiniteobjectlab tag (22 Nov 2026).
    1. settings: the finish scene's tag has the right text, font, size, opacity, place and
       lasts the whole video;
    2. pixels: on the first, middle and last frame of the MP4, the tag area is visibly
       different from the rendered frame underneath (the tag is really there), while an
       empty area just below it is not (so it isn't just compression noise)."""
    import math
    import numpy as np
    import finish
    T, out = finish.TAG, []
    fin = bpy.data.scenes.get("Finish")
    strips = fin and fin.sequence_editor and (fin.sequence_editor.strips if hasattr(fin.sequence_editor, "strips")
                                              else fin.sequence_editor.sequences)
    t = strips.get("username_tag") if strips else None
    import finish as _f
    V5_TAG_TOP = _f.V5["tag_top_px"]         # v5 moves the tag down under the round tracker
    if t is None:
        out.append(("TAG settings", fin is None,
                    "not checked: the picture was reused (remix)" if fin is None else "no tag in the video"))
    else:
        k = fin.render.resolution_x / 1080
        gap = 13 / 34 * T["size_px"]
        light = tuple(t.color[:3]) != (1, 1, 1)      # the bright-version dark tag
        problems = [p for p, ok in (
            ("text", t.text == T["text"]),
            ("font", os.path.basename(t.font.filepath) == os.path.basename(T["font"])),
            ("size", abs(t.font_size - T["size_px"] * k) < 0.01),
            # bright TikTok versions (2 Dec 2026): dark warm grey, no shadow (finish.DARK_ON_LIGHT)
            ("opacity", (abs(t.color[3] - T["alpha"]) < 0.01 and tuple(t.color[:3]) == (1, 1, 1))
             or (light and all(abs(a - b) < 0.01 for a, b in zip(t.color, _f.DARK_ON_LIGHT)))),
            ("position", abs(t.location[0] - 0.5) < 1e-6 and any(abs(t.location[1] - (1 - (top - gap) / 1920)) < 1e-6
                                                                for top in (T["top_px"], V5_TAG_TOP))),
            ("shadow", (light and not t.use_shadow) or t.use_shadow and abs(t.shadow_color[3] - T["shadow_alpha"]) < 0.01
             and abs(getattr(t, "shadow_angle", math.radians(90)) - math.radians(90)) < 0.01),
            ("whole video", t.frame_final_start == 1 and t.frame_final_end >= last - first + 2),
        ) if not ok]
        out.append(("TAG settings", not problems,
                    f"{T['text']}, Poppins Medium {T['size_px']} px, " + ("dark grey, no shadow (bright version)" if light else f"white {int(T['alpha'] * 100)}%") + f", top at y={T['top_px']}, "
                    "whole video" if not problems else "wrong: " + ", ".join(problems)))
    if not full:
        out.append(("TAG on screen", True, "not checked: preview size"))
        return out

    def pixels(path):
        im = bpy.data.images.load(path)
        w, h = im.size
        px = np.array(im.pixels[:]).reshape(h, w, 4)[::-1, :, :3] * 255
        bpy.data.images.remove(im)
        return px
    # read frames back from the MP4 in a scene of its own, rendered as a one-frame "animation"
    # (the same way remix.py reads back; reusing the qc scene gave black frames)
    rb = bpy.data.scenes.new("TagReadBack")
    rb.render.fps = 30
    rb.render.resolution_x, rb.render.resolution_y, rb.render.resolution_percentage = 1080, 1920, 100
    rb.view_settings.view_transform = "Standard"          # same colours as the finish scene
    rb.render.use_sequencer = True
    rb.render.image_settings.file_format = "PNG"
    rb.render.image_settings.color_mode = "RGB"
    red = rb.sequence_editor_create()
    (red.strips if hasattr(red, "strips") else red.sequences).new_movie("m", movie.filepath, channel=1, frame_start=1)
    tmp_dir = os.path.join(os.path.dirname(frames_dir), "_tag_check")
    os.makedirs(tmp_dir, exist_ok=True)
    rb.render.filepath = os.path.join(tmp_dir, "m_####")
    rb.render.use_file_extension = True
    n = last - first + 1
    bad = []
    for j in (1, n // 2, n):
        raw = os.path.join(frames_dir, f"f_{first + j - 1:04d}.png")
        if not os.path.isfile(raw):
            bad.append(f"frame {j}: rendered frame missing")
            continue
        rb.frame_start = rb.frame_end = j
        bpy.ops.render.render(animation=True, scene=rb.name)
        got, ref = pixels(os.path.join(tmp_dir, f"m_{j:04d}.png")), pixels(raw)
        if got.shape != ref.shape:
            # a remix: its "rendered" frames are small read-backs of a video that already has
            # the tag, so there is nothing to compare against. The tag was checked when the
            # picture was made (23 Nov 2026: this crashed the remix qc)
            bpy.data.scenes.remove(rb)
            shutil.rmtree(tmp_dir, ignore_errors=True)
            out.append(("TAG on screen", None, "skipped: the picture was reused, the tag was checked when it was made"))
            return out
        d = np.abs(got - ref).mean(2)
        top = T["top_px"]
        if t is not None and abs(t.location[1] - (1 - (V5_TAG_TOP - 13 / 34 * T["size_px"]) / 1920)) < 1e-6:
            top = V5_TAG_TOP                 # v5: the tag sits under the round tracker
        tag_px = int((d[top - 2:top + 42, 360:720] > 12).sum())          # where the tag is
        empty_px = int((d[top + 62:top + 106, 360:720] > 12).sum())      # same size area below it
        # the strip below the tag must stay quiet (not just compression noise), but on the loop's last
        # frame the knife can swing through it, motion-blurred (9 Dec 2026, #066 dark: tag 3,845 px,
        # strip 272 px): allow the strip up to 1/8 of a clearly visible tag
        if tag_px < 1000 or empty_px > max(150, tag_px // 8):
            bad.append(f"frame {j}: {tag_px} changed pixels in the tag area, {empty_px} below it")
    bpy.data.scenes.remove(rb)
    if not bad:
        shutil.rmtree(tmp_dir)   # kept when the check fails, so the frames read back can be looked at
    out.append(("TAG on screen", not bad, "tag visible on the first, middle and last frame of the MP4"
                if not bad else "; ".join(bad)))
    return out


def check(out_dir, rounds, rows, hits, frames_dir, first, last, mp4, full, audio_log=None, whole_video=None,
          knife_problems=None, powder=None):
    import rounds_plan
    res = []

    def add(name, ok, detail):
        res.append((name, bool(ok), detail))

    planned = [c["frame"] for rd in rounds for c in rd["cut_list"]]
    for rd in rounds:
        add(f"CUTS round {rd['round']}", len(rd["cut_list"]) == rd["cuts"],
            f"{len(rd['cut_list'])} cuts planned, target {rd['cuts']}")
    add("CUTS match the knife", hits == planned,
        f"knife completes {len(hits)} cuts, cut log has {len(planned)}"
        + ("; all on the same frames" if hits == planned else ""))
    # the knife never floats above the object and its handle never touches it (checked on
    # every frame of the knife's passes before rendering, rounds.py; 22 Nov 2026)
    if knife_problems is None:
        res.append(("KNIFE position", None, "skipped: the picture was reused, the knife was not re-checked"))
    else:
        add("KNIFE position", not knife_problems, "never floats above the object, handle never touches it, blade and cut point in frame on every cut"
            if not knife_problems else "; ".join(knife_problems))
    # the powder stays where it falls (no end scrape from 24 Nov 2026) (checked before
    # rendering on every frame of the powder rounds, rounds.py; 22 Nov 2026)
    if powder is None:
        if any(rd.get("look") in ("grains", "fine", "powder") for rd in rounds):
            res.append(("POWDER stays where it falls", None, "skipped: the picture was reused, the powder was not re-checked"))
    elif powder["checked"]:
        add("POWDER stays where it falls", not powder["problems"],
            "only grows where it lands and never moves after that" if not powder["problems"]
            else "; ".join(powder["problems"]))
    wrong = []
    for row in rows[first - 1:last]:
        rd = next(r for r in rounds if r["round"] == row["round"])
        kc = sum(1 for h in hits if rd["start"] <= h <= row["frame"])
        if rd.get("loop_start") and row["frame"] >= rd["loop_start"]:
            kc = 0                      # v5 loop: the object reassembles, CUTS is back to 0 (as on frame 1)
        _, cubes = rounds_plan.counts_at(rd, row["frame"])
        if (row["cuts"], row["cubes"]) != (kc, cubes) or row["cubes_text"] != rounds_plan.cubes_text(cubes):
            wrong.append(row["frame"])
    add("COUNTER every frame", not wrong,
        f"CUTS and CUBES match the knife and the cut log on all {last - first + 1} frames"
        if not wrong else f"{len(wrong)} frames wrong, first: frame {wrong[0]}")
    starts = [rows[rd["start"] - 1] for rd in rounds if first <= rd["start"] <= last]
    add("COUNTER resets", all(s["cuts"] == 0 and s["cubes"] == 0 for s in starts),
        f"{len(starts)} round starts show CUTS 0 and CUBES 0")
    for rd in rounds:
        if "real_pieces" in rd:
            add(f"CUBES round {rd['round']}", rd["cubes_final"] == rd["real_pieces"],
                f"counter ends at {rd['cubes_final']:,}; {rd['real_pieces']:,} real cubes on screen")

    sc = bpy.data.scenes.new("QC")
    ed = sc.sequence_editor_create()
    st = (ed.strips if hasattr(ed, "strips") else ed.sequences).new_movie("m", mp4, channel=1, frame_start=1)
    w, h = st.elements[0].orig_width, st.elements[0].orig_height
    add("VIDEO frames", st.frame_final_duration == last - first + 1,
        f"{st.frame_final_duration} frames in the MP4, {last - first + 1} rendered")
    add("VIDEO fps", abs(st.fps - 30) < 0.01, f"{st.fps:.2f} fps")
    if full:
        add("VIDEO size", (w, h) == (1080, 1920), f"{w} x {h}")
    mb = os.path.getsize(mp4) / 1e6
    add("VIDEO file size", mb < 250, f"{mb:.0f} MB")
    if whole_video is None:
        whole_video = len(rounds) == 6
    if whole_video and (first, last) == (1, rounds[-1]["end"]):
        secs = (last - first + 1) / 30
        # six rounds (10 to 1,000 cuts), no end scrape (24 Nov 2026): about 68 to 69 s, always over 60 s
        if rounds[-1].get("finale") == "drop" and rounds[-1].get("order") == "cross_led" and len(rounds) == 4:
            # the 26 s test v7_26s (11 Dec 2026, chat Claude 10:40): four rounds with the 3 s freeze, 26 to 28 s
            add("VIDEO length", 25 <= secs <= 29, f"{secs:.1f} s (v7_26s: 25 to 29 s)")
        elif (rounds[-1].get("finale") == "drop" and rounds[-1].get("order") == "cross_led" and len(rounds) == 5
              and not rounds[-1].get("loop_start")):
            # v6.2 "+hold" (11 Dec 2026): no loop, a 3 s final freeze
            add("VIDEO length", 31 <= secs <= 40, f"{secs:.1f} s (v6.2 +hold: 31 to 40 s)")
        elif rounds[-1].get("finale") == "drop" and rounds[-1].get("order") == "cross_led" and len(rounds) == 6:
            # the v6.2 60 s test (8 Dec 2026, chat Claude's 20:15 note): six rounds, 55 to 60 s
            add("VIDEO length", 55 <= secs <= (62.5 if not rounds[-1].get("loop_start") else 60),
                f"{secs:.1f} s (v6.2 60 s test: 55 to 60 s; +hold up to 62.5 s)")
        elif rounds[-1].get("finale") == "drop" and rounds[-1].get("order") == "cross_led":
            # v6.2 (6 Dec 2026, chat Claude's review in CHAT_NOTES.md): 33 to 40 s
            add("VIDEO length", 33 <= secs <= 40, f"{secs:.1f} s (v6.2: 33 to 40 s)")
        elif rounds[-1].get("finale") == "drop":
            # v6 short format test, corrected (1 Dec 2026, David): 35 to 42 s
            add("VIDEO length", 35 <= secs <= 42, f"{secs:.1f} s (v6: 35 to 42 s)")
        elif rounds[-1].get("finale") == "pour":
            # the first v6 (1 Dec 2026, replaced): 32 to 38 s
            add("VIDEO length", 32 <= secs <= 38, f"{secs:.1f} s (first v6: 32 to 38 s)")
        else:
            add("VIDEO length", 60 < secs <= 75, f"{secs:.1f} s (needs over 60 s, at most 75)")
    else:
        res.append(("VIDEO length", True, f"not checked: test of rounds {[r['round'] for r in rounds]} only"))

    res += _tag_checks(st, frames_dir, first, last, full)

    pngs = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    black, runs, run, prev = [], [], 0, None
    for nm in pngs:
        im = bpy.data.images.load(os.path.join(frames_dir, nm))
        im.scale(54, 96)
        px = list(im.pixels)
        bpy.data.images.remove(im)
        if sum(px[i] for i in range(0, len(px), 4)) / (len(px) / 4) < 0.02:
            black.append(nm)
        if prev is not None and max(abs(a - b) for a, b in zip(px, prev)) < 1e-4:
            run += 1
        else:
            if run:
                runs.append((run, nm))
            run = 0
        prev = px
    if run:
        runs.append((run, "end"))
    end_hold = int(3 * 30) if rounds[-1].get("look") == "powder" else 30
    longest = max([r for r, _ in runs[:-1]] + [0])
    last_run = runs[-1][0] if runs and runs[-1][1] == "end" else 0
    add("FRAMES not black", pngs and not black, f"{len(pngs)} frames checked")
    add("FRAMES not frozen", longest < 30 and last_run < end_hold,
        f"longest still run {longest} frames; still at the end {last_run} frames")
    import audio_mix
    res += audio_mix.check(audio_log, [rd for rd in rounds if rd["start"] <= last and rd["end"] >= first], mp4,
                           window=(first, last))

    # ok is True (pass), False (fail) or None (skipped: not checked this time, never a failure)
    res = [(n, None if ok is None else bool(ok), str(d)) for n, ok, d in res]   # numpy bools -> plain, for JSON
    passed = all(ok is not False for _, ok, _ in res)
    label = {True: "PASS", False: "FAIL", None: "SKIP"}
    lines = [f"QC report for {os.path.basename(out_dir)}: {'PASS' if passed else 'FAIL'}", ""]
    lines += [f"{label[ok]}  {n}: {d}" for n, ok, d in res]
    text = "\n".join(lines)
    print(text, flush=True)
    open(os.path.join(out_dir, "qc_report.txt"), "w").write(text + "\n")
    json.dump({"passed": passed, "checks": [{"name": n, "passed": ok, "detail": d} for n, ok, d in res]},
              open(os.path.join(out_dir, "qc_report.json"), "w"), indent=2)
    if full and not passed:
        stem = f"{datetime.date.today().isoformat()}_{os.path.splitext(os.path.basename(mp4))[0]}"
        shutil.copy(mp4, os.path.join(PROJECT, "failed", stem + ".mp4"))
        open(os.path.join(PROJECT, "failed", stem + "_WHY.txt"), "w").write(text + "\n")
    return {"passed": passed}
