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
