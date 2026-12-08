# RVN-0001 boards (540x960, 32 spp, OIDN): what changed

Scene: `studio/SCENES/akademia_wood/wood_scenes.py` (same CLI: `--shot --start --end --w --h --spp --out --still --lcd`).
Frame ranges were changed to match the recorded voice: A 1-140, B 1-76 (pins touch f35), C 1-184 (drying and crack finish about f170), D 1-92, E 1-140 (beam seats f95 and holds), F 1-214, G 1-145 (new).
Board frames: A100, B60, C165, D92, E120, F120, G120.

## Changes
- **Exposure and light.** All area lights are scaled by `AREA_SCALE`, set by a per-light test (each light alone used to push the bench past white). The workshop now has a closed room: ceiling with joists, side walls, and a dark wall behind the camera as negative fill so the RAL 9005 stays black. Daylight comes from a big window area light. Three soft ceiling panels keep the shelves and door out of shadow. The HDRI is only a weak fill and reflection source. Camera rays see the built set or a plain colour, never the HDRI. The "outside" card is camera-only. AgX uses the Medium High Contrast look, with per-shot exposure.
- **Wood material (`wood()`).** Side grain is a scanned pine texture (Poly Haven `coated_pine`) remapped to fresh spruce colours. Fibres run along the long axis, and knots come from the scan. End grain uses procedural rings around an off-centre pith that changes per board. Ring widths vary, the rings wobble, latewood bands are sharp, and there are crosscut saw marks. End grain is darker and matte. Each board gets a small hue, saturation and value shift. Beams now have real 2.2 mm rounded arrises (`beam_mesh`) instead of a bevel modifier.
- **A.** Timber yard. Five packets of 94x94 beams on rough bearers, with 22x40 stickers between layers. Ends are staggered by a few mm, and some beams stick out 35 mm. A glulam shed sits over the packets. The ground is gravel/concrete with sawdust in front of the ends. Behind: a sunlit building facade with windows, a roller-shutter gate and scanned trees. Low warm sun rakes across the end grain.
- **B.** The moisture meter is about 140x64x30 mm: graphite body, orange rubber over-mould, black pin head, two stainless pins. The LCD uses real 7-segment geometry with faint unlit segments, plus "%" and small print. The pins touch at f35 and sink 7 mm by f50.
- **C.** The beam has a dense top face. A shape key opens a drying check (up to about 4.8 mm wide and 16 mm deep, wandering and tapering) with a dark crevice. The wet look is darker, browner and glossy (clearcoat), and it dries in noisy patches. Twist is 0 to 9 degrees. The sun sweeps across as a time-lapse cue.
- **D.** 150 mm digital calipers: brushed stainless bar with engraved mm scale and numbers, shaped outside and inside jaws, black slider housing with LCD, ON/OFF and ZERO buttons, thumb roller and lock screw. The LCD counts down with the jaw (one digit set per frame with keyed visibility, so no render handlers) and ends on `--lcd` (94.0). The camera ends close on the LCD.
- **E.** Exact Trojak 3D STEP mesh. The old bevel modifier was removed, so the geometry is untouched. Edge softening is shading-only (Bevel node, 0.7 mm). The powder coat is satin black with an orange-peel bump. The beam enters along the arm channel (inside 96x96 mm, 94 mm beam, 1 mm play per side) and seats 0.5 mm from the corner wall at f95. Nothing intersects.
- **F.** Two 120 mm sections with cut faces up. Pressure-treated: everything outside the heartwood radius (all sapwood) is olive green-brown, with a ragged edge that follows the rings. Dip-treated: a 1-3 mm ragged skin only.
- **G (new).** Post in the lower socket of the exact Trojak. Beam X fills the corner to the inner wall. Beam Y stops 0.5 mm from beam X's side, so one beam goes deeper than the other. No screws are shown. Garden: terrace, lawn, a hedge of scanned shrubs, scanned trees, and a two-storey rendered house with windows. Late-afternoon sun lights the logo face. The lower third is kept calm for the logo.

## Assets (Poly Haven, CC0) - `studio/SCENES/akademia_wood/assets.txt`
textures 2k: coated_pine, oriented_strand_board, concrete_floor_worn_001, white_plaster_02, plywood, gravel_concrete
HDRI 1k (lighting and reflections only): artist_workshop, brick_factory_01
models 1k: hand_plane_no4, handsaw_wood, measuring_tape_01, wooden_crate_01, cardboard_box_01, wooden_broom, rollershutter_door, shrub_02, shrub_04, island_tree_02
Fetch: `python3 studio/AUTOMATION/ph_get.py studio/SCENES/akademia_wood/assets.txt $PH_CACHE` (about 110 MB, island_tree_02 is 45 MB). The scene reads `$PH_CACHE` (default /home/claude/ph_cache). A missing file raises an error that names ph_get.py.

## Render cost (measured here: 2 cores, 540x960, 32 spp, adaptive 0.02, OIDN)
Wall time per still including scene build (about 8-15 s): A 64-69 s, B 61, C 76, D 62, E 62, F 78, G 34 s.
Estimate for 1080x1920 at 128 spp on 4 cores: about 3-5 min/frame. That **does not meet ≤60 s**.
Rough options: 1080x1920 at 32 spp with OIDN is about 1-1.5 min/frame; at 24 spp with adaptive 0.03, roughly 50-80 s. The look holds at 32 spp because the denoiser cleans it well. Not measured at full resolution here.
`use_persistent_data` is on, so the scene is built once per job.
