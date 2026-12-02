"""
Mark a finished TikTok bright v6 option in POSTING.md's bright table (2 Dec 2026).
    python3 scripts/post_bright.py <num e.g. 031> <status text>
"""
import os, sys
num, status = sys.argv[1], sys.argv[2]
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "POSTING.md")
L = open(p).read().split("\n")
a = L.index("<!-- BRIGHT TABLE START -->"); b = L.index("<!-- BRIGHT TABLE END -->")
hit = [k for k in range(a, b) if L[k].startswith(f"| ") and f" | {num} | " in L[k]]
if len(hit) != 1: raise SystemExit(f"post_bright: no single row for {num}")
c = L[hit[0]].split(" | "); c[3] = status + " |"; L[hit[0]] = " | ".join(c[:4])
open(p, "w").write("\n".join(L)); print(L[hit[0]])
