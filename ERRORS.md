# Errors

Problems we hit and how we fixed them. Newest at the bottom.

| Date | Problem | Fix |
| --- | --- | --- |
| 2026-11-20 | First preview: object small and off-centre, pink looked white, 2 mm gaps invisible | Camera moved closer, lights dimmed (key 14→8 W), layout kept centred, gap raised to 4 mm for the newest cut. |
| 2026-11-20 | Pile planner put slices 1.5 m away | The landing search let a slice jump past the previous one. Fixed by starting the search from the previous slice's position. |
| 2026-11-20 | Render washed out to white after "brighter" lighting | World light and exposure too high; lowered (world 0.6 → 0.25, exposure 0.3 → 0, key light 16 → 9 W). |
| 2026-11-20 | Blade looked black | It was reflecting a near-black lower sky; changed the lower sky to warm mid-tone. |
| 2026-11-20 | Settled pile only showed pink | Only a thin top strip of each leaning slice is visible, which was all pink shell. Fixed with a steeper lean (62°), a thinner shell, and a camera turned more to the front. |

## 21 Nov 2026: qc failed both 1-minute test videos: "frozen" ending
- **What happened:** the last 149 frames (5 s) were identical: the pile had settled and the camera finished its pull-back about 1 s into the reveal, so nothing moved. A still picture looks like a stalled video.
- **Fix:** the camera keeps drifting slowly back (12% farther by the end) through the whole reveal (`produce.py`, recipe key `camera.reveal_drift`). The test #0002 preview passes: longest identical run 0 frames.

## 21 Nov 2026: Collapse force fields seemed to do nothing
- **What happened:** wind and turbulence fields had no effect on the falling cubes, and velocity handed from an animated cube to a physics cube was lost.
- **Fix:** the collapse is simulated in the main scene (fields don't act in a separate scene), field strengths are multiplied by 30 (they act about 30 times weaker than set), and cubes start slightly tilted and loosened so the middle of the stack collapses too.

## 21 Nov 2026: Counter zero looked like "θ"
- **What happened:** Blender's monospaced font draws 0 with a dot inside.
- **Fix:** the counter numbers use Inter, the same font as the labels.

## 21 Nov 2026: powder.py crashed on the Random Value node
- **What happened:** `NodeSocketInt.default_value expected an int type`. The node keeps hidden sockets for every data type, so picking sockets by number (or by name alone) can pick a hidden one.
- **Fix:** `_sock()` picks the visible socket with that name.
