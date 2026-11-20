# Decisions

What we chose and why, so we don't re-argue it later. Newest at the bottom.

| Date | Decision | Why |
| --- | --- | --- |
| 2026-11-20 | Git backs up scripts, recipes, template and notes, but not rendered videos (`output/`, `failed/`) | Videos are large and can always be re-rendered from their recipe. |
| 2026-11-20 | Start production renders at Eevee 16 samples, not the default 64 | Measured 1.45 s vs 4.86 s per frame on our M1, with no visible difference at phone size. Raise it only if we see noise. |
| 2026-11-20 | Stage 1 slicing uses swap-in pieces: for each cut, a ready-made "slice" and "remainder" replace the previous block on the exact cut frame | No seams on uncut parts, nothing calculated during render, and the piece count is exact by construction. |
| 2026-11-20 | Pieces stay centred: the newest cut opens a 4 mm gap, older gaps relax to 1 mm | Keeps the object centred for the fixed camera and the row compact, while each new cut still visibly separates and shows the inside. |
| 2026-11-20 | First prototype object: pink soap bar (rounded box) | Simple solid shape to prove slicing; real objects come in Phase 2. |
| 2026-11-20 | Production renders at Eevee **32 samples** (replaces 16) | With reflections (ray tracing) on, 16 samples left slight grain on glossy surfaces; 32 is close to 64 at about half the time (4.5 s vs 8.4 s per frame). 5 videos still fit overnight (~3.75 h). |
| 2026-11-20 | Slices tip over into a planned pile instead of sliding apart | Your feedback: sliding slices looked like grooves on an eraser. Landing spots are calculated in advance (no physics), so it's repeatable and checked for overlaps. |
| 2026-11-20 | Camera: tight opening, then one slow orbit and pull-back to the finished pile | The pile is about twice as wide as the bar; one planned move keeps both the opening and the payoff well framed (allowed by the brief: "one slow planned move per video"). |
| 2026-11-20 | Inside layers run the full length of the object by default | So even the first slow cuts off the end reveal every layer. |
