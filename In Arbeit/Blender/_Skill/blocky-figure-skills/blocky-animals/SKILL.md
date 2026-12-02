---
name: blocky-animals
description: Build pets, creatures, monsters and bosses in Blender out of many small tilted blocks with big readable faces and an ink outline, on a collector pedestal (stud-style). Use when the user asks for a blocky / Roblox-style / toy animal, pet, mascot, dragon, golem, kraken, crab, whale or boss figure. Uses the stud-style toolkit and the plan-first workflow. Not for smooth or realistic creatures.
---

# blocky-animals

Creatures are the hardest stud-style subject: organic shapes must read as built from blocks
("many small tilted blocks - never a smooth blob") and the face carries the character.

## Workflow (on top of plan-first)
1. Classify the creature → pick the body recipe (table below) and category (`creature` or `boss`).
2. Plan parts with joints: body, head (+jaw), limbs, wings, tail, floating parts. Each animatable part = own `Part` with pivot at the joint.
3. Build body masses with `bk.block_cloud(part, center, radii, mat, cell, tilt)`; add flat plates (belly/armour) and bands on top.
4. Build the face (face rules below): CUTE = `bk.eyes` + `bk.mouth`; SCARY = free sockets (`avoid`) + small glowing
   wedges (`bk.blade` with the `eyeglow` material). Faces point to -Y. Check with `ct.face_check` from 6 angles.
5. Add species signatures (horns, crest, fins, claws, shell, trident...) with `bk.seg` (segments), `bk.blade` (flat
   blades, two-tone with `facet=`) and `bk.crystal` (spikes with glow tip) - materials from `bk.crystal_mats`.
6. Add theme effects (glow lines, dash rings, sparkles) and the pedestal with 2-4 story props.
7. Look-fix loop until the checklist (plan-first) passes, including face check from the hero angle.

## Body recipes
| Creature type | Body construction | Signatures |
|---|---|---|
| Biped / golem | stacked big boxes (torso, hips), box limbs with gold bands, floating fists optional | shoulder plates + cones, chest gem, crystal back spikes |
| Quadruped / pet | horizontal `block_cloud` torso, 4 short box legs, big head box | ears (tapered boxes), tail chain of tilted blocks |
| Bird | upright `block_cloud` torso, stepped feather-block wings, block beak (`spike`) | crest, belly plate, feet as 3 small boxes |
| Crab / bug | wide flat box body, legs = 2-3 thin tilted boxes each, big claw boxes | eye stalks with big block eyes |
| Scorpion / arachnid | tall `block_cloud` carapace (z radius ~0.4) + stepped plates + 3 crystal rows; 8 CHUNKY legs (0.24) with knees HIGH (~0.37 H) | arms start at the body's FRONT CORNER (not the side, not the head) and run diagonally out-forward; short straight arm, hand at elbow height (no bend down), pincers = horizontal C-shaped `crystal_chain` - check from ABOVE and the SIDE; tail = chunky cubes with recessed joints, DEEP (side) but narrow (front), stinger = big `crystal_chain` |
| Serpent / dragon | chain of tilted segments along a curve (each a small `block_cloud` or box), long box snout | horns, spine spikes, membrane wings (thin boxes / planes with glow edges) |
| Sea creature / whale | long `block_cloud` with arching back, tail fluke = stepped blocks | white belly blocks, spout, water/ice blocks on base |
| Whale shark / long fish (measured, `Walhai/walhai_build.py`) | coordinates = side-view pixels of the sheet; body = closed rings of plates (`course`) with glow rings between them, split into Body, Body2, Tail1-3 for swimming | jaw arcs of separate lip blocks with teeth, brow wedge over a slanted eye, flat fins = stacked quads + stepped gold front edge, pectoral fins swept back and down (check from ABOVE) |
| Octopus / kraken | big cube head, tentacles = chains of tilted boxes with glow dots | crown, trident prop, angry teeth |
| Kraken king (measured, `Kraken/kraken_build.py`) | coordinates = front-view pixels; skull = shingle courses; each tentacle = class `Tube` (moving frame along a path) with 12 mitred segments in 4 animatable parts, square ring suckers on an own `under` direction | fangs = kite lofts with gaps (wide ones read as a beard), brow in its own lighter material, buckle / V-brace / glow ring per tentacle, keep the 4 pairs apart as a star from ABOVE, tips clear of the plate (BVH check) |
| Mammoth / furry armoured beast (measured, `Mammut/mammut_build.py`) | coordinates = sheet pixels (x front, y side, z row); body = block rings, coat = 3 rows of `blade`s along a plan curve round the body; trunk in 4 parts, ears, tail and legs separate | FEATHERS / FUR: every blade gets a thin ink twin (dark slab, only ~0.01 BU wider, at its back) AND each neighbour sits one step (0.06 BU, more than half the blade thickness) lower - same depth melts into one blob, a thick twin looks like teeth with black gaps; a lilac lining slab behind the coat closes the holes; row tops tuck under the row above. Tusks = tube with transported (twist-free) frames |
| Lobster / crab boss (measured, `Hummerkoenig/hummerkoenig_build.py`) | coordinates = sheet pixels; body = overlapping back shells over a plank belly, red skirt, 8 legs, claw drawn in 2-D from the detail box and placed on an oriented plane | CLAW: choose plane normal + finger direction so the C opening shows in front, side AND top; check from above that the claws stand in FRONT of the head. STONE: `skin(..., wide=(2, 2, 1, 3))` = plates of random width with staggered joints (an even grid looks like a net); keep the dark core <= 0.82, else it pokes through wide plates. Trim running round a rim: one continuous beam, only 2 points at the rim (short sections crumple). FAN: dish-shaped blades (tips further back), dark web only between them |
| Stag / antlered hoofed boss (measured, `Hirschkoenig/hirschkoenig_build.py`) | coordinates = sheet pixels; `limb` = hexagonal branch with clear kinks, antlers as real 3-D paths from front x + side y; `leaf` = thick pointed leaf with centre fold; `rows` = overlapping bark shingles; gold trims follow the surface function of the part (`pt(angle, row, offset)`) | LEAVES: straight taper from the widest point (section at 78 % = 0.55 of the width), else the tips look blunt; every tip must lie clearly ABOVE the next root (5-7 px), else a leaf carpet melts into one green lump; a mane needs a second collar row facing the FRONT, side leaves alone are seen edge-on. BANDS: put the points on the shell with the surface function, guessed points sink in. EARS: keep moss / branches out of the line of sight. MOUTH: corners level or down, rising corners = smiling dog. Cover flat limb tops (seen from above) with leaves. CAPE: outer blades run front to back so the side view is filled too |
| Peacock / crested bird boss (measured, `Pfauenkoenig/pfauenkoenig_build.py`) | `blade` = straight plate feather with constant width and a SHORT pointed tip (one closed shell, chevron by material); `skirt` = roof-tile rows round a neck; fan = `frame(side, root, tip)` gives (along, across, front) coordinates for every feather, so edge, rib and eye are built once; crown = Bezier rods to a block table, navy panels between them | Plate feathers need tip offset > root offset (5-10 px) so each row lies ON the next; alternate depth AND shade of neighbours. A fan is edge-on in the side view: put a stair of crystals on feathers turned 45 deg between neck and wheel. BEAK: leave 15-20 px of daylight between upper beak and lower V in the FRONT view and paint the inside of the lower beak dark, else the mouth looks shut. Wings need a feather roof, the gap to the body shows from above |
Multiple heads (hydra) = one `head_shape` function in local coordinates + a HEADS table (path, centre, yaw, pitch, scale), see `Hydra/hydra_build.py`:
neck = segments with plum back + flared belly plate + spike, belly direction = constant side axis x tangent; 3 neck parts + head + jaw per head so every
head can move alone. Look from above between the necks: the gap behind the middle neck needs its own saddle block.

## Face rules
- Eyes: large white blocks (0.25-0.35 × head width) with black square pupils printed in front; tiny white highlight.
  Cute: big round-ish eyes far apart, no brows. Angry/boss: angled brow blocks, glowing eyes (`glow_mat` instead of white).
- Mouth: dark slab with square teeth (`bk.mouth`); boss = more/larger teeth, open jaw part.
- Mouth or face may be printed on the body itself (crab, chest) - still blocks, not textures.
- The face must be readable from the 3/4 hero angle (azimuth ≈ -30°).
- Open jaws = two 3-D rim ARCS, not a flat ring: each rim runs from the snout tip back to the mouth corner (hinge).
  From the front the two arcs form the oval mouth, from the side they form the open V wedge. A ring facing forward
  looks like a tyre from the side (measured on Kristallhai: side view lost the jaw completely).
- Teeth on such rims = FLAT triangular blades (wide base, flat side facing outward/front), biggest at the front,
  spaced so the background shows between them; thin spikes read as lines, dense big spikes merge into a white disc.
- Eyes sit in front of / on the face frame (visible from the front AND the side), brows angled toward the snout.
  `block_cloud` surfaces reach centre +- radius + half a cell (plus jitter): put eyes, mouths and other face parts
  OUTSIDE that, or they end up buried (Kristallhai: eyes at y -1.72 inside a skull reaching -1.95 were invisible).
  Better: keep sockets free with `bk.block_cloud(..., avoid=[(eye_centre, 0.15-0.2)])` and put the eye INTO the
  socket - randomly tilted blocks can otherwise still poke in front of the eye from some angles.
  Check the face in a FRONT close-up every time the head changes.
- Eye mood decides the build: CUTE = big white blocks, square pupils, white highlight. SCARY / creepy / boss =
  SMALL angular glowing WEDGES (thick outer end, pointed inner end slanting down) in a free dark socket at the upper
  OUTER CORNER of the face, turned to that corner so the same eye reads from the front and the side; own stronger
  glow material (emission ~16). No bright core strip (a bar reads as a lamp, from below even as a grin) and no
  extra glow strips beside the eyes (read as a second pair of eyes).
  NO separate brow slabs: big brow plates stuck on top look cartoonish / "ridiculous" (user feedback) - the hood comes
  from the skull blocks around the free socket. Big glowing rectangles with a highlight read as cute/robotic.
- Crystals never get studs; make them two-tone (accent body + light facet blade on both faces).
- Fins, wings and blades: flat side toward the view in which the concept shows them broad. One flat fan is always an
  edge in one of the views - when the concept shows a fin broad from the FRONT and the SIDE, build a TWISTED 3-D fan:
  blade directions interpolate from the outer to the rear edge and each blade's normal from front-facing to
  side-facing; add a shorter second layer for the jagged edge (Kristallhai: front IoU 70 -> 77 %, width error 28 -> 13 %).

## Rules
- MUST: no smooth spheres/metaballs; organic = `block_cloud` with tilt 5-10° and size jitter ~10%.
- MUST: face present and readable for every creature.
- MUST: ink outline on all solid parts (stud-style S5).
- SHOULD: toy proportions - head 30-45% of body height, short legs, big hands/claws.
- SHOULD: boss category: 1.3-1.6× size, angry face, more effects (glow, rings, sparkles), round pedestal with gear ring.

## Files
- `references/creature-patterns.md` - sizes, joint placement and animation roles per creature type.
- Example build: `../plan-first/scripts/build_template.py` (Lantern Owl, bird recipe).
