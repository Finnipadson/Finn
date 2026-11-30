# stud-style - detailed rules and technique notes

## 1. Visual anatomy of a stud-style figure
| Layer | Content | Typical share |
|---|---|---|
| Primary form | 3-8 big blocks that make the silhouette (torso, head, legs, shell) | readable as a silhouette alone |
| Secondary form | plates, bands, limbs, horns, many small tilted blocks for organic masses | adds rhythm |
| Tertiary detail | printed studs, chevrons, rune lines, teeth, rivets | texture only or tiny boxes |
| Effects | glow lines, gems, dash rings, sparkles, floating parts | max ~10% |
| Presentation | pedestal, props, background gradient, rim light | frames the figure |

## 2. Part vocabulary (reuse across models)
- **Band**: thin accent box wrapped around a limb/torso (gold) - marks joints and breaks large areas.
- **Plate**: flat box in the second colour on chest/belly/shoulders.
- **Spike**: 4-sided pyramid (crystals: green/cyan; horns: white/grey; shoulder cones: light grey).
- **Rune line**: thin glow box (0.03 BU) in L/T/I shapes on stone or on fists.
- **Gem**: rotated glow box (45°) set in a gold frame (accent box ring) - chest, crown, belt.
- **Moss/patch**: thin box in a green or contrast colour on top surfaces.
- **Floating part**: fist/gem/rock detached from the body, with a dash ring orbiting it.
- **Story prop**: pillar (prism + moss cap), boulder (tilted box), chest, coins (flat 8-gon prisms).

## 3. Printed studs - why and how
Studs are texture so the mesh stays low-poly (export) and edges stay crisp. `stud_mat` reads the UV map
(per-face, in BU, origin at the face corner), scales by `1/CELL`, and draws for every cell:
outer area = base colour, ring (|d| 0.30-0.36) = base × 0.72, inner square (|d| < 0.30) = base × 1.18.
Face sizes that are multiples of `CELL` give whole cells at the edges. Glow, white and black use
`studs=False` (clean read for eyes/teeth/emission).

## 4. Ink outline - technique choice
| Option | Pros | Cons | Use |
|---|---|---|---|
| Inverted hull (Solidify, flip normals, offset +1, back-face culling) - **default** | per-object, constant BU width, real-time, animates | needs EEVEE back-face culling; looks thin on tiny parts | stills + clips |
| Freestyle | pixel-constant width, inner lines | slow, Cycles/EEVEE only at render, messy on many small blocks | if user wants inner contour lines |
| Grease Pencil Line Art | stylisable | heavy setup, bakes | not used by default |
Glow-only parts (halo, sparkles) get `outline=False` - an outline would kill the glow read.

## 5. Glow
Emission strength 4-8 on glow materials + compositor Glare 'Bloom' (`BK_Bloom` node group,
strength from preset). Colour management `Khronos PBR Neutral` (keeps saturated emissive reds/oranges);
falls back to AgX. Rim light tinted in the glow colour sells the effect.

## 6. Pedestal styles
| Style | Shape | Use for |
|---|---|---|
| `octagon` | 8-gon plinth, gold band, studded stone floor | golems, buildings, stone/earth themes |
| `round` | 32-gon plinth + 28 segmented outer blocks with T-shaped glow marks | creatures, bosses, water/void/lava |
Floor colour follows the preset (lava = orange, abyss = blue, sunset = stone grey, studio = sand).

## 7. Failure gallery (symptom → cause → fix)
| Symptom | Cause | Fix |
|---|---|---|
| Model looks like smooth plastic | subdivision or smooth shading | remove Subsurf, `use_smooth=False` |
| Studs stretched/smeared | UVs not in BU (e.g. default cube UV) | build with `Part.box`, or re-UV per face in BU |
| Studs bulge / cast shadows | studs modelled or bump used | delete stud geometry, use `stud_mat` |
| Outline missing | back-face culling off, or outline mat not last slot | `outline_mat()`; Solidify `material_offset` = last index |
| Outline black blob on tiny parts | OUTLINE too thick for part size | scale OUTLINE ~1% of figure height or `outline=False` for tiny/glow parts |
| Everything glows / washed out | glow on large areas, bloom too strong | glow only on accents; bloom 0.3-0.8 |
| Muddy colours | > 5 colours or no 60/30/10 hierarchy | collapse palette |
| Reds turn pink | AgX view transform | `Khronos PBR Neutral` |
| Figure tiny/cut in frame | stale bounds | `model_bounds` updates view layer first; adjust `margin` |
