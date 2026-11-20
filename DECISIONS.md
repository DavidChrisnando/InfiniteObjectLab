# Decisions

What we chose and why, so we don't re-argue it later. Newest at the bottom.

| Date | Decision | Why |
| --- | --- | --- |
| 2026-11-20 | Git backs up scripts, recipes, template and notes, but not rendered videos (`output/`, `failed/`) | Videos are large and can always be re-rendered from their recipe. |
| 2026-11-20 | Start production renders at Eevee 16 samples, not the default 64 | Measured 1.45 s vs 4.86 s per frame on our M1, with no visible difference at phone size. Raise it only if we see noise. |
