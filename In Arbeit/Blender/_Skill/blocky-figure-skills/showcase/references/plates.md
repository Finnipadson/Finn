# Themed, animated plates (`stud-style/scripts/plates.py`)

The plate should belong to the creature and react to it. Pick ONE story beat per loop: the creature acts, the plate answers.

| Theme | Fits | Floor | Reaction | Status |
|---|---|---|---|---|
| crystal cave | scorpion, golem, cave dragon | broken slabs over a glowing vein, crystal clusters, splinters | energy wave centre -> rim, slabs jump, crystals shoot up | built: `plates.crystal_cave` |
| sea | fish, shark, whale | gold drum with posts + corals, stepped pool with water rings and crystals in the middle | ring waves, splash blocks when it dives | built: `plates.ocean_shrine` + `animate_ocean_shrine` (Walhai) |
| deep sea / trident | kraken, sea king | stone drum with gold bands, 7 posts + trident pillar, wave panels, glow rings round a crystal rock | glow runs round the wave panels, crystals pulse, corals sway | built: `plates.trident_shrine` + `animate_trident_shrine` (Kraken: light rings over the floor, bubble burst, posts jump front to back) |
| frost shrine | mammoth, ice beasts | gold-banded drum, 4 snowflake hexagons, 12 posts with crystals, wave panels, glow ring | snowflakes pulse, light runs round the panels, crystals jump on a stomp | built: `plates.frost_shrine` + `animate_frost_shrine` (Mammut: snowfall, light rings, 16 ice spikes front to back, snow at the feet) |
| lava shrine | lava lobster, fire bosses | dark stone drum, 4 gold octagons with trident, 8 lava falls, moat, raised disc, crystal clusters | lava flows, crystals pulse, trident flashes on a hit | built: `plates.lava_shrine` + `animate_lava_shrine` (Hummerkoenig: lava blocks flow down the falls, moat bubbles, embers; blow = light rings, spurts, glowing trident fields) |
| forest shrine | forest stag, nature bosses | SQUARE stone altar with cut corners, step, brick wall, tiled floor, 4 gold antler emblems with gem, 8 forked roots, moss with drips, 4 x 5 violet crystals | crystals and gems pulse, fireflies | built: `plates.forest_shrine` + `animate_forest_shrine` (Hirschkoenig: fireflies, drifting leaves; stamp = light rings in plate shape, crystal + leaf shoots along the rim, leaf whirl) |
| royal shrine | peacock king, crowned bosses | OCTAGON stone throne, dark violet wall, overhanging rim, tiled floor, 4 gold crowns with lilac gem, 8 glowing eye ornaments, 4 upright crystals in gold holders | - | built: `plates.royal_shrine` + `animate_royal_shrine` (Pfauenkoenig: rising sparks, hovering crystals; hit = octagon light rings, plumes along the rim, crystals rise and spin, crowns jump, feather whirl) |
| temple shrine | sphinx, Egyptian guardians | OCTAGON sandstone base, one projecting block per side with a glowing bird / sun / eye sign, gold rim, 10 fitted slabs with violet joints, 2 obelisks, 2 crystal clusters (`temple_shrine(name, half, source=(x, y))` + `animate_temple_shrine(pl, ctrl, frames, hit, feet)`: light runs from the stamping paw through the joints, signs flash, obelisk tips rise and turn, slabs under feet stay down; floor 0.72). Raise a paw FORWARD (dy -0.5) before the stamp: straight up it vanishes into the belly |
| frozen throne | yeti, ice kings | ROUND dark stone floor, 13 slabs with low square studs over glowing ice joints, chunky gold rim, 20 outer blocks with ice runes, 2 ice clusters in snow (rear), 2 broken pillars with snow caps (front) `frozen_shrine(name, radius, source=(x, y))`, floor 0.6; `animate_frozen_shrine(pl, ctrl, frames, hit, feet, fists)`: light wave, ice spikes, rune blocks, snow at the fists |
| dragon nest | crystal dragons, arcane bosses | ROUND floor of 14 big hexagon slabs with studs and fine cracks over thin cyan joints, gold rim, 24 outer blocks with cyan runes, 2 faceted dragon eggs in gold bowls (front rim), 2 clusters of cyan-tipped crystals (rear rim) `dragon_shrine(name, radius, source=(x, y))`, floor 0.6; `animate_dragon_shrine(pl, ctrl, frames, hit, feet)`: light wave from source, slabs + rune blocks jump, crystals shoot up, eggs glow and rock, rising crystal motes |
| graveyard | undead bosses, skeletons, necromancers | ROUND floor of 18 broken slabs with fine cracks, only some joints glow green and fade into the dark, iron rim with one rivet per piece, 28 outer blocks with green runes, 2 piles of 3 block skulls (front left / right), 2 clusters of 4 green crystals (rear) `grave_shrine(name, radius, source=(x, y))`, floor 0.6; single skull: `skull_stone`; `animate_grave_shrine(pl, ctrl, frames, hit, feet)`: light wave, slabs + rune blocks jump, soul flames shoot up, skulls rock and hop with green eyes (top one is thrown up), rising wisps |
| blossom | spring / lunar-new-year creatures, cherry trees | ROUND floor of mauve cracked slabs, gold rim band, 26 stone blocks with glowing blossom marks, standing red lantern with 8 glow windows (front left), cherry sapling with 4 blossoms (rear right), 6 floor blossoms `blossom_court(name, radius, lantern=, tree=, flowers=, ls=1.5, ts=1.55)`, floor 0.6; single flower: `blossom(q, c, n, r, M, cup, turn)` |
| lava | fire dragon | crust slabs over lava (same generator, orange colours) | crust lifts, lava blocks pop up | built: `plates.lava_rift` + `animate_lava_rift` (Hydra) |

## Build order
1. `TOP[0] = plates.TOP_Z` (constant floor height), build and FINISH the figure.
2. `R = bk.footprint(NAME, TOP[0], pad=0.32)` (0.32 keeps the feet clear of the clusters at 0.9 R).
3. `PL = plates.crystal_cave(NAME, R)`; own colours via `colors=dict(stone=, slab=, slab_edge=, edge=, crystal=, facet=, gold=, glow=)`.
4. EXPORT FIRST (rest pose), then `animate()` exactly once, then clip and .blend.

## One-shot beats: `bk.drive_keys(id, path, idx, rest, keys, ctrl, idle=)`
- `keys = [(frame, offset), ...]`, first and last offset equal -> perfect loop; stays a simple driver (works with autorun off).
- Example Kristallskorpion, 150 frames, HIT = 66: wind-up 22-54, strike 61-67 (6 frames = fast), hold, recover
  by +36; wave: light ring i at HIT + speed*i/n, slabs at HIT + speed*r, T marks and clusters at HIT + speed.
- A limb that strikes needs one Part per segment (pivot at the joint, parented to the previous segment). Solve the joint
  angles numerically (target for the tip + clearance over crown/back) instead of guessing; 10-12 % stretch helps the reach.

## Lessons
- Contrast makes the beat: vein 0.3 calm -> 9 at the hit. At 1.1 calm it was already saturated pink and the wave invisible.
  Give the vein material a black base colour, otherwise the stage light alone makes it look lit.
- Light sits only 0.05 below the slab tops - deeper, the 16-22 degree camera sees only crack walls. Crack width 0.09.
- Chamfer edges by a true polygon offset; scaling the polygon gives edges of uneven width.
- Check stills at: calm, hit + 3, hit + 10, hit + 24, recovery; plus close-ups of the feet (slabs rise into them) and the
  strike from the front and the side; compare frame 1 with frames + 1 numerically.

## Concept sheet for a plate (image AI)
Attach the hero render of the finished figure, "keep the figure exactly, redesign ONLY the pedestal". Panels: the 2-4
animation states from the SAME camera with the figure, then the plate ALONE as TOP VIEW, SIDE VIEW and close-ups.
State counts for slabs/clusters/marks; the TOP VIEW decides when panels disagree.

## Lessons from the Hydra (lava plate, several heads)
- `still=` points (feet, tail): slabs the figure stands on only tremble, otherwise they rise through the feet. Props ride on their slab.
- Flash of an orange glow = strength AND colour towards yellow (`plates.glow_keys`); strength alone turns salmon / white.
- Thrown blocks wait hidden below the floor; 4 point lights near the floor (energy 0 -> 60 -> 0) make the wave light the belly and legs.
- Several heads: one roar after the other (16 frames apart), the biggest last together with the plate. Own eye / tongue materials per head.
  Necks, heads and jaws turn with AXIS_ANGLE around the sideways axis of THAT head (Euler angles tilt heads that look sideways).
- Beat per head: rear up (-17..-2) -> thrust down with lifted head and open jaw (+4) -> hold -> back. Between the roars the jaw is ~12 deg less open.
- Wide figures (wings): 4:5 clip (1080x1350); check the frame with the wings fully open against the image border.

## Fire breath (`effects.py`, Hydra)
- Origin = INSIDE the throat (in head coordinates, behind the teeth), direction = the middle between the OPEN upper and lower jaw (Hydra 25 deg down).
  The flames are children of the head: they follow every move of the mouth.
- Cubes stay small between the teeth (`mouth` < gap between the fangs) and grow + spread only behind them. The jaw stays open until `start + life * repeat`.
- Aim: lift the head further (instead of changing the direction) when the jet would hit another neck / head. Check side, front and top close-ups per head.
- Colour by object colour: yellow -> orange -> DARK red (lower R too; full red + emission = salmon). Faces shaded by their normal, no ink outline.
- Many small cubes (40-60) look like fire, few big ones like a rock. Keep free space in the clip on the side the jet goes to.

## Lessons from the Walhai (sea, swimming)
- `ocean_water(pl, free=)` adds wave blocks, splash cubes and bubbles hidden inside the drum - call it only for the animation, the still keeps the concept look.
  Calm = low ripples running outward (4 per loop); hit = high wave + half as high second wave, drops, corals bend, belly lights.
- A wide body hides a splash in the middle: drops fly on the DIAGONALS and over the rim, low under the belly. `free` = floor points with open space above for bubbles.
- Swimming: yaw wave head -> tail, 3 cycles per 6 s, amplitude 2 / 3 / 5 / 7 / 9 deg, lag 0.65 rad per segment; head counter-sways 1.6 deg.
- Beat: rear up (-9 deg, jaw +9) 12 frames before the hit, snap (jaw -31) ON the hit, the wave lifts the body 12-18 frames later. Fins only move upwards (tips are close to the plate).
- Glow rings: one material per ring, flashes run head -> tail 6 frames apart.
- Check with BVH overlap figure x plate parts at ~12 frames (0 hits), and the nose against the image border at every beat (long figure: square clip, `shift_x`).

## Lessons from the Kraken (tentacles)
- Bend each joint in the tentacle's OWN plane: `JOINT[part] = (side axis, outside axis)` from the moving frame; + around the side axis opens, - curls towards the suckers,
  also for the mirrored side. Small angles: write axis * angle into the 3 Euler channels; curl + sway of equal frequency merge into one sine per axis (255-character limit).
- 4 parts per tentacle, idle 1.6 / 3.2 / 4.8 / 4.8 deg, lag 0.85 rad per joint, other phase per pair, right side 0.7 rad later (perfect symmetry looks mechanical).
- A gold frame that bridges a joint limits that joint: at most ~6 deg curl, otherwise a dark gap opens beside it.
- One glow material per joint index: the flash runs from the body to the tips.
- Hanging tail blade between the rear tentacles: drawn in the concept, but odd once the tentacles do not cover it - close the underside with a shingle bowl.

## Lessons from the Mammut (four-legged, standing)
- Feet stay planted: legs are children of the body, so every body offset (breathing, weight shift, crouch) is driven on the legs with the opposite sign.
- Rearing up = rotation round the hind hips: move the body pivot by `hip - R(angle) * hip` with the same keys and turn the hind legs back by the same angle.
  Check: print the world position of the four foot soles per frame (drift < 0.01).
- Trunk: 4 parts; each lower part gets a ball joint (dome in the body colour inside the part above), then 20-30 deg per joint show no gap.
- Raising the trunk reveals what the sheet never shows (chest, lower jaw) - close it with simple blocks before rendering.
- In the stamp the trunk swings forward, not back, otherwise it hits the crystals in front (BVH check against the plate).

## Lessons from the Hummerkoenig (claws)
- Claw = Shoulder > Arm > Claw > Finger. The finger turns round its own hinge axis: `rotation_mode = 'AXIS_ANGLE'`, axis = claw plane normal, drive only the angle (mirrored side: x of the axis AND the angle flip).
- Beat: left snap, right snap (open 9 frames, shut in 5), then both arms rise to a threat pose beside the head (arm -54, claw -24, 16 deg outward, finger +27) and slam shut in 9 frames. -30 deg looks like pointing at the camera.
- Put small solo moves on the shoulder and the big blow on the arm: two short drivers instead of one over 255 characters. Solo lift 9 deg + 11 deg outward, otherwise the claw crystals cut the feelers.
- Flowing blocks on a fixed path: piecewise linear driver per axis (`min(max((U-a)/b,0),1)` terms), no parent needed.
- Flash of a field BEHIND a gold emblem stays red-orange; yellow hides the emblem.

## Lessons from the Hirschkoenig (hoofed animal)
- Beat: look to the viewer while one front hoof paws twice, bow with raised hoof (neck 13 + head 15 deg, leg -34), stamp + throw the antlers up in 9 frames.
- Extra motion of ONE leg on top of the planted-foot keys: drive `delta_rotation_euler` / `delta_location`; avoids one driver over 255 characters.
- Cape: every blade swings from its own root, wave runs from the middle outwards (2 frames per blade); check the blades against the hind legs at the lean-back frames.
- A light ring parked inside the plate must be smaller than the WALL, not only than the rim, else it shows through the wall after the pulse.
- Small flying leaves need a lighter green than the plate moss and 0.13-0.2 BU, else they vanish on a green background.
- The build script loads the INSTALLED kit (`~/.claude/skills`): copy the skills there before rendering the clip with the script itself.

## Lessons from the Pfauenkoenig (bird with a wheel)
- Beat: look round + scratch twice with one foot, bow and half close the wheel, then throw wheel, wings and beak open in 9 frames; the wheel quivers (alternating +-1 deg per feather in `delta_rotation_euler`), the eyes light up from the middle to the edge.
- Closing a fan: every feather turns round the common root by 0.45 x its own angle; every second feather slides 0.13 BU back, so neighbours pass behind each other; the small back wheel slides back too, else the feathers cut through it.
- Light that travels over equal parts needs own material copies per ring (copy BEFORE adding drivers).
- Flash of violet glows: strength +0.6..0.9 and colour shift <= 0.12, more turns them white-grey.
- `drive_keys` needs equal first and last values; a full 360 deg turn = `bk._drv(o, "rotation_euler", 2, "6.283185*smoothstep(a,b,frame)")`.

## Lessons from the Kristallhai (rebuild of an early figure)
- An early figure built with `block_cloud` + thin blades is not worth patching: rebuild it from the same sheet in sheet pixels (first round 86/84/80 %).
- Crystal fins: `bp.leaf`, crystals in their own child part with a BLUE outline (swap the last material slot after `finish`); colour steps from dark (root, front) to light (tip, rear), never alternating = chessboard.
- Bow of a fin: check the side diff (red on the leading edge, blue behind = bend has the wrong sign).
- Grey shine on dark blocks at flat angles: `Specular IOR Level` 0-0.05.
- Eyes must be seen from the front: skull narrower than the lip band in front of the eye, brow edge above it, shelf between lip and skull flat.
- `bp.loft` as a ring needs `caps=False` and the first ring again at the end, else the cap covers the floor.

## Lessons from the Kristallskorpion (version 3)
- `crystal_cave(..., mats=M)` = fine floor (1 + 6 + 11 slabs) + cut crystals on stone collars; `animate_crystal_cave(..., feet=, grow=, flash=)`: slabs under feet stay down.
- Sheet views are often seen from ~10 deg above and the SIDE view is turned: read depth from that (row + 0.167 * y), and tilt the model the same way before `score_views`.
- Crystals: `bp.cut` / `bp.claw` + bevel with a light material (width 0.01, angle 13 deg) = the white cut edges of the concept. Claws from 3 sections, not 6 (looks like a banana with a grid).
- Studs on dark armour: own material outside the `finish_edges` list, else every stud gets a light frame and the armour looks like a wireframe.
- Tail strike: solve the joint angles numerically (tip target, clearance over crown and back), and let the TIP joints open 3-4 frames before the root lands, else the stinger cuts through the head.

## Lessons from the Kristall-Sphinx
- Wings that look back AND out: measure arm, band and feather roots in the SIDE view, get x from a cupped surface (`wx`: x of the nearest arm point + 0.45 * distance), take x of the feather tips from the FRONT view.
- Feathers: every blade tilted ~12 deg around its own axis (like roof tiles), else they melt into one purple area without ink lines.
- `limb` / `barrel` are open at the top: close thighs, shoulders and the headdress cap (black holes are only visible from ABOVE).
- Jewels: `dia` (12 facets, white top left, dark bottom right) in a `frame`; three families per joint (body, gold, cloth) with their own edge colour; keep the edges of dark bricks subtle.
- Gold + violet figures: background `abyss` (teal) - on sunset the gold disappears, on void the purple.

## Lessons from the Yeti-Koenig (fur of pointed blades)
- Fur = rows of blades on a surface function `S(t, angle) -> (point, normal)` (`tube`, `S_back`, `S_m` in yetikoenig_build.py). Roots 5-7 px INSIDE, tips 12-18 px outside, thickness 5: too little slope and the rows melt into a pine cone / pumpkin.
- Every second blade of a row 2 px higher, width 1.22 x spacing, plus a dark twin 1.6 px behind every blade = clean ink line between neighbours.
- Root section one tone darker than the tip. Bands (shoulder, crown, ankle) must stand 9-10 px out, otherwise fur tips cut through the gold.
- Two coats that cross each other (mane x hump) give black slivers: end the hidden coat earlier.
- A gem that the sheet shows centred in FRONT and in SIDE sits at ~40 deg between both (check the 3/4 view).

## Lessons from the Kristalldrache (wings, two-coloured crystals)
- Wings measured from FRONT + SIDE lie in one vertical plane: in the 3/4 view the far wing is edge-on and vanishes. Turn both wings 5-8 deg forwards round the root (`YAW`) and use a hero azimuth of ~22; costs 1-4 % overlap.
- Two-coloured crystal: the zigzag border lies BELOW the widest ring, so the whole point is cyan. Put the cyan point in its own part, otherwise its cut edges get the magenta edge colour.
- A flat emblem that the sheet shows face-on from the side AND from behind (tail gem): one thick gem in the diagonal plane, 1.4 x wider. Two crossed plates look like a claw cup.
- Claws: short, tall, inner claw furthest forward, dark knuckle at the root. Long flat ones look like duck feet.
- Roar clip: leg joints need the same x for `leg_rig.solve`; afterwards let the shoulder armour follow the thigh (location 1.0, rotation 0.55), otherwise the lifted leg breaks through the gold band.
- A beam that spins: build it along local -Y and use rotation_mode 'YXZ' (spin first, then tilt); with a tilted mesh the beam wobbles like a cone. Point it past the camera (neck yaw ~0), not at it.
- Light that travels along the body: copy the glow materials per joint (`CHAIN`) and delay `glow_keys` by 4 frames per joint.
- Driver expressions know `smoothstep`, not `step`.

## Lessons from the Kirschdrache (lanterns, blossoms, fur crest)
- A gold lattice on red (`lattice()` every 5 studs) turns small parts (lantern, knot, tassel) completely gold: give them a plain red without studs.
- Tiny flowers with an outline become dark blobs: put them in the decal part (no outline) and make them at least 0.07 BU.
- Pinks turn lavender under the studio light: pick warmer pinks than the swatch (#FA9DB8 instead of #F49AC1).
- Open a jaw by setting the same `frame` (rotation about the jaw pivot) on all parts of the jaw family before adding geometry.
- Blossoms on the back vanish in the fur crest: put them on the flanks of the crest, alternating left and right.
- Serpent bodies: interpolate the spine with Catmull-Rom and loft 4 rings per segment with overlapping ends; 2 rings per segment with gaps look like train cars.
- Fur crests: few broad leaf blades (width ~40 px of a 360 px figure) lying back at ~35 deg, lengths varied; many thin blades read as a hedgehog.
- A visible neck needs room: shoulder armour and chest shell must start BELOW the jaw, and the lower front mane blades must be skipped, else the head sits on the armour.
- Cream belly/throat strips must lie OUTSIDE the octagon on every side (12-point ring incl. (1.07, -0.53)); a 4-corner strip cuts through the diagonal faces and shows only as thin lines.
- Gold lattice via PINGPONG: offset the input by half a period (MULTIPLY_ADD +0.5), else tiny faces with uv (0,0) render completely gold (gold stripes on thin tails).
- A second reference sheet for one body region (user-supplied) wins over the main sheet for that region; compare with its own boxes and report the main-sheet score drop.
- Hero azimuth for long bodies: ~58 deg, at 24 deg the head hides body and tail.
- Plate props (lantern, tree) at 1.5x the first guess: next to a boss they otherwise look like toys.

## Lessons from the Knochendrache (bones, torn skin)
- Ribs look like grabbing fingers when they are built from short equal pieces: one long pointed end piece, slim (about 10 px of a 390 px figure), seams only on the flank.
- The dark core inside a rib cage must be clearly smaller than the ribs on ALL sides, also on top: check from above, otherwise the ribs vanish in a black box.
- Shingles of one colour (neck plates) melt together: flare every plate to its lower edge and put a thin dark joint block under each lip.
- Torn wing skin with real holes: `cloth()` in knochendrache_build.py = constrained triangulation (`delaunay_2d_cdt`) in the front view, depth interpolated from the finger joints.
- Bone colours wash out under the void preset: choose them darker and warmer than the swatch; purple skin on the purple background has to be lighter than the swatch.
- Props on the plate stand beside the paws, not in front of them (check in the hero view).
- Sheets may contradict themselves (leading wing finger 50 px higher in SIDE than in FRONT / BACK): follow the views with the higher priority and report the lower side score.
- Light through bones (Knochendrache): copy the bone materials per joint and drive a green Emission Strength 0 -> 0.75 -> 0.1, 5 frames later per joint; plus a point light behind the ribs that follows the heartbeat.
- Heartbeat: own joint for the heart, sum of short bumps at BEATS (double beats, closer together while charging), keyed per frame on scale, glow and light.
- Ghost skulls = `skull_stone` with glow materials + flame tails; 0.42-0.54 BU wide and spiralling 0.45+ away from the stream, smaller ones vanish inside it.
- A thrown skull spins round Z, not X: upside down it looks like a pot.
- `glow_keys`: two keys on the same frame = division by zero in the driver; `setup_stage(margin=)`: BIGGER margin = SMALLER figure (clip: 0.65).
