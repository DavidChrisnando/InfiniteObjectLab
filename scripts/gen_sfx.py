"""
Makes the v5 collapse sounds with ElevenLabs sound effects (28 Nov 2026, STRATEGY.md part 1.5).
The key comes from the ELEVENLABS_API_KEY environment variable; it is never printed or saved.

    python3 scripts/gen_sfx.py            (writes library/sounds/v5/*.mp3, skips files that exist)

Families (one is placed per round by audio_mix.py, v5 only):
    collapse_chunks   round 1 (the halves) and 10 cuts: a few big pieces tumbling onto wood
    collapse_cubes    50 cuts: a burst of small cubes tumbling onto wood
    collapse_fine     250 cuts: fine crumbs pouring, a dry crumble
    slump_sand        10,000 cuts: kinetic sand slumping and flowing, soft
    reverse_crunch    the loop: made from slump_sand played backwards (ffmpeg), quiet
"""
import json
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "library", "sounds", "v5")

PROMPTS = {
    "collapse_chunks": ("Two to six chunky pieces of fresh fruit toppling over and landing on a wooden "
                        "cutting board, soft dull thuds, close-up ASMR, dry, no music, no voice", 1.2),
    "collapse_cubes": ("A small pile of diced fruit cubes collapsing and tumbling onto a wooden cutting board, "
                       "quick soft clattering burst that settles, close-up ASMR, dry, no music", 1.4),
    "collapse_fine": ("Finely diced crumbs collapsing and pouring onto a wooden board, a short dry crumbly "
                      "crunch and patter, close-up ASMR, no music", 1.4),
    "slump_sand": ("Kinetic sand slowly slumping and flowing into a heap, soft crumbly hiss and gentle "
                   "crunch, close-up ASMR, very satisfying, no music", 2.4),
    # review 3 (28 Nov 2026)
    "settle_rattle": ("Small diced fruit cubes settling on a wooden cutting board after a fall, light soft rattle "
                      "and tiny taps fading out, close-up ASMR, dry, no music", 2.0),
    "explosion_whoomp": ("A deep soft whoomp of a burst of fine powder exploding outward, low airy thump, "
                         "close-up, no music, no voice", 1.5),
    "sand_fall": ("Fine dry sand raining down and pattering onto a pile on a wooden board, soft hiss "
                  "settling to a gentle trickle, close-up ASMR, no music", 3.5),
    "whoosh": ("A smooth soft whoosh rising and gathering, airy, short, clean, no music", 2.0),
}
TAKES = 3


def generate(text, seconds, path):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SystemExit("gen_sfx: ELEVENLABS_API_KEY is not set in this shell. Run it from a normal "
                         "Terminal window (where your key is set), or ask Claude to run it with zsh -ic.")
    body = json.dumps({"text": text, "duration_seconds": seconds, "prompt_influence": 0.6}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    with open(path, "wb") as fh:
        fh.write(data)


def main():
    os.makedirs(OUT, exist_ok=True)
    for fam, (text, secs) in PROMPTS.items():
        for t in range(1, TAKES + 1):
            p = os.path.join(OUT, f"{fam}_{t:02d}.mp3")
            if os.path.exists(p):
                continue
            try:
                generate(text, secs, p)
                print(f"gen_sfx: {os.path.basename(p)}", flush=True)
            except Exception as e:                       # never prints the key: only the error type
                print(f"gen_sfx: {os.path.basename(p)} failed ({type(e).__name__}: {getattr(e, 'code', '')})",
                      file=sys.stderr, flush=True)
    for t in range(1, TAKES + 1):                         # the rewind's reverse whoosh
        src = os.path.join(OUT, f"whoosh_{t:02d}.mp3")
        dst = os.path.join(OUT, f"reverse_whoosh_{t:02d}.wav")
        if os.path.exists(src) and not os.path.exists(dst):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "areverse", dst], check=True)
            print(f"gen_sfx: {os.path.basename(dst)}", flush=True)
    for t in range(1, TAKES + 1):                         # the loop's reverse crunch
        src = os.path.join(OUT, f"slump_sand_{t:02d}.mp3")
        dst = os.path.join(OUT, f"reverse_crunch_{t:02d}.wav")
        if os.path.exists(src) and not os.path.exists(dst):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "areverse,volume=0.6", dst], check=True)
            print(f"gen_sfx: {os.path.basename(dst)}", flush=True)


if __name__ == "__main__":
    main()
