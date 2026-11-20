# Decisions

What we chose and why, so we don't re-argue it later. Newest at the bottom.

| Date | Decision | Why |
| --- | --- | --- |
| 2026-11-20 | Git backs up scripts, recipes, template and notes, but not rendered videos (`output/`, `failed/`) | Videos are large and can always be re-rendered from their recipe. |
| 2026-11-20 | Start production renders at Eevee 16 samples, not the default 64 | Measured 1.45 s vs 4.86 s per frame on our M1, with no visible difference at phone size. Raise it only if we see noise. |
| 2026-11-20 | Stage 1 slicing uses swap-in pieces: for each cut, a ready-made "slice" and "remainder" replace the previous block on the exact cut frame | No seams on uncut parts, nothing calculated during render, and the piece count is exact by construction. |
| 2026-11-20 | Pieces stay centred: the newest cut opens a 4 mm gap, older gaps relax to 1 mm | Keeps the object centred for the fixed camera and the row compact, while each new cut still visibly separates and shows the inside. |
| 2026-11-20 | First prototype object: pink soap bar (rounded box) | Simple solid shape to prove slicing; real objects come in Phase 2. |
