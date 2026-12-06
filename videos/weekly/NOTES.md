# RIVON series - 3 videos EVERY DAY, no owner involvement

Owner (Egor, 03.12.2026): "make cool videos like MBD Connection with a wow effect, 3 ready every week without my participation".
Decisions he made: for this series the final render runs **without** his approval phrase (the «Утверждаю, запускай финальный рендер»
rule still applies to big one-off films); a **mix of 3 genres**; finished files go to **~/Movies/RIVON on his MacBook + a push notification**.

Update 03.12.2026 evening (owner): "not only the studio - gardens, yards, different stories, 3 videos every day".
From ep004 every day = 1 studio episode (MBD look) + 2 outdoor episodes on a Polish plot (`garden.py`: ogrod / podworko / dzialka,
layout randomised per episode by seed). Outdoor scenes use CC0 Poly Haven scans (shrubs, conifers, grass tufts, props) listed in
`ph_assets.txt`, fetched by `ph_fetch.py` (the workflow mirrors them as a release asset); lawn = modelled blades + scanned normals,
house / fences / shed / beds are modelled. No HDRI backdrops. Carport (truck) only in the studio.

## Genres (rotate ep1, ep2, ep3, ...)
1. **montaz** - MBD-style assembly in the bright studio (white floor, paver pad, sky): fundament / rama / dach / calosc.
2. **zastosowanie** - the finished pergola in use: fast assembly time-lapse, then carport (owner's Dodge RAM drives in) /
   jadalnia / relaks / grill furniture drops in, wide moves.
3. **makro** - one RIVON joint up close (Stopa / Trojak 3D / Mocowanie belek 2 / the whole post column) + exploded-view finale.
Look (sky, sun), paving and timber tone rotate on their own cycles; second lap of every 4 weeks mirrors the sun side.
`python3 episodes.py --list 24` shows the plan.

## Fixed rules (owner, apply always)
- Connector geometry/logo: only the exact STEP meshes (rivon_film/cad), moved rigidly. Wood screws with sharp tips.
- Trojak: top beams fill the upper socket, one deeper. Mocowanie belek 2 on the INNER beam face, rafter dropped into it.
- Bright daytime, premium look, no dark/evening scenes. No on-screen text except the end card. Sound = real materials + nature,
  no music / piano / melody. Free assets only (Kenney CC0 impacts vendored in sfx/, Moodist ambience cloned at build time).
- No sheet roof (sloped-roof rule); the series uses open wooden slats (lamele) or no roof.

## Files
`engine.py` scene + animation (from the approved 'Zestaw' video) · `episodes.py` episode specs · `props.py` furniture/car ·
`render_weekly.py` frames · `events_weekly.py` + `sound_weekly.py` sound · `post_weekly.py` grade + end card + MP4 ·
`.github/workflows/render-weekly.yml` farm · `state.json` what was started/delivered.

## Pipeline
1. `python3 status.py --start N` -> `specs/epNNN.json` + state.json (with the start date); commit to main.
2. Push branch `weekly/epNNN` whose `run.json` = `{"name":"epNNN","spec":"videos/weekly/specs/epNNN.json","parts":20,"w":1080,"h":1920,"spp":64,"chunk":4}`.
   20 runners render JPEG frames into `frames/epNNN-PP` (resumable), then `finalize` makes the MP4 and publishes
   release `weekly-epNNN` + branch `out/epNNN` (RIVON_epNNN.mp4, cover.jpg, spec.json) and deletes the frame branches.
   One episode takes about 2-3 hours.
   IMPORTANT: cut `weekly/epNNN` from the main commit that already contains `specs/epNNN.json` (after the push in step 1),
   e.g. `git fetch origin main && git checkout -B weekly/epNNN FETCH_HEAD` and check `git ls-tree HEAD videos/weekly/specs/epNNN.json`.
   Otherwise every render job dies in 20 s with `jq: ... specs/epNNN.json: No such file` (happened on 05.12 and 06.12).
3. If `finalize` failed with missing frames: push an empty commit to `weekly/epNNN` again (rendering resumes from the frame branches).
4. Delivery: fetch `out/epNNN`, check a contact sheet of the MP4, copy to `~/Movies/RIVON/` on the MacBook, push notification.
