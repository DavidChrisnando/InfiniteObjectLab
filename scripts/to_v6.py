"""
v5 recipe -> v6 recipe (1 Dec 2026, chat Claude's notes: the "v6 short format test").

    python3 scripts/to_v6.py recipes/queue/033_scotch_egg_v5.json      -> recipes/queue/033_scotch_egg_v6.json
    python3 scripts/to_v6.py --refresh recipes/queue/039_gummy_bear_v6.json   (a v6 recipe: new rounds, same object)

Keeps everything that belongs to the object (shape, materials, camera, lighting, board, particles,
flecks, its own round settings such as the television's halves lean) and takes the rounds' timing,
cuts, tracker, finale and loop from recipes/templates/v6_base.json. The v5 recipe is not changed.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = {"cuts", "seconds", "collapse_s", "hold_s", "burst_s", "burst_delay", "finale", "loop_s", "look",
          "visual_cuts", "_about", "split", "cut_in_frame0", "release"}


def main():
    refresh = "--refresh" in sys.argv
    src = [a for a in sys.argv[1:] if a != "--refresh"][0]
    v5 = json.load(open(src))
    tpl = json.load(open(os.path.join(os.path.dirname(HERE), "recipes", "templates", "v6_base.json")))
    out = dict(v5)
    for k in ("template", "variant", "tracker", "score_open"):
        out[k] = tpl[k]
    rounds = []
    for i, t in enumerate(tpl["rounds"]):
        own = {k: v for k, v in v5["rounds"][i].items() if k not in TIMING and k not in ("crunch",)} \
            if i < len(v5["rounds"]) else {}
        if v5["rounds"][min(i, len(v5["rounds"]) - 1)].get("crunch"):
            own["crunch"] = True
        if i == 4:
            own = {k: v for k, v in own.items() if k in ("crunch", "static_hiss")}
        r = dict(t)
        r.update(own)
        if i == 0 and "split" in v5["rounds"][0]:
            r["split"] = v5["rounds"][0]["split"]
        rounds.append(r)
    out["rounds"] = rounds
    if isinstance(v5.get("score_open"), dict):
        out["score_open"] = v5["score_open"]
    # v6 heaps: the layer colours in big patches and bands, not one speckled beige
    pl = dict(out["material"].get("powder_look", {}))
    pl.update({k: v for k, v in tpl.get("powder_look_v6", {}).items() if not k.startswith("_")})
    out["material"]["powder_look"] = pl
    out["_about_v6"] = ("v6 short format test (1 Dec 2026, corrected by David): " + ("refreshed" if refresh else "made from " + os.path.basename(src))
                        + " by scripts/to_v6.py; rounds, tracker, finale, loop and heap colouring from recipes/templates/v6_base.json")
    out.pop("_preview_note", None)
    dst = src if refresh else src.replace("_v5.json", "_v6.json")
    if dst == src and not refresh:
        raise SystemExit("to_v6: the source name must end in _v5.json (or use --refresh on a v6 recipe)")
    json.dump(out, open(dst, "w"), indent=4, ensure_ascii=False)
    print(dst, sum(r["seconds"] for r in rounds) + rounds[-1].get("loop_s", 0), "s")


if __name__ == "__main__":
    main()
