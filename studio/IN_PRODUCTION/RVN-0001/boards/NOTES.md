# RVN-0001 round 10b: C lawn flicker (QA v4 B1), cause and fix

**Cause: the hydrangea scatter was not the same in every Blender process.** It was not sampling noise.
- Within one process, the scene is static. I hashed every object's evaluated geometry and instance transforms at f20/f21/f22; only the camera and sun change.
- Between processes, the five hydrangea sprig balls (geometry nodes "Distribute Points on Faces" on a bmesh UV sphere) came out different: 124-155 sprigs per ball depending on the process.
- Two causes, both verified by hashing:
  - bmesh builds the UV sphere with a different polygon/loop order in every process (same vertex positions).
  - The quad triangulation of that sphere is not reproducible either.
- Every frame rendered in its own process (farm tasks, or still renders) therefore got different hydrangeas, and their dappled shadows on the lawn jumped from frame to frame. More samples or better denoising cannot fix that.
- Proof: the same frame (f20) with the same seed in two processes differs by MAD 0.78 on the blurred lawn crop.
  - With the sprigs hidden: 0.21.
  - At 128 spp with adaptive sampling and denoising off: still 1.1.

**Fix (`sprig_cover`):** the scatter is now computed in Python/numpy with a fixed seed.
- The polygons are first put in a canonical order (each starts at its lowest vertex index, then sorted) and triangulated by a fixed fan split. Then area-weighted points, variant, size, tilt and spin are drawn.
- The results are stored as a point mesh (attributes `var` / `scl` / `rot`). Geometry nodes now only instance sprigs on those points; there is no random node left in the tree.
- Same density, size, tilt and spin ranges as round 9, so the look is the same: hedges about 4.4-4.5 k sprigs each, hydrangeas 141 each.
- Verified: all 269 evaluated objects are bit-identical across 3 separate processes at f20, f21 and f22. Within a process, only the camera and sun change between frames.

**Flicker metric:** mean absolute difference between consecutive frames, 9-px-blurred lawn crop (x 540-1080, y 800-1300 at 1080×1920). Rendered at 540×960, 32 spp, every frame in its own process:

| Version | f20→21 | f21→22 | f22→23 |
|---|---|---|---|
| Round 9 code (before) | 1.35 | 1.57 | 1.18 |
| **Fixed** | **0.62** | **0.62** | **0.62** |
| Round 8 C (reference) | 0.55 | 0.51 | 0.55 |
| Coordinator's /tmp/fC3 (1080, 112 spp) | 1.13 | 1.32 | 1.32 |

The remaining 0.62 is smooth: it comes from the camera move and the sun sweep. C needs a full re-render.

---

# RVN-0001 round 10 (QA v4 = 88): shot A pull-back landing, splice f53-75

Only the camera re-timing in shot A changed (`a_pull_landing`, `A_LAND`). Nothing else changed. The render flags and the C lawn saturation from commit 00e0bff are untouched.

**What changed.** The r7 pull-back braked hard at the end: deceleration grew to 12.5 mm/frame² and dropped to 0 within f63-65. Now, from f52, the deceleration builds smoothly (cosine, continuous with the old value at f52) to a peak of 9.8 mm/f² at f58-59. It then fades out over 11 frames (f59 → f70) into the unchanged 1.7 mm/f drift.
- The camera path is the same. Only the timing along it changed for f53-69.
- Location, aim, lens, focus distance and f-stop all follow the same path parameter as before.

**Splice check (camera dumped per frame and per quarter-frame, before vs after):**
- Integer frames f1-52 and f70-146 are IDENTICAL: 0.000 mm, 0.000°, lens / focus / f-stop 0.
- Integer frames that differ: **f53-69** only. f70-75 come out identical as well, so the coordinator's re-render range f53-75 covers it with margin.
- Motion-blur subframes just outside the range (the Bezier handle at f52 sees the new key at f53):
  - 51.75: 0.002 mm
  - 52.25: 0.006 mm, 0.00001°, lens 0.0002 mm
  - 75.75 / 76.25 / 76.75: 0
  - All are within the 0.01 mm / 0.001° limit.
- **Re-render f53-75 (minimum f53-69) and splice.**

**Camera location speed per frame (mm/frame) and its change per frame, before → after:**

| Step | Speed before | Speed after | Δ before | Δ after |
|---|---|---|---|---|
| f43→44 | 107.9 | 107.9 | +4.6 | +4.6 |
| f44→45 | 111.4 | 111.4 | +3.5 | +3.5 |
| f45→46 | 113.8 | 113.8 | +2.4 | +2.4 |
| f46→47 | 115.2 | 115.2 | +1.4 | +1.4 |
| f47→48 | 115.7 | 115.7 | +0.5 | +0.5 |
| f48→49 | 115.2 | 115.2 | -0.5 | -0.5 |
| f49→50 | 113.8 | 113.8 | -1.4 | -1.4 |
| f50→51 | 111.5 | 111.5 | -2.3 | -2.3 |
| f51→52 | 108.4 | 108.4 | -3.2 | -3.2 |
| f52→53 | 104.4 | 104.5 | -4.0 | -3.9 |
| f53→54 | 99.5 | 99.8 | -4.8 | -4.6 |
| f54→55 | 93.9 | 93.8 | -5.7 | -6.0 |
| f55→56 | 87.4 | 86.1 | -6.5 | -7.8 |
| f56→57 | 80.2 | 76.9 | -7.3 | -9.1 |
| f57→58 | 72.1 | 67.2 | -8.0 | -9.7 |
| f58→59 | 63.3 | 57.4 | -8.8 | -9.8 |
| f59→60 | 53.8 | 47.8 | -9.6 | -9.6 |
| f60→61 | 43.5 | 38.5 | -10.3 | -9.2 |
| f61→62 | 32.5 | 30.1 | -11.0 | -8.5 |
| f62→63 | 20.7 | 22.5 | -11.8 | -7.5 |
| f63→64 | 8.2 | 16.1 | -12.5 | -6.4 |
| f64→65 | 1.7 | 11.0 | -6.5 | -5.1 |
| f65→66 | 1.7 | 7.1 | -0.0 | -3.9 |
| f66→67 | 1.7 | 4.5 | -0.0 | -2.7 |
| f67→68 | 1.7 | 2.8 | +0.0 | -1.6 |
| f68→69 | 1.7 | 2.0 | +0.0 | -0.8 |
| f69→70 | 1.7 | 1.8 | -0.0 | -0.3 |
| f70→71 | 1.7 | 1.7 | +0.0 | -0.0 |
| f71→72 | 1.7 | 1.7 | -0.0 | -0.0 |
| f72→73 | 1.7 | 1.7 | +0.0 | +0.0 |
| f73→74 | 1.7 | 1.7 | -0.0 | -0.0 |
| f74→75 | 1.7 | 1.7 | +0.0 | +0.0 |
| f75→76 | 1.7 | 1.7 | -0.0 | -0.0 |
| f76→77 | 1.7 | 1.7 | -0.0 | -0.0 |
| f77→78 | 1.7 | 1.7 | +0.0 | +0.0 |
| f78→79 | 1.7 | 1.7 | +0.0 | +0.0 |
| f79→80 | 1.7 | 1.7 | -0.0 | -0.0 |

Rotation (deg/frame) f52-72: before it reaches 0.001 at f64; after it fades out smoothly, 0.015 / 0.011 / 0.007 / 0.005 / 0.003 / 0.002 from f62 to f67. Lens: 28.0 mm is reached at f66 instead of f64.

Preview: `/tmp/prev/A_r10_lowres.mp4` (f40-90, 270×480, 8 spp, 30 fps).

---

# RVN-0001 round 9 (final QA v3 = 87): C lawn/hedge, F rings, A windows

C, F and A need a full re-render. Timing, cameras, framing and everything else in them are unchanged. B, D, E and G are not touched: no change in their code paths.

## Shot C (f1-190): lawn and hedge
- **Hedges (both lines) and the five hydrangeas** are now built from scanned CC0 leaf sprigs (Poly Haven `shrub_04`, already in `assets.txt`).
  - The model's 4 sprigs are split into separate objects.
  - Geometry nodes scatter them over a dark inner core: about 125 sprigs/m² on the hedges, 170/m² on the hydrangeas.
  - Each sprig grows along the surface normal with a random tilt (±30°), spin, variant and size (0.9-1.5×).
  - The scan's pale sage green is shifted to a fresh hedge green, with ±12 % colour variation per sprig.
  - The diamond leaf cards are gone from C. Hydrangea flower heads are kept as before.
- **Lawn variation:**
  - large lusher/darker patches and drier yellower patches, plus small blue-green clover patches;
  - a worn, thinner band with soil showing along the gravel edge, of irregular width;
  - blade density and height vary in soft patches (about 2-8 cm, longer lusher grass vs short thin grass);
  - the worn band has fewer, shorter, partly dry blades.
- **Soft irregular edges:**
  - a few blades creep 2-6 cm over the gravel edge, standing on the gravel;
  - bark-mulch beds have wavy edges: a strip at the hedge bases and an irregular ring around each hydrangea;
  - no blades grow in the beds.
- Boards: `C_f060`, `C_f160`. 100 % crop of hedge and lawn edge: `C_f060_crop_hedge_lawn_1080.jpg` (f60 at 1080×1920, x 380-1080, y 380-1280).

## Shot F (f1-220): pressure-sample rings
- The rings are no longer a regular target. They use the same fold-free recipe as A's hero end (round 8):
  - The ring centre (pith) is moved 6 mm off the core centre toward the +x/-y edge.
  - Rings are 25 % narrower on that side (eccentric growth).
  - An angle-only offset of ±1.5 mm (≤ 0.1 mm/°), about ±0.5 mm fine irregularity, and year-to-year width variation.
  - Rings grow strictly outward, so they cannot fold or cross.
- **Treatment zones are unchanged:** green sapwood, clean core and the dip rim. Their masks use the core distance, not the ring phase.
- The dip sample is unchanged.
- **tags_F.json:** re-ran `--tags`. The new output equals `studio/IN_PRODUCTION/RVN-0001/tags_F.json` exactly (max difference 0.0 px).
- Boards: `F_f001`, `F_f120`, `F_f220`. 100 % crop of the pressure-sample top face: `F_f120_crop_press_top_1080.jpg` (f120 at 1080×1920, x 20-420, y 800-1100).

## Shot A (f1-146): warehouse windows (visible f57-146)
- **Black corner squares fixed.** Each surround is now ONE closed mesh with mitred corners, replacing 4 overlapping boxes. The window frame inside the opening is one mitred ring.
- **Glass:** glossy (reflectance about 8 %, roughness 0.05) and lighter. Its colour shows a light roller blind half down, with faint slats, over a dim room tone. This is in the glass material itself; there is no geometry in front of the glass.
- The annexe windows are built the same way.
- Rings, crack and camera are untouched.
- Board: `A_f120`. 100 % crop of the windows: `A_f120_crop_windows_1080.jpg` (f120 at 1080×1920, x 200-620, y 220-440).

---

# RVN-0001 round 8 (final QA v2 = 85): shot A only

Crack timing, camera, framing (crack band y 670-1141) and everything else are unchanged from round 7. Shot A needs a full re-render (f1-146): the end face changes f1-~45, and the left horizon changes f110-146.

- **B1 rings fixed (no folds possible).** The end-grain ring phase is rebuilt so that it always grows strictly with the radius at every angle. Rings are closed curves around the pith: they cannot cross, fold, overhang or make Z-steps anywhere on the face.
  - Removed: the ±7 mm 3D-noise distortion that caused the marble look, the inherited ±10 mm / ±0.7 mm noise on the ring radius, and the old per-ring width noise (which also folded at large radii).
  - Kept: eccentric growth (rings about 20 % wider on one side).
  - Low-frequency offset is now ±1.5 mm (measured -1.39 to +1.49 mm). It depends on angle only, with a maximum gradient of 0.08 mm/° (limit was 0.3), and fades in from the pith so the centre rings stay round (no spiral).
  - Fine irregularity: about ±0.5 mm.
  - Year-to-year widths vary through a monotonic warp of the ring index: about 2.3-10 mm across the face (narrowest on the narrow side of the eccentric growth). The ring phase gradient never drops below 0.098 rings/mm.
- **Inner rings at f1:** round and concentric around the pith. The only discontinuity is the legitimate offset across the open crack.
- **Left horizon f110-146 closed.** A lower plastered annexe (5.6 m, plinth, dark fascia, two windows like the warehouse) now stands to the left of the warehouse, with two more trees behind it. The left strip x 0-60 shows tree, facade and plinth, and above that only roofline sky as on the rest of the yard. Ray check before the fix: the left edge hit open ground and sky at about x -10, y 10, just past the warehouse end.
- **Crack lips (minor).**
  - The end-face grid is now 480×480 (0.20 mm, was 0.29 mm).
  - Grid rows next to the crack line are pulled onto the line before it opens (monotonic, no folding), so the lip edge follows the crack and not the grid.
  - The lip width variation has uneven spacing (frequency-modulated) instead of a fixed 1 mm period.
  - The V wall is slightly wider (3.6 instead of 2.6 cells).
  - At 200 % the walls read as irregular torn fibres, with no evenly spaced ribs and no regular serration.
- Boards (540×960, 32 spp): `A_f001`, `A_f016`, `A_f040`, `A_f120`, `A_f146`.
- 100 % crop: `A_f001_crop_lower_end_face_1080.jpg`, f1 rendered at 1080×1920, region x 0-700, y 1350-1850 (border render, same camera).

---

# RVN-0001 round 7 (final QA 81: A hook fixes + G landing; B-F untouched)

## Shot A, full re-render needed (frames 1-146)
- **B1 fixed.** The three offcuts on the ground are now separate closed solids, lying flat with centres at least 0.4 m apart. Nothing touches, so there is no open/intersecting end any more. Only A's set changed; A0 keeps its own copy.
- **Crack timing (shot frames, for the sound):**

| Event | Frames |
|---|---|
| Main check runs from the pith; the tip reaches the arris (the snap) on f10 | f1 → f10 |
| Main check fully open (about 3.2 mm at the arris) | f16 |
| Fibres tear at the mouth | f8 → f14 |
| Dust puff | f8 → f30 |
| Second check runs | f4 → f14 (open by f18) |
| Everything settled | f20 |

  Frame 1 is stronger than before: bright sunlit macro, the check already about 45 % of the way from the pith and 38 % open.
- **Crack inside y 650-1150 (1080×1920) for f1-36: met.** The pith now sits 14 mm above the centre (eccentric) and the camera aims at the crack. Measured by projection of the final script, f1-36: the whole path is in **y 670-1141**. The pith is at y 1131 on f1 and 1141 on f34 (the slight push-in); the arris end is at y 700 on f1 and 670 on f34 (the lowest), and 699 on f36. In the first frames of the pull-back (f35-36) the aim lags the move, so the crack does not jump out of the band. The second check runs almost horizontally toward the right edge, at about the height of the pith.
- **Crack edges.** The end-face grid is now 320×320 (0.29 mm) and smooth-shaded, so there are no faceted saw-teeth. The lips are fibrous and irregular (±16 % width variation along the crack), not grid steps.
- **Rings.** Eccentric growth (rings about 20 % wider on one side), ±7 mm low-frequency and ±0.5 mm fine irregularity, softer early/late contrast. Ring relief is reduced to a trace (bump 0.025), so there are no carved grooves.
- **Pull-back (for the whoosh).** One continuous move, baked per frame:

| Event | Frame |
|---|---|
| Starts from rest | f34 |
| Speed peaks (about 116 mm/frame, lens 100 → 28) | f47-48 |
| Eases into the drift without stopping | f64 |

  After f64 the drift continues in the same direction at a constant 1.7 mm/frame to f146 (6 % of the pull vector). It never stops and restarts. The rotation leads gently: it peaks at about 1.5°/frame around f37, then decays steadily to 0 by f64, with no second peak. Motion blur: shutter 0.5.
- **Windows on the warehouse.** Plaster surround (about 5 cm reveal), anthracite frame with mullion and transom, dark reflective glass with interior variation, aluminium sill.
- Boards: `A_f001`, `A_f010`, `A_f016`, `A_f036`, `A_f048`, `A_f146`. Preview: `/tmp/prev/A_r7_lowres.mp4`.

## Shot G: re-render from frame 126
- Frames 1-125 are unchanged: the camera, focus and lens are identical, measured by projection, with a maximum difference of 0.000 px.
- From f126 every camera channel keeps its velocity and lets it die away with a cosine profile, reaching rest at f165. There is no brake at f140-146 and no separate drift.
- Image speed: f126 about 5.9 px/f, f140 about 3.7, f150 about 1.6, f160 about 0.3, f165 at rest. Before, it dropped 4.5 → 0 between f140 and f146.
- End pose f165 (1080×1920): post bases C1 (94, 1253), C2 (834, 1258), C3 (706, 1139), C4 (341, 1138). All four posts are in frame, and the logo zone (x 280-800, y 1210-1370) still shows terrace.
- Preview: `/tmp/prev/G_r7_lowres.mp4`.

---

# RVN-0001 round 6: new hook shot A («wilgotne drewno pęka») + C re-key (review 4, S1/S2)

The previous shot A (the slow yard push-in) is still available as `--shot A0`. Its code is unchanged.
B, D, E, F and G are not touched. C changed (see the C section below).

## Shot A (hook), 146 frames at 30 fps
| Frames | What happens | Camera |
|---|---|---|
| f1-36 | Extreme sunlit macro of a pine end grain (pith inside, irregular rings). A radial drying check runs from the pith to the top arris and opens. Fibres tear at its mouth, a small dust puff comes out, and a short second check runs toward the right side. | 100 mm, f/2.8, focus on the face, slight push-in (0.30 → 0.25 m) |
| f36-60 | Speed-ramped pull-back with motion blur (shutter 0.5). It reveals that the cracked end belongs to a beam lying on stickers on top of a stack of planed pine. Next to it lies a second loose beam with a 12° twist; it rests on two stickers, lifted by its corner drop, with no intersections. | 100 → 28 mm, fast ease in/out |
| f60-146 | Calm drift over the stack. Title zone (y 300-620) shows the plastered shed facade; caption zone (y 1200-1440) is mostly yard ground. | 28 mm, f/5 |

**The crack is real geometry.** The end face is a dense 240×240 grid with rounded arrises. Each frame from f1 to f40 has its own shape-key state: the material on both sides separates, and the vertices along the crack line sink into a V up to 30 mm deep. Keys hand over linearly from frame to frame.

### Crack timing (shot frames, for the crack sound)
| Event | Frames |
|---|---|
| Main check already visible at f1 (tip at 30 % from the pith, about 22 % open) | f1 |
| Main check runs from the pith to the top arris; the tip reaches the edge on f22 (the "snap") | f1 → f22 |
| Main check opens to full width (about 3.2 mm at the arris) | f1 → f30 (full at f30) |
| Fibres tear at the crack mouth | f18 → f27 |
| Dust puff | f18 → f46 (most visible f18-30) |
| Second, smaller check runs toward the right edge, then opens (about 1.3 mm) | runs f9 → f24, open by f34 |
| Everything settled, no more change | f40 |
| Speed-ramped pull-back (whoosh) | f36 → f60 (fastest around f46-50) |

Boards: `A_f001`, `A_f018`, `A_f036`, `A_f048`, `A_f070`, `A_f146` (540×960, 32 spp).
Mean luminance: 196 / 195 / 195 / 129 / 127 / 128.
Render time on 2 cores at 540×960 and 32 spp: about 70-100 s per frame, including the scene build (the yard set is large).

Full-res farm render:
`blender -b -P studio/SCENES/akademia_wood/wood_scenes.py -- --shot A --start 1 --end 146 --w 1080 --h 1920 --spp 64 --out <dir>`
Use 64 spp because of the fine rings in the macro. Split the range across runners (for example 1-36, 37-72, 73-109, 110-146). Every frame is independent: motion blur and shape keys are evaluated per frame.

## Shot C re-key (review 4, S1 / S2), 190 frames
Event timing (shot frames) is synced to the voice: «skręcić» f118-134, «pęknąć» f153-172, crossfade to D from f183.

| Event | Frames |
|---|---|
| Drying (wet → dry) | f15 → f110 |
| Twist | f100 → f140, eased |
| Check runs (tip from the free end inward) | f145 → f163 |
| Check opens | f147 → f170 (no crack at all before f145) |
| Hold | f170 → f190 |

- **Twist.** 16° in total, so ±8° at the free ends. Mark it "wizualizacja" in the edit if needed. While it twists, the beam lifts 5.2 mm: the corner drop at the posts is 4.8 mm, so it rocks on the post tops and nothing sinks into posts or braces.
  - Measured at 1080×1920 with the camera almost still (f115 → f140), the end corners move about 25 px and 18 px. Over the whole twist (f100 → f140) they move more, but part of that is the camera.
- **Check.** It starts at the free end and runs along the camera-facing top face for 50 cm. It opens to 4.5 mm at the end, tapering to about 1.6 mm at its inner tip.
  - It is a real split: one shape key per frame, the lips separate, and the centre line sinks up to 22 mm.
  - At 1080 it is about 8-10 px wide at the end on f190.
  - The end cap stays planar: the depth ramps in over 8 mm from the end, so the end face is not torn.
- **Wet look.** Darker and slightly greyer pine with a satin sheen (coat 0.25, roughness 0.34). No orange lacquer.
- **Camera.** Wide 3/4 shot until f70, then a soft push-in to f115: 35 → 40 mm, ending about 0.9 m from the free end. After that it holds with a slight drift.
  - Measured by projection at 1080×1920: the end face is 252-271 px wide from f120 on, and its centre sits at y ≈ 835-842, inside the 800-1100 band.
  - Both straight dry beams stay in frame behind it as the reference.

Boards: `C_f001`, `C_f120`, `C_f160`, `C_f190` (540×960, 32 spp). Motion preview: `/tmp/prev/C_lowres.mp4`.

---

# RVN-0001 boards, round 5 (answers review_animatic_3.md; C, E, F, G changed; A, B, D untouched)

**A, B, D are unchanged.** Every function their code paths use is byte-identical to round 4, and the render-settings block is identical too. I checked this by comparing the source of each function (AST).

## Frame ranges (edit pre-roll of 6 frames now fits)
| Shot | Range | Last camera key | Notes |
|---|---|---|---|
| A | 1-140 | 140 | unchanged |
| B | 1-76 | 76 | unchanged |
| C | 1-190 | 190 | Move continues to 190. Wet → dry ends f150, crack f170, twist f172. Sun sweep ends f190. |
| D | 1-92 | 92 | unchanged |
| E | 1-146 | 146 | Beam seats f95 and holds; the camera eases into its end pose at f146. |
| F | 1-220 | 220 | 10° orbit continues to f220. Focus pull f72-96, then holds on the dip sample. |
| G | 1-165 | 145 → 165 | End pose reached at f145. From 145 to 165 the camera drifts toward the target by about 0.35 %. |

## Changes
- **G end pose (blocker 2).** Camera f145 is at (0.5, −8.5, 1.1), aimed at (0, 0, 1.6), 24 mm, f/5.6.
  - Projection at 1080x1920: post bases C1 (112, 1287), C2 (901, 1297), C3 (752, 1160), C4 (370, 1158); post tops between y 690 and 870.
  - The board `G_f165.jpg` matches the projection within about 4 px. All four posts and all four corners are in frame.
  - The logo zone (x 280-800, y 1210-1370) shows the front of the slab terrace, with a strip of lawn at its lower edge.
  - The posts are still 94 mm, as in the layout, so they look slender against a 12.5 m house. I did not change the CAD or layout.
- **Horizon (blocker 4).** New helpers `neighbourhood()` and `plank_fence()` add neighbours' timber fences (horizontal stained-larch boards, wooden posts), belts of scanned trees (Poly Haven `island_tree_02`) and neighbours' houses (same `polish_house`, rooflines show in the bokeh).
  - C: fence at y 11 and x 16, 7 trees, one house behind the hedge. The top-right corner now shows fence, hedge and trees instead of a flat lawn.
  - G: fences at x ±12 to ±13, 11 trees (two of them beside the house to break the sky line), two houses to the sides.
  - E: the garden outside the workshop window now has a hedge, trees and a neighbour house, so the window shows a garden instead of grey-blue.
- **Lawn.** Near the camera there is now real short grass: `lawn_grass()` adds dense thin blade cards, 25-55 mm tall, about 1,800/m² in G's foreground and 1,600/m² in C, in three greens plus 4 % dry blades. Further back is the textured mown lawn (stripes, patches ±15 %, scanned grass luminance).
  - Grass never sits on the terrace or in the logo zone.
  - I tried scanned grass clumps first: the full-size ones read as a meadow and the scaled-down ones as weeds, so I removed them.
- **C twist.** Now 10° in total (±5° at the free ends), as review 3 suggested. While it twists, the beam lifts 3.5 mm, so it rocks on its supports and no corner sinks into a post or brace (the beams rest on the post tops, there are no slots).
- **C.** The render is now textured (low-contrast scanned plaster, ±8 %). The facade has a second downpipe with clips and a white soffit (which removes the green bounce under the eaves). The room behind the HS door is furnished.
- **E.** A small neutral highlight now catches the arm-mouth edge. Because the window now shows a garden instead of bright sky, E's mean luminance dropped from 168 to 135.
- **F.**
  - Rings are softer: 5 mm rings with soft early/late bands, end_late close to end_early, saw marks a little stronger. No hairlines.
  - The dip sample's pith is now outside the section, so it shows arcs instead of a target.
  - Both cores have the same warm pinkish-brown pine tone.
  - The dip rim is darkened toward the side green (end_lum 0.6). Its inner edge is more ragged (0.72-1.28 × 3.5 mm).
  - The parent beam is removed; nothing in frame contradicts the story now.
  - Sawdust is now fine warm dust (0.45 mm) plus a few flakes (1.1 mm) in two tones, and two small shavings. The generic bench flakes are removed in F only.
- **G.** The living room behind the HS door is furnished (oak floor, sofa, lit floor lamp, plant pot). Glass reflects more (fresnel floor 0.38), and a white soffit removes the olive strip under the eaves.

## Tag anchors for the edit
`studio/IN_PRODUCTION/RVN-0001/tags_F.json` has 220 frames per sample, in 1080x1920 pixels with y from the top.
- `press`: a point on the treated green sapwood of the top face, between the core edge and the front-left corner. It stays visible in every frame.
- `dip`: a point on the dip rim, centred on the front edge of the top face, 1.5 mm in from the edge.

Regenerate with `blender -b -P wood_scenes.py -- --shot F --out /tmp/x --tags <json>`. It writes the file and exits without rendering. `F_tags_check.jpg` shows the points on f1, f120 and f220.

## Board mean luminance (0-255, 540x960)
C 138.2 · E 135.3 (`E_f146` 134.5) · F 146.0 (`F_f001` 152.8, `F_f220` 139.6) · G 137.8 (`G_f001` 133.8, `G_f165` 133.0) · A 125.6, B 165.5, D 165.3 unchanged.
Board times on 2 cores at 32 spp: C 64 s, E 76-78 s, F 74-80 s, G 45-85 s (the 85 s run included the old clumps).

---

# RVN-0001 boards, round 4 (C, E, F, G re-rendered; A, B, D untouched)

A, B and D are already on the farm and were not changed. I checked this two ways. First, every function their code
paths use (wood, workshop, meter, calipers, LCD, pbr, plain, lights, camera) is identical to round 3; the only
difference in the render settings is C's exposure. Second, tiny test renders of A, B and D before and after the
changes differ only by sampling noise (mean abs diff 0.0, 0.36 and 0.27 on 0-255; a repeat render of B gives 0.36).

## Changes
- **C.** The set is now a bright, warm afternoon at a Polish single-family house (`polish_house`): two storeys, light fine render, anthracite gable roof with overhang, fascia, gutter and downpipe.
  - Windows are recessed, with real openings into the room. Each has an anthracite PVC frame and mullion, an aluminium sill, glass that reflects the garden, curtains and a room behind.
  - The terrace has an HS door (no curtains) and is paved with large warm-grey 60 cm slabs (`large_floor_tiles_02`). Clean joints, no weeds.
  - Also: gravel edge, curb, mown lawn (scanned grass detail on fresh green), hornbeam hedges, hydrangeas, and scanned trees for depth.
  - Exposure +0.45, with the sun at 30°. Posts stand on 10 mm EPDM packers on the concrete pads (no metal supports).
  - The twist is now 16° (8° at each end). The camera is a high 3/4 on the free ends, so the hero's top edge and end face rotate against the two straight neighbours, and the check on the top face is visible.
- **E.** RAL 9005 now reads neutral black. I used a material variant (`powder_coat(neutral)`): a cool specular tint cancels the warm workshop bounce, specular is 0.22, the base is slightly cool, and roughness is 0.28-0.34. The rim, fill and top lights are neutral too.
  - Plate colour at f140 is sRGB ≈ (17, 16, 15), |R − B| ≈ 2. The lower socket face, which sees the oak bench at a grazing angle, is ≈ (40, 32, 23), so still a little warm.
- **F.**
  - Dip sample: all four sides now carry the same light green tint as the end rim, with vertical runs and ±12 % unevenness. The rim on the cut face is 3.5 ± 0.5 mm with a ragged inner edge.
  - Pressure sample: pith offset is 16 mm and the heartwood outline is irregular (lobes). The treated colour varies (green-olive to olive-brown, ±10 % value noise, grain kept).
  - The raking light is harder (smaller, lower) so the rings read.
- **G.** The 30 m block is gone. The pergola is now a terrace pergola in front of a modern two-storey house (same `polish_house`): 12.5 m wide, gable roof, light render, framed windows with reflective glass, curtains and interiors, and a 4 m HS terrace door. The slab terrace runs from the pergola to the door.
  - Garden: mown lawn, clipped hornbeam hedges on both boundaries, hydrangeas, scanned trees. No weeds or tall grass anywhere.
  - Light: warm low golden sun, 14° elevation, about 3500 K, from the front-right, with long shadows.
  - Camera: f1 is close on the corner Trojak. The logo is readable and the plate is black (sRGB ≈ 15/19/20, |R − B| ≈ 5). By f145 the camera has pulled back low with a 30 mm lens, so the pergola is big in frame, and the lower third (slab terrace, lawn) is calm.
  - Screws stay seated per `layout.json`. The metal sheet roof stays removed.
  - The light panel that showed as a reflection in the door glass is now hidden from glossy rays.

## Board mean luminance (0-255, 540x960)
| board | frame | mean L |
|---|---|---|
| A | 100 | 125.6 (unchanged, round 3) |
| B | 60 | 165.5 (unchanged) |
| C | 165 | **142.0** (was 112) |
| D | 92 | 165.3 (unchanged) |
| E | 120 | 167.8 (`E_f140.jpg`: 166.9) |
| F | 120 | 144.7 |
| G | 120 | 139.2 (`G_f001.jpg`: 137.5, `G_f145.jpg`: 140.6) |

Assets added: texture `large_floor_tiles_02` 2k (in assets.txt). Board render times on 2 cores at 32 spp: C 58 s, E 62 s, F 81 s, G 45 s.

---

# RVN-0001 boards, round 3 (540x960, 32 spp, OIDN)

Scene: `studio/SCENES/akademia_wood/wood_scenes.py`. The CLI and frame ranges are unchanged: A 1-140, B 1-76, C 1-184, D 1-92, E 1-140, F 1-214, G 1-145.
Board frames: A100, B60, C165, D92, E120, F120, G120.
This round answers `STATUS.md` round 3. Everything else from round 2 is kept (listed further down).

## Round 3 changes
1. **End grain (all shots).** Pine ends are now restrained, close to KVH/C24 beam ends in a yard:
   - The pith sits 52-137 mm from the beam axis, almost always outside the 94 mm section, so rings show as arcs and not targets.
   - Ring contrast is low. Latewood is a soft band (85 % strength), only slightly darker than earlywood, with irregular spacing and slight wobble.
   - Heartwood is only a little warmer and darker than sapwood, with a soft transition of about 8 mm.
   - Fine crosscut saw marks. Radial checks appear on about 28 % of ends, are faint and do not reach the pith.
   - F keeps a slightly more visible (not orange) heartwood on the pressure sample, so the untreated core reads.
2. **C rebuilt.** The setting is now a Polish house terrace under construction:
   - The house wall has a terrace door and windows, with sun and tree shadows on the facade.
   - The new terrace is grey interlocking pavers (scanned), with a gravel edge, a concrete curb, a scanned lawn with grass clumps, a hornbeam hedge built from leaf cards, and hydrangeas.
   - The frame has 6 posts on concrete pads, three beam lines resting on the posts, and 45° knee braces. The brace ends are cut flush to the post face and the beam underside, with no gaps and no intersections, and the grain runs along each brace. Material for the next bay is stacked on the terrace.
   - The wet hero beam is the line nearest the camera, with the two dry straight lines behind it for comparison. Wet → dry, the check and the 12° twist are kept. The sun sweeps 40°.
   - The camera is 3/4 and high, so the check on the top face is visible.
3. **G.** The film pergola's profiled metal-sheet roof is removed (owner rule), and the open rafters stay.
   - The lawn is scanned (Poly Haven leafy_grass, tinted fresh green).
   - Grass clumps (scanned `grass_medium_01/02`) are scattered only beside the terrace, away from the logo zone.
   - The hedge is leaf cards. The terrace is grey interlocking pavers with a gravel edge.
   - Screws are still seated per `layout.json` (8 per Trojak). The lower third (terrace and lawn) stays calm.
4. **E.** The final pose (f95 → f140) uses a wider lens (44 → 40 mm) and the camera moves left, so the whole RIVON logo on the connector is readable at the end. The seated beam stays in frame on the right.

## Kept from round 2
- 7-segment LCD font (B "18 %", D counting to "94.0", held for 1.4 s).
- B: meter lying on the bench, pins into clean side grain.
- D: steel glint and move to the LCD.
- E: RAL 9005 (sRGB about 0.035, satin), beam supported on an offcut and shim, 1 mm play, no intersection.
- F: pine sections; treated = all non-heartwood (same mask as the core colour); 3-4 mm dip skin; 10° orbit and focus pull f72-96.
- Warm workshop set (pine cladding, window with garden, shelves, oak bench).
- Scots pine everywhere.
- The horizontal line on the Trojak plate is the joint between STEP bodies s0 and s1 (CAD, unchanged).

## Assets (Poly Haven, CC0) - `studio/SCENES/akademia_wood/assets.txt`
textures 2k: coated_pine, concrete_floor_worn_001, white_plaster_02, plywood, gravel_concrete, leafy_grass, interlocking_concrete_pavers, gravel_floor_02
HDRI 1k (lighting and reflections only): artist_workshop, brick_factory_01
models 1k: hand_plane_no4, handsaw_wood, measuring_tape_01, wooden_crate_01, wooden_broom, rollershutter_door, shrub_02, shrub_04, island_tree_02, grass_medium_01, grass_medium_02
Fetch with `python3 studio/AUTOMATION/ph_get.py studio/SCENES/akademia_wood/assets.txt $PH_CACHE`. Unused entries (OSB, cardboard box) were removed from the list.

## Render cost (2 cores, this container)
Board stills at 540x960 and 32 spp, wall time including a 5-12 s scene build: A 75 s, B 86, C 58, D 66, E 61, F 80, G 46.
Flicker test: see the section below.

## Flicker / full-res cost test (shot A, the heaviest scene)
- **1080x1920 at 64 spp, one frame (A f70): 554 s wall on 2 cores** (about 10 s of that is scene build). That suggests roughly 4.5 min/frame on a 4-core runner, so **≤60 s/frame is not met** for A at 64 spp. Other shots measure 25-45 % cheaper at board settings (G and C cheapest, B and F heaviest).
  - The full-res frame is clean: no visible noise; the end grain and stickers are crisp.
- **Flicker:** frames 60-63 at 540x960 and 64 spp, about 138 s/frame here. The second temporal difference in the end-grain area is RMS 2.4/255 (99th percentile 10/255), and that figure also counts JPEG noise and the camera move. Side by side, the frames show no boiling of the rings, crayon marks or edges.
  - I stopped the run after 4 of the planned 8 frames to free the CPU. **A 30-frame 1080x1920 test was not feasible here** (estimated 4.5 h on 2 cores); run it on the farm (20 runners → 2 frames each).
- Farm recommendation: A and F at 64 spp, the rest at 40 spp, all with OIDN. Budget about 2.5-4.5 min/frame on 4 cores at full res. To get anywhere near 60 s/frame, the options are 24-32 spp with adaptive threshold 0.03, or GPU runners.
