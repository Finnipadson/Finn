---
name: stud-style
description: Visual style rules + shared Blender toolkit for chunky "stud-style" block models - collectible-figure look with chunky blocks, crisp edges, bright colours, flat printed studs (no 3D bumps), 3-5 colour palette (60/30/10), dark ink outline, glowing accents and a display pedestal. Use whenever building or reviewing any blocky / toy-brick / Roblox-style model, prop, building or creature in Blender, and as the base for the plan-first, blocky-animals, showcase and roblox-export skills. Not for realistic, smooth-organic or sculpted models.
---

# stud-style

Base skill of the blocky-figure pack. It defines how every model looks and ships `scripts/blocky_kit.py`,
the shared bpy toolkit used by all other skills of the pack.

## When to use / not use
- USE: user wants a blocky, toy-brick, voxel-ish, "Roblox-look", collectible-figure or pedestal-diorama model in Blender.
- USE: reviewing such a model ("why does it look off?") - check against the rules below.
- DO NOT USE: realistic/PBR scans, smooth organic creatures (use metaball/sculpt workflows), pure 2D pixel art.

## Prerequisites
- Blender 4.2+ (tested: 5.3), EEVEE. Python access via Blender MCP (`execute_blender_code`) or headless
  `blender -b --factory-startup --python script.py -- args`.
- Load the kit: `sys.path.insert(0, r"<pack>/stud-style/scripts"); import blocky_kit as bk`.

## Hard rules (MUST)
| # | Rule | How (kit) | Check |
|---|------|-----------|-------|
| S1 | Shapes are chunky boxes, prisms, pyramids. No subdivision, no smooth shading. | `Part.box/prism/spike` | no Subsurf modifier; polygons flat |
| S2 | Crisp edges: one tiny bevel segment only. | `BEVEL=0.008`, 1 segment, angle limit | edges catch a highlight line, corners stay square |
| S3 | Studs are PRINTED (texture), never geometry. No bump. | `stud_mat()` UV pattern, cell `CELL=0.1` | zero stud meshes; flat faces show square grid |
| S4 | 3-5 colours per model: 60% main, 30% second, 10% accent (+ 1 glow colour). | `bk.palette(main, second, accent, glow, extra)` | count materials; estimate area share in the hero render |
| S5 | Dark ink outline around every solid part. | inverted hull: Solidify, flip normals, back-face-culled `BK_Outline` | outline visible on silhouette at 1080 px |
| S6 | Glow only on accents (runes, gems, eyes, dashes, rims) - never whole bodies. | `glow_mat()` + compositor Bloom | glow area < 10% of model |
| S7 | Model faces -Y, stands on z=0 (or on the pedestal top). | conventions in kit | front view shows face |
| S8 | Studs/stripes follow the block: UVs are per-face in BU, so tilted blocks carry tilted studs. | automatic in `Part.box` | grid aligned to each block |

## Recommended (SHOULD)
- Present on a collector pedestal (`bk.pedestal`): octagon (stone/fortress themes) or round with segmented
  outer ring (creatures/bosses), dark plinth, gold band, studded themed floor, dashed glow marks, scattered tiles.
- Gold/yellow (#FFC21A) as the default accent for trims, bands, crowns, rims.
- Add 2-4 "story props" on the base (pillars, rocks, treasure chest, coins, crystals) that match the theme.
- Detach and float secondary parts (fists, gems, rings) with dashed orbit rings for a magical read.
- Material colours on shader inputs; `diffuse_color` is viewport only.

## Colour recipe
1. Pick the theme's main hue (60%) - it covers the body.
2. Second colour (30%) = darker/neutral partner (slate, cream, brown) for belly, armour plates, limbs.
3. Accent (10%) = gold by default; used on bands, trims, crown, claws.
4. Glow = complementary saturated colour (cyan on warm models, orange on dark, pink on purple).
5. Optional extra = darker shade of main for stripes/feathers. Never more than 5 + glow.
Use `bk.hex2lin("#RRGGBB")` - palette hex values are sRGB, Blender wants linear.

## Default parameters (change only with reason)
`CELL 0.10 BU` (stud cell) · `BEVEL 0.008` · `OUTLINE 0.02` (~1% of figure height; scale with model size)
· figure height 2-4 BU · pedestal radius ≈ 0.5-0.6 × figure height as a start value - the final radius comes from `bk.fit_pedestal` (the figure's footprint) · Bloom strength 0.3-0.8 by preset · `setup_stage(light=2.5)` for very dark main colours (otherwise they read as black).

## Toolkit map (`scripts/blocky_kit.py`)
| Function | Use |
|---|---|
| `begin(name)` / `isolate(name)` | (re)build only inside `BK_<name>`; never touches other user data |
| `palette`, `stud_mat`, `glow_mat`, `outline_mat`, `hex2lin` | materials |
| `Part(name, pivot, parent, outline, bevel)` + `.box/.prism/.spike/.finish` | one animatable object made of many blocks |
| `block_cloud` | organic mass from many small tilted blocks; `avoid=[(centre, r)]` keeps sockets free for eyes/gems |
| `seg(part, a, b, t, mat)` | box from point a to b: limb, tail and bone segments |
| `blade(part, base, d, length, width, mat, n, facet=)` | flat tapering crystal blade (fins, claw blades, teeth); flat side faces `n`; returns the tip |
| `crystal(part, base, dir, r, h, mat, tip_mat=, facet=)` | faceted crystal spike, optional glowing tip + light facet |
| `crystal_chain(part, root, dirs, length, r0, mat, facet=, vein=)` | big curved solid crystal (stinger, pincer blade, horn): tapering n-gon frustums + tip; reads solid from every view |
| `crystal_mats(prefix, accent, facet, glow)` | crystal materials WITHOUT studs + `eyeglow` (emission 16) for scary eyes |
| `dash_ring`, `sparkles`, `eyes`, `mouth` | effects + faces (`eyes` = CUTE eyes only; scary eyes see blocky-animals) |
| `pedestal(name, preset, style)` | display base, returns (part, top_z) |
| `fit_pedestal(name, preset, style, radius)` | ALWAYS after the figure is finished: resizes the plate so feet/low parts stand on it (+pad) and upper parts overhang at most ~15 %; keeps the plinth height; returns the radius for placing props |
| `setup_stage`, `orbit_camera`, `render_still`, `contact_sheet` | lighting, camera, look-loop renders |
| `footprint(name, top, pad)` | plate radius the finished figure needs (used by `fit_pedestal` and `plates.py`) |
| `drive_keys` | one-shot animation beat as a loop-safe driver |
| `controller`, `animate`, `pulse`, `render_clip` | showcase loops (see showcase skill) |
| `export_roblox` | Roblox export (see roblox-export skill) |

### `scripts/blocky_parts.py`
Shapes for concepts with chamfered blocks and overlapping plates (proven on the Hydra; prefer them over plain boxes / `block_cloud` there):
`FPart` (local frame: build a head once, place it n times with yaw/pitch/scale), `hexa` (wedge from 8 corners), `slab` (snout/jaw wedge along Y),
`chunk` (limb/neck segment with chamfered edges), `barrel` (body mass as courses of plates around a dark core; for thighs stack the courses along Z,
rings around a sideways axis look like a snail shell), `horn` (curved horn/claw), `spike_dir`, `bar` (crack/vein strip on a surface), `resample`, `polyline`.
Many small plates need a calm print: `stud_mat(cell=0.2, stud=0.4, contrast=0.5)`. Saturated glow: base colour almost black, emission colour saturated,
strength 1.0-1.4 (a bright lit base or strength > 2 turns orange into salmon / white).
Also (Walhai): `loft` (closed shell through rings), `gem` (big clean faceted crystal), `trident`, `leaf` (Kristallhai: cut crystal blade for fins, crests, tail lobes: bright rim, 4 blue steps inside, ridge, bow), `cut` (Kristallskorpion: six-sided cut crystal, dark -> light facets), `claw` (curved crystal claw / stinger from 3 sections), and `finish_edges(part, mats, edge_mat)`
= finish + lighter bevel edges on the main-colour blocks - use it for every DARK main colour. It needs `bk.WELD = True` at the top of the
build script (blocks become closed solids: real bevels, unbroken ink corners). White squares / glow lines go into a `<part>_Print` child
without outline and bevel, oriented by the face normal (a guessed normal cuts through the face).

### `scripts/plates.py`
Themed, animated plates instead of the plain `pedestal`: `crystal_cave`, `lava_rift`, `temple_shrine`, `ocean_shrine` (gold drum, posts, corals, stepped pool), `ocean_water`, `animate_ocean_shrine`, `trident_shrine` (Kraken: stone drum, wave panels, trident pillar, crystal rock), `animate_trident_shrine`, `frost_shrine` (Mammut: snowflake hexagons, crystal posts, wave panels; repeats every 90 deg; emblem helper `bp.snowflake`), `animate_frost_shrine`, `forest_shrine` (Hirschkoenig: SQUARE altar with cut corners, gold antler emblems, forked roots, moss drips, crystal corners), `animate_forest_shrine`, `royal_shrine` (Pfauenkoenig: OCTAGON throne, 4 gold crowns with gem, 8 glowing eye ornaments, 4 crystals in gold holders), `animate_royal_shrine`, legs with knee + foot joints: `leg_rig.solve`, `lava_shrine` (Hummerkoenig: 4 gold octagons with trident, 8 lava falls, moat, crystal clusters), `animate_lava_shrine`, `tide_shrine` (Kristallhai: low drum, 12 T posts, lamps, gold rim, broken slabs over a light, crystal clusters), `animate_tide_shrine`, `snow_puff` (one-shot cloud of blocks from any point: breath, stamp), `animate_crystal_cave`, `animate_lava_rift`, `glow_keys`, `broken_floor` (any broken slab floor). See `../showcase/references/plates.md`.

### `scripts/effects.py`
`fire_breath(name, head, origin, direction, length, width, size, mouth, n)` + `animate_fire(fire, ctrl, start, life, repeat)`: jet of tilted cubes from a mouth
(yellow -> orange -> dark red, own light). Rules in `../showcase/references/plates.md` (fire breath).

### `scripts/concept_tools.py` (concept accuracy)
| Function | Use |
|---|---|
| `analyze_sheet(path, out_dir, boxes=None, grounds=None)` | split the concept sheet into FRONT/SIDE/BACK/3-4 (gold pedestal rims), figure masks without pedestal/props/neighbour pieces, debug png |
| `find_callouts(path)`, `detail_sheet(path, shots, out_png)` | concept close-up boxes vs model close-ups from matching angles - the detail check |
| `face_check(target, out_png, dist)` | face from 6 viewer angles (front, both 3/4, side, below, far) - eyes must read in all |
| `score_views(name, sheet, out_png)` | orthographic silhouettes vs concept: IoU, aspect, 3x3 missing/extra zones + diff png - the measuring stick of every fix round |
| `visual_hull`, `color_voxels`, `hull_to_parts` | voxel mass carved from the silhouettes, coloured from the concept - proportion reference only, looks like a voxel blob as final geometry |

## References (read only when needed)
- `references/style-rules.md` - detailed visual analysis, part vocabulary, outline/glow technique choices,
  failure gallery. Read when designing a new model type or when a render "looks wrong".

## Definition of done
All MUST rules pass in a 4-view contact sheet (`bk.contact_sheet`, incl. the top view) and a 1080 px hero render was inspected.

Sideways legs (scorpion, crab, spider): `leg_rig.solve_side(body, legs, frames)` keeps the claw tips planted while the body ducks, sways and lunges; returns the overreach (must be 0).
