"""
The v5 checklist (STRATEGY.md "v5 checklist", 28 Nov 2026): run on every v5 / v5_cubes video before
calling it done. Checks what can be checked from the recipe, the code and the finished mp4, and lists
the points that need eyes on the frames (LOOK lines: Claude checks those on the stills/preview).

    <Blender python> scripts/v5_checklist.py recipes/queue/<rec>.json [<video>.mp4]

Without an mp4 (before previews) it checks the recipe only. Writes <video>_files/v5_checklist.txt
when the mp4's files folder exists. Exit code 1 if any check fails.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def gray_frames(mp4):
    """Every frame as a small grey picture (108 x 192), for comparing the loop seam."""
    n = 108 * 192
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]


def main():
    rec_path = sys.argv[1]
    mp4 = sys.argv[2] if len(sys.argv) > 2 else None
    r = json.load(open(rec_path))
    res = []
    add = lambda name, ok, d: res.append(("PASS" if ok else "FAIL", name, d))
    look = lambda name, d: res.append(("LOOK", name, d))
    variant = r.get("variant", "")
    # 11 Dec 2026 (chat Claude 10:40): "+hold" (hold, then collapse; 3 s final freeze) on any variant, and the
    # 26 s test "v7_26s" (rounds 10 / 100 / 1,000 / 10,000, 3 s freeze, no halving round)
    # 12 Dec 2026: "+clean" (no counters) and "+cold" (payoff-first opening) are overlay / opening tests on top
    clean = "+clean" in variant
    variant = variant.replace("+clean", "").replace("+cold", "")
    hold = variant.endswith("+hold")
    variant = variant.replace("+hold", "")
    v26 = variant == "v7_26s"
    # v6 (1 Dec 2026, the "v6 short format test", corrected by David the same day): 35 to 42 s,
    # rounds 1 / 10 / 50 / 250 / 10K as v5, no explosion or slow motion, the 10K holds ~0.3 s and
    # then drops straight down into a heap in ~0.5 s
    v6 = variant in ("v6", "v62_60s", "v7_26s")       # v62_60s: the 60 s test (8 Dec 2026, chat Claude), six rounds
    s60 = variant == "v62_60s"
    add("template v5 / v6", (str(r.get("template", "")).startswith("v5") and variant in ("v5", "v5_cubes"))
        or (r.get("template") == "v6" and v6), f"template {r.get('template')}, variant {variant}")
    rds = r["rounds"]
    want = ([10, 100, 1000, 10000] if v26 else [1, 10, 50, 250, 1000, 10000] if s60 else [1, 10, 50, 250, 10000] if variant in ("v5", "v6")
            else [1, 5, 20, 50, 100])
    add("rounds", [x["cuts"] for x in rds] == want, f"{[x['cuts'] for x in rds]} (want {want})")
    r1 = rds[0]
    if v26:
        add("1. v7_26s: no halving round; first cut within 1 s", (r1.get("lengthwise_s") or 0) <= 1.0,
            f"10-cut round first, lengthwise {r1.get('lengthwise_s')} s")
    else:
        add("1. round 1 halving about 1.5 s, cut in frame 0",
            1.3 <= r1["seconds"] <= (2.1 if s60 else 1.7) and r1.get("cut_in_frame0") and r1.get("release") == "halves",
            f"{r1['seconds']} s, cut_in_frame0 {r1.get('cut_in_frame0')}, release {r1.get('release')}")
    total = sum(x["seconds"] for x in rds) + rds[-1].get("loop_s", 0)
    v62 = v6 and "_about_v62" in r          # v6.2 (6 Dec 2026, chat Claude): 33 to 40 s and the v6.2 settings
    if v62:
        if v26:
            add("length 25-29 s planned (v7_26s)", 25 <= total <= 29, f"{total:.1f} s")
        elif s60:
            add("length 55-60 s planned (v6.2 60 s test)", 55 <= total <= 62.5, f"{total:.1f} s")
        elif hold:
            add("length 31-40 s planned (v6.2 +hold: no loop, 3 s freeze)", 31 <= total <= 40, f"{total:.1f} s")
        else:
            add("length 33-40 s planned (v6.2)", 33 <= total <= 40, f"{total:.1f} s")
        holds = [x.get("hold_s", 0) for x in rds]
        if r.get("freeze_s"):
            add("v6.2: no hold over 1 s before the 3 s final freeze", max(holds[:-1]) <= (1.5 if s60 else 1.0)
                and abs(holds[-1] - r["freeze_s"]) < 0.01 and not rds[-1].get("loop_s"), f"holds {holds} s, freeze {r['freeze_s']} s")
        else:
            add("v6.2: no hold over 1 s (the 60 s test: 1.5 s final hold)", max(holds) <= (1.5 if s60 else 1.0), f"holds {holds} s")
        if hold:
            big = [x for x in rds if x["cuts"] >= 50]
            add("+hold: rounds from 50 cuts hold for 55-60% of their cuts, then one wave",
                all(0.55 <= (x.get("hold_share") or 0) <= 0.6 for x in big), ", ".join(f"{x['cuts']}: {x.get('hold_share')}" for x in big))
        f5 = rds[-1]
        add("v6.2: 10K knife cross strokes only, dust from the first stroke",
            f5.get("order") == "cross_led" and f5.get("follow"), f"order {f5.get('order')}, follow {f5.get('follow')}")
        add("v6.2: 10K knife smear, at least 3x the 250 round", (f5.get("smear", 0) or 0) >= 1.5 and f5.get("stroke_frames") == 1,
            f"smear {f5.get('smear')} strokes a frame, stroke_frames {f5.get('stroke_frames')}")
        add("v6.2: 10K heap in the object's footprint, made of grains", f5.get("heap") == "footprint", f"heap {f5.get('heap')}")
        cube = [x for x in rds if x.get("look", "cubes") in ("cubes", "small_cubes") and x.get("release") != "halves"]
        add("v6.2: cube rounds' lengthwise and flat passes in about the first second",
            all(0 < (x.get("lengthwise_s") or 0) <= 1.2 and (x.get("release") == "rows" or (hold and x.get("hold_share")))
                for x in cube),
            ", ".join(f"{x['cuts']}: {x.get('lengthwise_s')} s, {x.get('release')}" for x in cube))
        look("v6.2: round 1 halves (flat objects slide apart flat; round or tall ones open onto their backs)",
             "the contact sheet frames 9 and 24")
    elif v6:
        add("length 35-42 s planned (v6)", 35 <= total <= 42, f"{total:.1f} s")
        holds = [x.get("hold_s", 0) for x in rds]
        add("v6: no hold over 1 s", max(holds) <= 1.0, f"holds {holds} s")
    else:
        add("length 66-70 s planned", 65.5 <= total <= 70.5, f"{total:.1f} s")
    src = open(os.path.join(HERE, "rounds.py")).read()
    add("2. no stroke flash in the 10K round (code)", '0.0 if ("burst" in rd and fine) else' in src,
        "rounds.py: glow 0 in a v5 fine round" if variant in ("v5", "v6") else "v5_cubes has no fine round")
    look("2. 10K hold: tip and ends matte, no bright band", "the 10K push-in stills / preview")
    # 29 Nov 2026 (David): particles match the object instead of one spray for everything
    pm = r.get("particles")
    if pm is None and r.get("test_number", 99) <= 31:
        add("3a. particles field (juice / crumbs / none)", True, "made before the 29 Nov change: the old full spray")
    else:
        ok = pm in ("juice", "crumbs", "none") and (pm != "juice" or (r.get("flecks") or {}).get("juice"))
        add("3a. particles field (juice / crumbs / none)", ok,
            f"particles {pm!r}" + (", juice colour " + str((r.get('flecks') or {}).get('juice')) if pm == "juice" else "")
            + " (juicy = juice, soft or crumbly food = crumbs, hard or solid = none)")
    # 1 Dec 2026 (chat Claude's notes): from #039 the cut lines open and show the inside colour, so
    # the 50 and 10K rounds never go more than about 6 s without visible change
    if r.get("test_number", 0) >= 39 or v6:
        add("3c. score lines open to the inside colour (from #039)", bool(r.get("score_open")),
            f"score_open {r.get('score_open')!r}")
    look("3d. frame 0 reads as the object at phone size in under 0.5 s; no plain white or blank face to the camera",
         "the frame-0 still")
    if r.get("test_number", 0) >= 44:
        # 3 Dec 2026 (chat Claude, from the data: stayed-to-watch follows how recognisable frame 0 is)
        look("3e. FRAME 0 RULE: identifiable at phone size within 0.3 s; no plain white, grey or brown face toward the "
             "camera; a signature feature visible from outside", "the frame-0 still at 270 px wide, dark and bright")
    look("3b. jiggle and push-in during holds (plus the particles); never more than ~6 s without change"
         + (" (v6: 3 s)" if v6 else ""),
         "push-in and jiggle on for every v5 recipe in code (template v5); check the preview")
    add("4. vertical-only cut marks", not r.get("flat_cut_marks"), f"flat_cut_marks {r.get('flat_cut_marks', False)}")
    if variant in ("v5", "v6", "v62_60s", "v7_26s"):
        r4 = [x for x in rds if x.get("look") in ("cubes", "small_cubes")][-1]      # the last cube round
        add(f"5. {r4['cuts']} round: real physics, crisp cubes",
            r4.get("look") == "small_cubes" and r4.get("visual_cuts") and "restitution" in r4,
            f"look {r4.get('look')}, visual grid {r4.get('visual_cuts')}, restitution {r4.get('restitution')}")
        r5 = rds[-1]
        if v6:
            psrc = open(os.path.join(HERE, "powder_round.py")).read()
            fz = r.get("freeze_s")
            add("6. v6 10K: drops straight down into a heap, no explosion; final hold at most 1 s (or the 3 s freeze)",
                r5.get("finale") == "drop" and r5.get("hold_s", 9) <= (fz + 0.01 if fz else 1.5 if s60 else 1.0) and r5.get("look") == "powder"
                and (r5.get("hold_share") or (6 <= r5.get("burst_delay", 0) <= 12 and 0.3 <= r5.get("burst_s", 0) <= 0.7)),
                f"finale {r5.get('finale')}, shape holds {r5.get('burst_delay')} frames, drop {r5.get('burst_s')} s, hold {r5.get('hold_s')} s")
            add("6b. v6: no slow motion anywhere (code)", "(0, 1.0) if self.fall" in psrc, "powder_round._tau: real time in the drop")
            look("6c. v6 heap: the layer colours in separate bands and patches, not one speckled beige", "the finale still")
        else:
            add("6. 10K explosion, ~0.5 s slow motion, 2-3 s hold",
                r5.get("finale") == "explode" and 2.0 <= r5.get("hold_s", 0) <= 3.0 and r5.get("look") == "powder",
                f"finale {r5.get('finale')}, hold {r5.get('hold_s')} s (slow motion: 15 frames at 0.3x in powder_round.py)")
    else:
        add("5. all readable cubes, no dust", all(x.get("look") in ("cubes", "small_cubes") for x in rds),
            ", ".join(x.get("look", "?") for x in rds))
        add("6. finale hold 2-3 s on the cube heap", 2.0 <= rds[-1].get("hold_s", 0) <= 3.0, f"hold {rds[-1].get('hold_s')} s")
    if r.get("freeze_s"):
        add("7. no loop: the video ends on the 3 s freeze (chat Claude 11 Dec)", not rds[-1].get("loop_s"),
            f"loop {rds[-1].get('loop_s')}, freeze {r['freeze_s']} s")
    elif v6:
        add("7. loop: the drop reversed quickly (~0.6 s) back into frame 0", 0.6 <= rds[-1].get("loop_s", 0) <= 1.2,
            f"loop {rds[-1].get('loop_s')} s (the last 0.33 s is the knife dropping back in)")
    else:
        add("7. loop: reversed finale back into frame 0", rds[-1].get("loop_s", 0) >= 1.5, f"loop {rds[-1].get('loop_s')} s")
    add("8. no requested-by overlay", not r.get("requested_by"), f"requested_by {r.get('requested_by', '(none)')!r}")
    add("tracker labels", r.get("tracker") == [("10K" if c == 10000 else "1K" if c == 1000 else str(c)) for c in want], str(r.get("tracker")))
    import audio_mix as A
    add("9a. audio limiter -1.5 dBTP before encoding", A.CEILING_DBTP <= -1.5, f"CEILING_DBTP {A.CEILING_DBTP}")
    tpl = json.load(open(os.path.join(os.path.dirname(HERE), "recipes", "templates",
                                      "v6_base.json" if v6 else "v5_base.json" if variant == "v5" else "v5_cubes_base.json")))
    own = [k for k in ("board", "knife", "background") if k in r and r[k] != tpl.get(k)]
    for k, label in (("darken", "board tone"), ("darken_backdrop", "background tone")):
        if r.get("lighting", {}).get(k) != tpl.get("lighting", {}).get(k):
            own.append(label)
    add("own element (board, knife or background tone)", bool(own), ", ".join(own) or "none differs from the template")
    if mp4:
        m = A.measure_file(mp4)
        add("9b. mp4 true peak at or under -1 dBTP (after AAC)", m["true_peak"] <= A.DELIVERY_DBTP,
            f"{m['true_peak']} dBTP, sample peak {m['sample_peak']} dBFS")
        add("9c. mp4 loudness", A.MP4_LUFS[0] <= m["lufs"] <= A.MP4_LUFS[1], f"{m['lufs']} LUFS")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                   capture_output=True, text=True).stdout)
        if v26:
            add("mp4 length 25-29 s (v7_26s)", 25.0 <= dur <= 29.0, f"{dur:.2f} s")
        elif s60:
            add("mp4 length 55-62.5 s (v6.2 60 s test)", 55.0 <= dur <= 62.5, f"{dur:.2f} s")
        elif v62 and hold:
            add("mp4 length 31-40 s (v6.2 +hold)", 31.0 <= dur <= 40.0, f"{dur:.2f} s")
        elif v62:
            add("mp4 length 33-40 s (v6.2)", 33.0 <= dur <= 40.0, f"{dur:.2f} s")
        elif v6:
            add("mp4 length 35-42 s (v6)", 35.0 <= dur <= 42.0, f"{dur:.2f} s")
        else:
            add("mp4 length over 60 s", dur > 60.0, f"{dur:.2f} s")
        fr = gray_frames(mp4)
        d = lambda a, b: sum(abs(x - y) for x, y in zip(a, b)) / len(a)
        seam, nxt, prev = d(fr[-1], fr[0]), d(fr[0], fr[1]), d(fr[-2], fr[-1])
        # the knife is moving fast at the seam, so the seam's jump is compared with the normal
        # frame-to-frame motion on either side of it (a visible cut would be a much bigger jump)
        if r.get("freeze_s"):
            look("7b. no loop seam (ends on the freeze); YouTube's own replay jumps to frame 0",
                 f"seam jump {seam:.2f}")
        else:
          add("7b. last frame flows into frame 0 (loop seam)", seam <= 1.5 * max(nxt, prev) + 0.5,
            f"seam jump {seam:.2f}, normal motion {prev:.2f} before and {nxt:.2f} after (grey levels of 255)")
        files = os.path.splitext(mp4)[0] + "_files"
        qc = os.path.join(files, "qc_report.txt")
        if os.path.exists(qc):
            head = open(qc).readline().strip()
            add("qc report", head.endswith("PASS"), head)
        # 9d. sound fix (30 Nov 2026, DECISIONS.md): the chops are the main sound. Round 1 has no
        # crumble or drop, only a soft thud; every collapse sits under its round's chops; the 10K
        # explosion is the one sound allowed near the chops. Videos mixed before 30 Nov have no
        # "v5_mix" in their audio log and are reported, not failed (they stay as they are).
        al = os.path.join(files, "audio_log.json")
        if os.path.exists(al):
            alog = json.load(open(al))
            snd = alog.get("v5_sounds", [])
            if alog.get("v5_mix", 1) < 2:
                res.append(("OLD", "9d. drop sounds under the chops", "mixed before the 30 Nov 2026 sound fix"))
            else:
                r1 = [e["family"] for e in snd if e["round"] == 1]
                loud = [f"r{e['round']} {e['family']} {e['vs_chops_db']:+.1f} dB" for e in snd
                        if e["family"] not in ("explosion_whoomp", "reverse_whoosh", "reverse_crunch")
                        and e.get("vs_chops_db", 0) > -3.0]
                if rds[0]["cuts"] == 1:
                    add("9d. round 1: only the cut and a soft thud", r1 == ["thud"], ", ".join(r1) or "none")
                else:      # v7 (13 Dec 2026): round 1 is the 10-cut round, no halving: chops only, no thud needed
                    add("9d. round 1: no drop sounds (v7: 10-cut round)", all(f == "thud" for f in r1),
                        ", ".join(r1) or "chops only")
                if v6:
                    bad = [e["family"] for e in snd if e["family"] in ("explosion_whoomp", "reverse_whoosh", "reverse_crunch", "whoosh")]
                    add("9e. v6: no booms, whooshes or risers; the powder is a soft sandy pour",
                        not bad and any(e["family"] == "pour_sand" for e in snd), ", ".join(bad) or "pour_sand only")
                add("9d. collapse, rattle and sand at least 3 dB under the chops", not loud,
                    ", ".join(loud) or ", ".join(f"r{e['round']} {e['family']} {e['vs_chops_db']:+.1f}"
                                                for e in snd if e["family"] != "thud"))
    fails = [x for x in res if x[0] == "FAIL"]
    lines = [f"v5 checklist for {os.path.basename(rec_path)}" + (f" / {os.path.basename(mp4)}" if mp4 else "")
             + f": {'FAIL' if fails else 'PASS (plus the LOOK points)'}", ""] + [f"{s:4s}  {n}: {d}" for s, n, d in res]
    print("\n".join(lines))
    if mp4 and os.path.isdir(os.path.splitext(mp4)[0] + "_files"):
        open(os.path.join(os.path.splitext(mp4)[0] + "_files", "v5_checklist.txt"), "w").write("\n".join(lines) + "\n")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
