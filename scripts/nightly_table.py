"""The readiness table at the top of output/NIGHTLY.md (David, 8 Dec 2026): one row per posting day from
today on, with the object, whether its dark and bright videos are ready (v6.2 preferred, else v6), and how
many days of videos are ready in a row from tomorrow.
    python3 scripts/nightly_table.py            -> rewrites the block between the NIGHTLY TABLE markers
Read from POSTING.md's main-post calendar (the "#NNN" in each row) and the files in output/."""
import datetime as dt
import glob
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = re.compile(r"^\| (Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d+) (Nov|Dec|Jan) \| (.*)")
MON = {"Nov": 11, "Dec": 12, "Jan": 1}


def find(num, suf):
    """the newest finished video for object num: v6.2 first, then v6 (suf "" or "_bright")."""
    for ver in ("v62", "v6"):
        hits = sorted(glob.glob(f"{P}/output/20*/{num}_*_1_vs_10000_cuts_{ver}{suf}.mp4"))
        if hits:
            return ver, os.path.relpath(hits[-1], P)
    return None, None


def rows(today):
    lines = open(f"{P}/POSTING.md").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("| Sun 29 Nov |") and "#028" in l)
    out = []
    for l in lines[start:]:
        m = DATE.match(l)
        if not m:
            break
        d = dt.date(2027 if m.group(3) == "Jan" else 2026, MON[m.group(3)], int(m.group(2)))
        if d < today:
            continue
        main = m.group(4).split(" | ")[0]
        n = re.search(r"#(\d{3}) ([^*`(]+?)(?: v6(?:\.2)?)?(?:\*\*| \(|:)", main)
        out.append((d, n.group(1) if n else "?", n.group(2).strip() if n else "?"))
    return out


def table(today=None):
    today = today or dt.date.today()
    rs = rows(today)
    lines = ["| Date | Object | Dark ready | Bright ready |", "| --- | --- | --- | --- |"]
    streak, counting = 0, True
    for d, num, name in rs:
        dv, _ = find(num, "")
        bv, _ = find(num, "_bright")
        show = lambda v: {"v62": "yes, v6.2", "v6": "yes, v6 (v6.2 not yet)", None: "**no**"}[v]
        lines.append(f"| {d.strftime('%a')} {d.day} {d.strftime('%b')} | #{num} {name} | {show(dv)} | {show(bv)} |")
        if d > today and counting:
            if dv and bv:
                streak += 1
            else:
                counting = False
    v62 = 0
    for d, num, name in rs:
        if d > today and find(num, "")[0] == "v62" and find(num, "_bright")[0] == "v62":
            v62 += 1
        elif d > today:
            break
    total = sum(1 for d, num, _ in rs if d > today and find(num, "")[0] and find(num, "_bright")[0])
    head = (f"**Days of videos ready from tomorrow: {streak} in a row** (dark and bright both finished, any version; "
            f"in v6.2: {v62} in a row). Days with both ready in all: {total} of {sum(1 for r in rs if r[0] > today)}.")
    return head + "\n\n" + "\n".join(lines)


if __name__ == "__main__":
    p = f"{P}/output/NIGHTLY.md"
    s = open(p).read()
    a, b = "<!-- NIGHTLY TABLE START -->", "<!-- NIGHTLY TABLE END -->"
    block = f"{a}\n## Ready to post ({dt.datetime.now():%a %-d %b %H:%M})\n\n{table()}\n{b}"
    if a in s:
        s = s[:s.index(a)] + block + s[s.index(b) + len(b):]
    else:
        first, _, rest = s.partition("\n")
        s = first + "\n\n" + block + "\n" + rest
    open(p, "w").write(s)
    print(table())
